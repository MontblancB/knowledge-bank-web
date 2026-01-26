"""
Notion Second Brain 자동 요약 스크립트

새로운 항목(Notes가 비어있는)을 감지하여:
1. URL에서 콘텐츠 크롤링
2. AI로 카테고리 분류 + 1줄 요약 + 상세 요약 생성
3. Notion 업데이트 (Category, Notes, Summary 페이지 생성)

기존 telegram_bot의 검증된 로직을 재사용
"""

import os
import re
import json
import time
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path

# .env 파일 로드 (로컬 실행 시)
try:
    from dotenv import load_dotenv
    # 스크립트 위치 기준으로 .env 파일 찾기
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass  # GitHub Actions에서는 dotenv 없이 환경변수 직접 사용

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 환경 변수
NOTION_TOKEN = os.getenv('NOTION_TOKEN')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
SECOND_BRAIN_DATABASE_ID = os.getenv('SECOND_BRAIN_DATABASE_ID', '2f3f3c23-85ac-812e-8a60-f8c41492f245')

# 상수
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
MAX_TEXT_LENGTH = 10000
MAX_TRANSCRIPT_LENGTH = 15000
NOTION_API_VERSION = '2022-06-28'

# 웹 크롤링용 헤더 (403 방지) - 기존 telegram_bot과 동일
REQUEST_HEADERS = {
    'User-Agent': USER_AGENT,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
}

# Second Brain의 기존 카테고리 옵션
VALID_CATEGORIES = [
    'Productivity', 'Idea', 'Work', 'Marketing', 'Technology',
    'Design', 'Business', 'Personal', 'Finance', 'Reading', 'AI'
]


# ============================================================
# Notion API 클라이언트
# ============================================================

class NotionClient:
    """Notion API 클라이언트"""

    def __init__(self, token):
        self.token = token
        self.base_url = 'https://api.notion.com/v1'
        self.headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Notion-Version': NOTION_API_VERSION
        }

    def query_database(self, database_id, filter_obj=None):
        """데이터베이스 쿼리"""
        url = f'{self.base_url}/databases/{database_id}/query'
        data = {}
        if filter_obj:
            data['filter'] = filter_obj

        response = requests.post(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()

    def update_page(self, page_id, properties):
        """페이지 속성 업데이트"""
        url = f'{self.base_url}/pages/{page_id}'
        data = {'properties': properties}

        response = requests.patch(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()

    def create_page(self, parent, properties, children=None):
        """새 페이지 생성"""
        url = f'{self.base_url}/pages'
        data = {
            'parent': parent,
            'properties': properties
        }
        if children:
            data['children'] = children

        response = requests.post(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()

    def append_blocks(self, page_id, children):
        """페이지에 블록 추가"""
        url = f'{self.base_url}/blocks/{page_id}/children'
        data = {'children': children}

        response = requests.patch(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()


# ============================================================
# Gemini AI 클라이언트
# ============================================================

class GeminiClient:
    """Google Gemini API 클라이언트"""

    def __init__(self, api_key):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    def generate(self, prompt):
        """텍스트 생성"""
        response = self.model.generate_content(prompt)
        return response.text


# ============================================================
# URL 타입 감지 (기존 telegram_bot/handlers.py에서 가져옴)
# ============================================================

def detect_url_type(url):
    """URL 타입 감지"""
    if 'youtube.com' in url or 'youtu.be' in url:
        return 'youtube'
    elif 'twitter.com' in url or 'x.com' in url:
        return 'x'
    elif is_article_site(url):
        return 'article'
    else:
        return 'webpage'


def is_article_site(url):
    """블로그/뉴스 사이트 감지"""
    article_domains = [
        'medium.com', 'blog', 'news', 'post', 'article',
        'tistory.com', 'naver.com/blog', 'velog.io',
        'techcrunch.com', 'dev.to', 'hashnode.dev',
        'theblock.co', 'coindesk.com', 'decrypt.co'
    ]
    return any(domain in url.lower() for domain in article_domains)


# ============================================================
# YouTube 처리 (기존 telegram_bot/handlers.py에서 가져옴)
# ============================================================

def extract_video_id(url):
    """YouTube URL에서 Video ID 추출"""
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'(?:watch\?v=)([0-9A-Za-z_-]{11})'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_youtube_title(url):
    """YouTube 영상 제목 가져오기 (oEmbed API 사용)"""
    try:
        oembed_url = f"https://www.youtube.com/oembed?url={url}&format=json"
        response = requests.get(oembed_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('title', '')
    except Exception as e:
        logger.warning(f"YouTube 제목 가져오기 실패: {e}")
    return ''


def fetch_youtube_content(url):
    """YouTube 자막 가져오기 (기존 telegram_bot 로직 + 강화된 fallback)"""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled

        video_id = extract_video_id(url)
        if not video_id:
            return None, "Video ID를 찾을 수 없습니다"

        # YouTube 제목 가져오기
        youtube_title = get_youtube_title(url) or f'YouTube Video {video_id}'

        api = YouTubeTranscriptApi()
        transcript_text = None

        # 1차 시도: 우선순위로 언어 지정해서 시도
        languages_to_try = [['ko'], ['en'], ['ko', 'en']]

        for langs in languages_to_try:
            try:
                transcript_obj = api.fetch(video_id, languages=langs)
                transcript_text = ' '.join([snippet.text for snippet in transcript_obj])
                logger.info(f"자막 성공 (언어: {langs})")
                return {
                    'title': youtube_title,
                    'content': transcript_text[:MAX_TRANSCRIPT_LENGTH]
                }, None
            except NoTranscriptFound as e:
                logger.warning(f"자막 언어 {langs} 없음: {e}")
                continue
            except Exception as e:
                logger.warning(f"자막 언어 {langs} 시도 실패: {type(e).__name__}: {e}")
                continue

        # 2차 시도: 사용 가능한 자막 목록 확인 후 첫 번째 사용
        try:
            logger.info(f"사용 가능한 자막 목록 확인 중...")
            transcript_list = api.list(video_id)

            # 생성된(auto-generated) 자막도 포함하여 확인
            available_langs = []
            for t in transcript_list:
                available_langs.append(f"{t.language_code} (auto={t.is_generated})")

            logger.info(f"사용 가능한 자막: {available_langs}")

            # 첫 번째 사용 가능한 자막 가져오기
            for t in transcript_list:
                try:
                    transcript_obj = t.fetch()
                    transcript_text = ' '.join([snippet.text for snippet in transcript_obj])
                    logger.info(f"자막 성공 (언어: {t.language_code}, auto={t.is_generated})")
                    return {
                        'title': youtube_title,
                        'content': transcript_text[:MAX_TRANSCRIPT_LENGTH]
                    }, None
                except Exception as e:
                    logger.warning(f"자막 {t.language_code} fetch 실패: {e}")
                    continue

        except TranscriptsDisabled:
            return None, "이 영상은 자막이 비활성화되어 있습니다"
        except Exception as e:
            logger.error(f"자막 목록 조회 실패: {type(e).__name__}: {e}")

        return None, f"자막을 찾을 수 없습니다 (video_id: {video_id})"

    except Exception as e:
        return None, f"{type(e).__name__}: {str(e)}"


# ============================================================
# X/Twitter 처리 (기존 telegram_bot/handlers.py에서 가져옴)
# ============================================================

def extract_tweet_info(url):
    """X/Twitter URL에서 username과 tweet_id 추출"""
    pattern = r'(?:x\.com|twitter\.com)/([^/]+)/status/(\d+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1), match.group(2)
    return None, None


def fetch_x_content(url):
    """X/Twitter 콘텐츠 가져오기 (FixTweet API 사용) - 기존 telegram_bot 로직"""
    try:
        username, tweet_id = extract_tweet_info(url)
        if not username or not tweet_id:
            return None, "트윗 URL 형식이 올바르지 않습니다"

        # FixTweet API 호출
        api_url = f"https://api.fxtwitter.com/{username}/status/{tweet_id}"
        response = requests.get(api_url, headers={'User-Agent': USER_AGENT}, timeout=30)

        if response.status_code != 200:
            return None, f"FixTweet API 오류: HTTP {response.status_code}"

        data = response.json()

        if data.get('code') != 200:
            return None, f"트윗을 가져올 수 없습니다: {data.get('message', '알 수 없는 오류')}"

        tweet = data.get('tweet', {})
        author = tweet.get('author', {})

        author_name = author.get('name', 'Unknown')
        author_screen_name = author.get('screen_name', 'unknown')
        tweet_text = tweet.get('text', '')

        # 인용 트윗/Article 처리
        quote_content = ""
        quote = tweet.get('quote')
        if quote:
            quote_author = quote.get('author', {})
            quote_text = quote.get('text', '')
            quote_content = f"\n\n---\n\n인용된 트윗 (@{quote_author.get('screen_name', 'unknown')}):\n{quote_text}"

            article = quote.get('article')
            if article:
                article_title = article.get('title', '')
                article_content = article.get('content', {})
                if article_content:
                    blocks = article_content.get('blocks', [])
                    article_text = '\n\n'.join([block.get('text', '') for block in blocks if block.get('text')])
                    quote_content += f"\n\nArticle: {article_title}\n{article_text[:5000]}"

        full_content = f"@{author_screen_name} ({author_name}):\n\n{tweet_text}{quote_content}"

        return {
            'title': f"@{author_screen_name}의 트윗",
            'content': full_content[:MAX_TEXT_LENGTH]
        }, None

    except Exception as e:
        return None, str(e)


# ============================================================
# 웹페이지 처리 (기존 telegram_bot/handlers.py에서 가져옴)
# ============================================================

def fetch_webpage_content(url, content_type='webpage'):
    """웹페이지 콘텐츠 가져오기 - 기존 telegram_bot 로직 + Cloudflare 우회"""
    html_content = None

    # 1차 시도: 일반 requests
    try:
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=30)
        response.raise_for_status()
        html_content = response.text
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            # 2차 시도: cloudscraper (Cloudflare 우회)
            try:
                import cloudscraper
                scraper = cloudscraper.create_scraper(
                    browser={'browser': 'chrome', 'platform': 'windows', 'mobile': False}
                )
                response = scraper.get(url, timeout=30)
                response.raise_for_status()
                html_content = response.text
                logger.info("Cloudflare 우회 성공")
            except Exception as cf_error:
                return None, f"Cloudflare 우회 실패: {str(cf_error)}"
        else:
            return None, str(e)
    except Exception as e:
        return None, str(e)

    if not html_content:
        return None, "콘텐츠를 가져올 수 없습니다"

    try:
        soup = BeautifulSoup(html_content, 'html.parser')

        # 제목 추출
        title_tag = soup.find('title')
        title = title_tag.get_text().strip() if title_tag else 'Untitled'

        # 불필요한 태그 제거
        tags_to_remove = ['script', 'style', 'nav', 'header', 'footer']
        if content_type == 'article':
            tags_to_remove.append('aside')

        for tag in soup(tags_to_remove):
            tag.decompose()

        # 본문 추출 (article 타입은 <article> 태그 우선)
        if content_type == 'article':
            article_tag = soup.find('article')
            text = article_tag.get_text() if article_tag else soup.get_text()
            max_length = MAX_TRANSCRIPT_LENGTH
        else:
            text = soup.get_text()
            max_length = MAX_TEXT_LENGTH

        # 텍스트 정리
        lines = (line.strip() for line in text.splitlines())
        text = '\n'.join(line for line in lines if line)

        if len(text) > max_length:
            text = text[:max_length]

        return {
            'title': title,
            'content': text
        }, None

    except Exception as e:
        return None, str(e)


# ============================================================
# 콘텐츠 분석 (기존 telegram_bot/content_analyzer.py에서 가져옴)
# ============================================================

def detect_content_structure(text, url):
    """콘텐츠 성향 자동 감지"""
    # URL 기반 빠른 판단
    url_lower = url.lower()
    if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
        return 'video_lecture'
    if any(kw in url_lower for kw in ['tutorial', 'guide', 'how-to', 'howto']):
        return 'tutorial'
    if any(kw in url_lower for kw in ['news', 'announcement', 'release']):
        return 'news'
    if any(kw in url_lower for kw in ['docs', 'documentation', 'reference', 'api']):
        return 'reference'

    # 텍스트 기반 판단
    text_lower = text[:1000].lower()
    if any(kw in text_lower for kw in ['step 1', 'step 2', '단계', '방법', 'how to']):
        return 'tutorial'
    if any(kw in text_lower for kw in ['announced', 'released', '발표', '출시']):
        return 'news'

    return 'general'


def get_structure_prompt(content_category, title, url, text):
    """콘텐츠 카테고리별 맞춤 프롬프트 생성 - 기존 telegram_bot/content_analyzer.py"""

    prompts = {
        'tutorial': f"""다음 튜토리얼/가이드를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(이 튜토리얼의 핵심을 1-2문장으로 요약)

---

## 개요
(이 튜토리얼이 다루는 내용을 2-3문장으로)

---

## 사전 준비사항
- (필요한 지식)
- (필요한 도구)
- (환경 설정)

---

## 단계별 가이드

### Step 1: 제목
- 핵심 내용
- 주의사항

### Step 2: 제목
- 핵심 내용

(필요한 만큼 단계 추가)

---

## 핵심 포인트
- (중요한 개념이나 팁 1)
- (중요한 개념이나 팁 2)
- (중요한 개념이나 팁 3)

---

## 실전 활용
(실무에서 어떻게 적용할 수 있는지)

---

## AI 분석
(이 튜토리얼의 실용성, 정확성, 최신성, 장단점 등을 평가)
""",

        'technical_article': f"""다음 기술 블로그/아티클을 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(글의 핵심을 1-2문장으로 요약)

---

## 문제 정의
(다루는 문제나 배경을 설명)

---

## 해결 방법
(제시하는 솔루션이나 접근법)

---

## 기술적 세부사항
(중요한 기술적 내용, 코드가 있다면 설명)

---

## 장단점

**장점**:
- (장점 1)
- (장점 2)

**한계**:
- (한계 1)
- (한계 2)

---

## 실무 적용
(실제 프로젝트에 어떻게 적용할 수 있는지)

---

## 핵심 Takeaway
- (실용적인 인사이트 1)
- (실용적인 인사이트 2)
- (실용적인 인사이트 3)

---

## AI 분석
(제시된 솔루션의 적합성, 확장성, 성능, 보안, 유지보수성 등을 평가)
""",

        'news': f"""다음 뉴스/업데이트를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(핵심 내용을 1-2문장으로 요약)

---

## 주요 사실

| 항목 | 내용 |
|------|------|
| 무엇이 (What) | |
| 누가 (Who) | |
| 언제 (When) | |
| 어디서 (Where) | |
| 왜 (Why) | |

---

## 상세 내용
(중요한 세부사항을 설명)

---

## 영향 및 의미
(이 소식이 가지는 의미와 영향)

---

## 향후 전망
(예상되는 변화나 후속 조치)

---

## AI 분석
(이 뉴스의 중요성, 신뢰성, 파급효과 등을 분석)
""",

        'video_lecture': f"""다음 영상 강의를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(이 강의의 핵심을 1-2문장으로 요약)

---

## 강의 개요
(이 강의가 다루는 내용 2-3문장)

---

## 학습 목표
- (학습 목표 1)
- (학습 목표 2)
- (학습 목표 3)

---

## 주요 내용

### 파트 1: 제목
- 핵심 내용
- 중요 개념

### 파트 2: 제목
- 핵심 내용
- 중요 개념

(필요한 만큼 파트 추가)

---

## 핵심 개념 정리
- (핵심 개념 1)
- (핵심 개념 2)
- (핵심 개념 3)

---

## 실습/예제
(소개된 예제나 실습이 있다면)

---

## AI 분석
(강의 내용의 정확성, 실무 적용 가능성, 난이도 적절성 평가)
""",

        'reference': f"""다음 레퍼런스/문서를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(이 문서의 핵심을 1-2문장으로 요약)

---

## 문서 개요
(이 문서의 목적과 범위)

---

## 주요 섹션

### 섹션 1: 제목
(내용 요약)

### 섹션 2: 제목
(내용 요약)

---

## 핵심 API/기능
- (주요 기능이나 API 1)
- (주요 기능이나 API 2)

---

## 사용 예제
(언급된 예제가 있다면)

---

## 주의사항
- (중요한 제약사항 1)
- (주의점 2)

---

## AI 분석
(이 API/도구의 장단점, Best Practice, 더 나은 활용법 등)
""",

        'general': f"""다음 웹페이지를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 작성**:

## TL;DR
(핵심 내용을 1-2문장으로 요약)

---

## 주요 내용
(중요한 내용을 설명)

---

## 핵심 포인트
- (실용적인 정보 1)
- (실용적인 정보 2)
- (실용적인 정보 3)

---

## AI 분석
(이 콘텐츠의 신뢰성, 유용성, 보완할 점 등을 평가)
"""
    }

    return prompts.get(content_category, prompts['general'])


# ============================================================
# AI 분석 함수
# ============================================================

def analyze_content(gemini, url, content, title=""):
    """AI로 콘텐츠 분석 (카테고리 + 1줄 요약 + 상세 요약)"""

    # 1. 콘텐츠 구조 감지
    content_category = detect_content_structure(content, url)
    logger.info(f"콘텐츠 카테고리 감지: {content_category}")

    # 2. 카테고리 분류 (Second Brain 카테고리)
    category_prompt = f"""다음 콘텐츠를 분석해서 가장 적합한 카테고리를 선택하세요.

URL: {url}
제목: {title}
내용:
{content[:2000]}

**카테고리 옵션** (반드시 이 중에서만 선택):
{', '.join(VALID_CATEGORIES)}

**규칙**:
1. 가장 관련성 높은 카테고리 1-2개 선택
2. 쉼표로 구분해서 출력
3. 카테고리명만 출력 (설명 없이)

예시 출력: AI, Technology"""

    try:
        category_response = gemini.generate(category_prompt)
        categories = [c.strip() for c in category_response.strip().split(',')]
        categories = [c for c in categories if c in VALID_CATEGORIES]
        if not categories:
            categories = ['Personal']
    except Exception as e:
        logger.warning(f"카테고리 분류 실패: {e}")
        categories = ['Personal']

    # 3. 1줄 요약
    summary_prompt = f"""다음 콘텐츠를 **한 문장**으로 요약하세요.

URL: {url}
제목: {title}
내용:
{content[:3000]}

**규칙**:
1. 핵심 내용만 담은 1문장
2. 50자 이내
3. 요약문만 출력 (설명 없이)"""

    try:
        one_line_summary = gemini.generate(summary_prompt).strip()
        if len(one_line_summary) > 100:
            one_line_summary = one_line_summary[:97] + "..."
    except Exception as e:
        logger.warning(f"1줄 요약 생성 실패: {e}")
        one_line_summary = "요약 생성 실패"

    # 4. 상세 요약 (기존 KnowledgeBank 형식 - 카테고리별 맞춤 프롬프트)
    detail_prompt = get_structure_prompt(content_category, title, url, content[:8000])

    try:
        detailed_summary = gemini.generate(detail_prompt)
    except Exception as e:
        logger.warning(f"상세 요약 생성 실패: {e}")
        detailed_summary = "상세 요약 생성에 실패했습니다."

    return {
        'categories': categories,
        'one_line_summary': one_line_summary,
        'detailed_summary': detailed_summary,
        'content_category': content_category
    }


# ============================================================
# Markdown to Notion 변환
# ============================================================

def markdown_to_notion_blocks(markdown_text):
    """Markdown을 Notion 블록으로 변환"""
    blocks = []
    lines = markdown_text.split('\n')

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        if not line:
            i += 1
            continue

        # 제목 (##, ###)
        if line.startswith('## '):
            blocks.append({
                'object': 'block',
                'type': 'heading_2',
                'heading_2': {
                    'rich_text': [{'type': 'text', 'text': {'content': line[3:]}}]
                }
            })
        elif line.startswith('### '):
            blocks.append({
                'object': 'block',
                'type': 'heading_3',
                'heading_3': {
                    'rich_text': [{'type': 'text', 'text': {'content': line[4:]}}]
                }
            })
        # 구분선
        elif line == '---':
            blocks.append({
                'object': 'block',
                'type': 'divider',
                'divider': {}
            })
        # 테이블 (간단 처리)
        elif line.startswith('|'):
            blocks.append({
                'object': 'block',
                'type': 'paragraph',
                'paragraph': {
                    'rich_text': [{'type': 'text', 'text': {'content': line}}]
                }
            })
        # 리스트
        elif line.startswith('- '):
            blocks.append({
                'object': 'block',
                'type': 'bulleted_list_item',
                'bulleted_list_item': {
                    'rich_text': [{'type': 'text', 'text': {'content': line[2:]}}]
                }
            })
        # 볼드 텍스트 (** **)
        elif line.startswith('**') and line.endswith('**'):
            blocks.append({
                'object': 'block',
                'type': 'paragraph',
                'paragraph': {
                    'rich_text': [{
                        'type': 'text',
                        'text': {'content': line.strip('*')},
                        'annotations': {'bold': True}
                    }]
                }
            })
        # 일반 텍스트
        elif line:
            blocks.append({
                'object': 'block',
                'type': 'paragraph',
                'paragraph': {
                    'rich_text': [{'type': 'text', 'text': {'content': line}}]
                }
            })

        i += 1

    return blocks


# ============================================================
# 항목 처리
# ============================================================

def process_item(notion, gemini, item):
    """개별 항목 처리"""
    page_id = item['id']
    properties = item['properties']

    # Title 추출
    title_prop = properties.get('Title', {}) or properties.get('Name', {})
    title_list = title_prop.get('title', [])
    title = title_list[0]['plain_text'] if title_list else 'Untitled'

    # URL 추출
    url_prop = properties.get('URL', {})
    url = url_prop.get('url', '')

    # Title에 YouTube 링크가 있는 경우 처리
    youtube_pattern = r'(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[\w\-]+'
    title_has_youtube = re.search(youtube_pattern, title)

    if title_has_youtube and not url:
        # Title에서 YouTube URL 추출
        url = title_has_youtube.group(0)
        if not url.startswith('http'):
            url = 'https://' + url

        logger.info(f"Title에서 YouTube URL 발견: {url}")

        # URL 필드 업데이트
        try:
            notion.update_page(page_id, {
                'URL': {'url': url}
            })
            logger.info("URL 필드로 이동 완료")
        except Exception as e:
            logger.error(f"URL 필드 업데이트 실패: {e}")

    if not url:
        logger.warning(f"URL이 없는 항목 스킵: {title}")
        return False

    logger.info(f"처리 중: {title} ({url})")

    # URL 타입에 따라 콘텐츠 가져오기
    url_type = detect_url_type(url)
    logger.info(f"URL 타입: {url_type}")

    if url_type == 'youtube':
        result, error = fetch_youtube_content(url)
    elif url_type == 'x':
        result, error = fetch_x_content(url)
    elif url_type == 'article':
        result, error = fetch_webpage_content(url, content_type='article')
    else:
        result, error = fetch_webpage_content(url, content_type='webpage')

    if error:
        logger.error(f"콘텐츠 가져오기 실패: {error}")
        notion.update_page(page_id, {
            'Notes': {
                'rich_text': [{'type': 'text', 'text': {'content': f'[분석 실패] {error}'}}]
            }
        })
        return False

    content = result['content']
    webpage_title = result.get('title', title)

    # AI 분석
    analysis = analyze_content(gemini, url, content, webpage_title)

    # 상세요약 페이지 생성 (타이틀 페이지의 하위 페이지로)
    summary_page_id = None
    try:
        summary_page = notion.create_page(
            parent={'page_id': page_id},
            properties={
                'title': {
                    'title': [{'type': 'text', 'text': {'content': '상세요약'}}]
                }
            }
        )

        summary_page_id = summary_page.get('id')

        # 상세요약 페이지에 내용 추가
        blocks = markdown_to_notion_blocks(analysis['detailed_summary'])
        if blocks:
            for i in range(0, len(blocks), 100):
                chunk = blocks[i:i+100]
                notion.append_blocks(summary_page_id, chunk)

    except Exception as e:
        logger.error(f"상세요약 페이지 생성 실패: {e}")
        summary_page_id = None

    # Second Brain 항목 업데이트
    update_properties = {
        'Category': {
            'multi_select': [{'name': cat} for cat in analysis['categories']]
        },
        'Notes': {
            'rich_text': [{'type': 'text', 'text': {'content': analysis['one_line_summary']}}]
        }
    }

    # Title에 YouTube URL이 있었던 경우 -> Title을 영상 제목으로 업데이트
    if title_has_youtube and webpage_title:
        # Title 또는 Name 필드 업데이트 (Notion DB 설정에 따라 다름)
        title_field = 'Title' if 'Title' in properties else 'Name'
        update_properties[title_field] = {
            'title': [{'type': 'text', 'text': {'content': webpage_title[:100]}}]
        }
        logger.info(f"Title 업데이트: {webpage_title[:50]}...")

    # Summary 필드: 페이지 멘션 (Rich Text)
    if summary_page_id:
        update_properties['Summary'] = {
            'rich_text': [
                {
                    'type': 'mention',
                    'mention': {
                        'type': 'page',
                        'page': {'id': summary_page_id}
                    }
                }
            ]
        }

    try:
        notion.update_page(page_id, update_properties)
        logger.info(f"완료: {title}")
        return True
    except Exception as e:
        logger.error(f"Notion 업데이트 실패: {e}")
        try:
            del update_properties['Summary']
            notion.update_page(page_id, update_properties)
            logger.info(f"완료 (Summary 제외): {title}")
            return True
        except Exception as e2:
            logger.error(f"재시도 실패: {e2}")
            return False


# ============================================================
# 메인 함수
# ============================================================

def main():
    """메인 함수"""
    if not NOTION_TOKEN:
        logger.error("NOTION_TOKEN 환경 변수가 설정되지 않았습니다")
        return

    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다")
        return

    logger.info("Notion 자동 요약 시작")
    logger.info(f"Database ID: {SECOND_BRAIN_DATABASE_ID}")

    notion = NotionClient(NOTION_TOKEN)
    gemini = GeminiClient(GOOGLE_API_KEY)

    # Notes가 비어있거나 실패 메시지로 시작하는 항목 쿼리
    filter_obj = {
        'or': [
            {
                'property': 'Notes',
                'rich_text': {
                    'is_empty': True
                }
            },
            {
                'property': 'Notes',
                'rich_text': {
                    'starts_with': '[분석 실패]'
                }
            },
            {
                'property': 'Notes',
                'rich_text': {
                    'equals': '요약 생성 실패'
                }
            }
        ]
    }

    try:
        result = notion.query_database(SECOND_BRAIN_DATABASE_ID, filter_obj)
        items = result.get('results', [])

        logger.info(f"처리할 항목: {len(items)}개")

        if not items:
            logger.info("처리할 새 항목이 없습니다")
            return

        success_count = 0
        for i, item in enumerate(items):
            try:
                if process_item(notion, gemini, item):
                    success_count += 1

                # Gemini API Rate Limit 방지: 항목 간 3초 대기
                if i < len(items) - 1:
                    time.sleep(3)
            except Exception as e:
                logger.error(f"항목 처리 중 오류: {e}")
                continue

        logger.info(f"완료: {success_count}/{len(items)}개 처리됨")

    except Exception as e:
        logger.error(f"데이터베이스 쿼리 실패: {e}")
        raise


if __name__ == '__main__':
    main()
