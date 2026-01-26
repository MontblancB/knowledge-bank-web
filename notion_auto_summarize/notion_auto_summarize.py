"""
Notion Second Brain 자동 요약 스크립트

새로운 항목(Notes가 비어있는)을 감지하여:
1. URL에서 콘텐츠 크롤링
2. AI로 카테고리 분류 + 1줄 요약 + 상세 요약 생성
3. Notion 업데이트 (Category, Notes, Summary 페이지 생성)
"""

import os
import re
import json
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime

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
NOTION_API_VERSION = '2022-06-28'

# 웹 크롤링용 헤더 (403 방지)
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

    def get_page(self, page_id):
        """페이지 정보 가져오기"""
        url = f'{self.base_url}/pages/{page_id}'
        response = requests.get(url, headers=self.headers)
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


def detect_url_type(url):
    """URL 타입 감지"""
    if 'youtube.com' in url or 'youtu.be' in url:
        return 'youtube'
    elif 'twitter.com' in url or 'x.com' in url:
        return 'x'
    else:
        return 'webpage'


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


def fetch_youtube_content(url):
    """YouTube 자막 가져오기"""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        video_id = extract_video_id(url)
        if not video_id:
            return None, "Video ID를 찾을 수 없습니다"

        api = YouTubeTranscriptApi()

        # 한국어 -> 영어 순으로 시도
        for langs in [['ko'], ['en'], ['ko', 'en']]:
            try:
                transcript_obj = api.fetch(video_id, languages=langs)
                text = ' '.join([snippet.text for snippet in transcript_obj])
                return text[:MAX_TEXT_LENGTH], None
            except:
                continue

        return None, "자막을 찾을 수 없습니다"

    except Exception as e:
        return None, str(e)


def extract_tweet_info(url):
    """X/Twitter URL에서 username과 tweet_id 추출"""
    pattern = r'(?:x\.com|twitter\.com)/([^/]+)/status/(\d+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1), match.group(2)
    return None, None


def fetch_x_content(url):
    """X/Twitter 콘텐츠 가져오기 (FixTweet API 사용)"""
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

        # 트윗 데이터 추출
        author_name = author.get('name', 'Unknown')
        author_screen_name = author.get('screen_name', 'unknown')
        tweet_text = tweet.get('text', '')
        created_at = tweet.get('created_at', '')

        # 인용 트윗 처리
        quote_content = ""
        quote = tweet.get('quote')
        if quote:
            quote_author = quote.get('author', {})
            quote_text = quote.get('text', '')
            quote_content = f"\n\n---\n인용된 트윗 (@{quote_author.get('screen_name', 'unknown')}):\n{quote_text}"

            # Article 내용이 있으면 추가
            article = quote.get('article')
            if article:
                article_title = article.get('title', '')
                article_content = article.get('content', {})
                if article_content:
                    blocks = article_content.get('blocks', [])
                    article_text = '\n\n'.join([block.get('text', '') for block in blocks if block.get('text')])
                    quote_content += f"\n\nArticle: {article_title}\n{article_text[:3000]}"

        full_content = f"@{author_screen_name} ({author_name}):\n\n{tweet_text}{quote_content}"

        return {
            'title': f"@{author_screen_name}의 트윗",
            'content': full_content[:MAX_TEXT_LENGTH],
            'author': author_screen_name,
            'created_at': created_at
        }, None

    except Exception as e:
        return None, str(e)


def fetch_webpage_content(url):
    """웹페이지 콘텐츠 가져오기"""
    try:
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # 제목 추출
        title_tag = soup.find('title')
        title = title_tag.get_text().strip() if title_tag else 'Untitled'

        # 불필요한 태그 제거
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            tag.decompose()

        # 본문 추출
        article = soup.find('article')
        text = article.get_text() if article else soup.get_text()

        # 텍스트 정리
        lines = (line.strip() for line in text.splitlines())
        text = '\n'.join(line for line in lines if line)

        return {
            'title': title,
            'content': text[:MAX_TEXT_LENGTH]
        }, None

    except Exception as e:
        return None, str(e)


def analyze_content(gemini, url, content, title=""):
    """AI로 콘텐츠 분석 (카테고리 + 1줄 요약 + 상세 요약)"""

    # 1. 카테고리 분류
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
        # 유효한 카테고리만 필터링
        categories = [c for c in categories if c in VALID_CATEGORIES]
        if not categories:
            categories = ['Personal']
    except:
        categories = ['Personal']

    # 2. 1줄 요약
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
        # 너무 길면 자르기
        if len(one_line_summary) > 100:
            one_line_summary = one_line_summary[:97] + "..."
    except:
        one_line_summary = "요약 생성 실패"

    # 3. 상세 요약 (기존 KnowledgeBank 형식)
    detail_prompt = get_detail_summary_prompt(url, title, content)

    try:
        detailed_summary = gemini.generate(detail_prompt)
    except:
        detailed_summary = "상세 요약 생성에 실패했습니다."

    return {
        'categories': categories,
        'one_line_summary': one_line_summary,
        'detailed_summary': detailed_summary
    }


def get_detail_summary_prompt(url, title, content):
    """상세 요약 프롬프트 (Notion 블록 형식)"""
    return f"""다음 콘텐츠를 분석해서 구조화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{content[:8000]}

**다음 형식으로 작성** (Notion에서 보기 좋게):

## TL;DR
(핵심 내용을 1-2문장으로 요약)

---

## 주요 내용

### 핵심 포인트 1
- 내용
- 내용

### 핵심 포인트 2
- 내용
- 내용

---

## 실용적 인사이트

- (실무에 적용할 수 있는 내용 1)
- (실무에 적용할 수 있는 내용 2)
- (실무에 적용할 수 있는 내용 3)

---

## AI 분석

(이 콘텐츠의 가치, 신뢰성, 추가로 고려할 점 등을 전문가 관점에서 분석)
"""


def markdown_to_notion_blocks(markdown_text):
    """Markdown을 Notion 블록으로 변환 (간단 버전)"""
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
        # 리스트
        elif line.startswith('- '):
            blocks.append({
                'object': 'block',
                'type': 'bulleted_list_item',
                'bulleted_list_item': {
                    'rich_text': [{'type': 'text', 'text': {'content': line[2:]}}]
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


def process_item(notion, gemini, item):
    """개별 항목 처리"""
    page_id = item['id']
    properties = item['properties']

    # Title 추출
    title_prop = properties.get('Title', {})
    title_list = title_prop.get('title', [])
    title = title_list[0]['plain_text'] if title_list else 'Untitled'

    # URL 추출
    url_prop = properties.get('URL', {})
    url = url_prop.get('url', '')

    if not url:
        logger.warning(f"URL이 없는 항목 스킵: {title}")
        return False

    logger.info(f"처리 중: {title} ({url})")

    # URL 타입에 따라 콘텐츠 가져오기
    url_type = detect_url_type(url)

    if url_type == 'youtube':
        content, error = fetch_youtube_content(url)
        if error:
            logger.error(f"YouTube 콘텐츠 가져오기 실패: {error}")
            # 실패 시 Notes에 에러 표시
            notion.update_page(page_id, {
                'Notes': {
                    'rich_text': [{'type': 'text', 'text': {'content': f'[분석 실패] {error}'}}]
                }
            })
            return False
        webpage_title = title
    elif url_type == 'x':
        result, error = fetch_x_content(url)
        if error:
            logger.error(f"X/Twitter 콘텐츠 가져오기 실패: {error}")
            notion.update_page(page_id, {
                'Notes': {
                    'rich_text': [{'type': 'text', 'text': {'content': f'[분석 실패] {error}'}}]
                }
            })
            return False
        content = result['content']
        webpage_title = result['title']
    else:
        result, error = fetch_webpage_content(url)
        if error:
            logger.error(f"웹페이지 콘텐츠 가져오기 실패: {error}")
            notion.update_page(page_id, {
                'Notes': {
                    'rich_text': [{'type': 'text', 'text': {'content': f'[분석 실패] {error}'}}]
                }
            })
            return False
        content = result['content']
        webpage_title = result['title']

    # AI 분석
    analysis = analyze_content(gemini, url, content, webpage_title)

    # 상세요약 페이지 생성
    summary_page = notion.create_page(
        parent={'page_id': page_id},  # 현재 항목의 하위 페이지로 생성
        properties={
            'title': {
                'title': [{'type': 'text', 'text': {'content': '상세요약'}}]
            }
        }
    )

    # 상세요약 페이지에 내용 추가
    blocks = markdown_to_notion_blocks(analysis['detailed_summary'])
    if blocks:
        # Notion API는 한 번에 100개 블록까지만 허용
        for i in range(0, len(blocks), 100):
            chunk = blocks[i:i+100]
            notion.append_blocks(summary_page['id'], chunk)

    summary_page_url = summary_page.get('url', '')

    # Second Brain 항목 업데이트
    update_properties = {
        'Category': {
            'multi_select': [{'name': cat} for cat in analysis['categories']]
        },
        'Notes': {
            'rich_text': [{'type': 'text', 'text': {'content': analysis['one_line_summary']}}]
        }
    }

    # Summary 필드가 URL 타입인 경우
    if summary_page_url:
        update_properties['Summary'] = {
            'url': summary_page_url
        }

    try:
        notion.update_page(page_id, update_properties)
        logger.info(f"완료: {title}")
        return True
    except Exception as e:
        logger.error(f"Notion 업데이트 실패: {e}")
        # Summary 필드 타입 오류일 수 있음 - Summary 없이 재시도
        try:
            del update_properties['Summary']
            notion.update_page(page_id, update_properties)
            logger.info(f"완료 (Summary 제외): {title}")
            return True
        except Exception as e2:
            logger.error(f"재시도 실패: {e2}")
            return False


def main():
    """메인 함수"""
    # 환경 변수 검증
    if not NOTION_TOKEN:
        logger.error("NOTION_TOKEN 환경 변수가 설정되지 않았습니다")
        return

    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다")
        return

    logger.info("Notion 자동 요약 시작")
    logger.info(f"Database ID: {SECOND_BRAIN_DATABASE_ID}")

    # 클라이언트 초기화
    notion = NotionClient(NOTION_TOKEN)
    gemini = GeminiClient(GOOGLE_API_KEY)

    # Notes가 비어있는 항목 쿼리
    filter_obj = {
        'property': 'Notes',
        'rich_text': {
            'is_empty': True
        }
    }

    try:
        result = notion.query_database(SECOND_BRAIN_DATABASE_ID, filter_obj)
        items = result.get('results', [])

        logger.info(f"처리할 항목: {len(items)}개")

        if not items:
            logger.info("처리할 새 항목이 없습니다")
            return

        success_count = 0
        for item in items:
            try:
                if process_item(notion, gemini, item):
                    success_count += 1
            except Exception as e:
                logger.error(f"항목 처리 중 오류: {e}")
                continue

        logger.info(f"완료: {success_count}/{len(items)}개 처리됨")

    except Exception as e:
        logger.error(f"데이터베이스 쿼리 실패: {e}")
        raise


if __name__ == '__main__':
    main()
