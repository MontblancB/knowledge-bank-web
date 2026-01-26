"""
URL 처리 핸들러
"""
import re
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
from config import (
    YOUTUBE_PATH, ARTICLES_PATH, WEBCLIPS_PATH, X_PATH,
    gemini_model, USER_AGENT, MAX_TEXT_LENGTH, MAX_TRANSCRIPT_LENGTH,
    get_save_path
)
from content_analyzer import (
    generate_smart_title,
    detect_content_structure,
    generate_smart_tags,
    get_structure_prompt
)

# 로깅 설정
logger = logging.getLogger(__name__)

# config에서 초기화된 Gemini 모델 사용
model = gemini_model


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
        'techcrunch.com', 'dev.to', 'hashnode.dev'
    ]
    return any(domain in url.lower() for domain in article_domains)


def handle_youtube(url):
    """YouTube URL 처리"""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        import yt_dlp

        # 1. Video ID 추출
        video_id = extract_video_id(url)
        if not video_id:
            return {
                'success': False,
                'error': 'YouTube URL에서 Video ID를 찾을 수 없습니다.'
            }

        # 2. 자막 가져오기 (최신 API 1.2.3 사용)
        transcript_text = None
        language = 'en'

        try:
            api = YouTubeTranscriptApi()

            # 우선순위로 시도: 한국어 -> 영어 -> 첫 번째 사용 가능한 자막
            languages_to_try = [['ko'], ['en'], ['ko', 'en']]

            for langs in languages_to_try:
                try:
                    transcript_obj = api.fetch(video_id, languages=langs)
                    # FetchedTranscript를 텍스트로 변환
                    transcript_text = ' '.join([snippet.text for snippet in transcript_obj])
                    language = langs[0]
                    break
                except Exception as e:
                    logger.warning(f"자막 언어 {langs} 시도 실패: {e}")
                    continue

            # 모든 언어 시도 실패 시, 사용 가능한 자막 확인
            if not transcript_text:
                # 사용 가능한 자막 목록 출력
                available = api.list(video_id)
                raise Exception(f"한국어/영어 자막을 찾을 수 없습니다.\n\n사용 가능한 자막:\n{str(available)[:200]}")

        except Exception as e:
            return {
                'success': False,
                'error': f'자막을 가져올 수 없습니다.\n\n원인: {str(e)}\n\n💡 팁:\n- 영상에 한국어 또는 영어 자막이 있는지 확인하세요\n- 비공개 영상은 처리할 수 없습니다'
            }

        # 3. 제목 가져오기
        try:
            ydl_opts = {'quiet': True, 'no_warnings': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'YouTube Video')
        except Exception as e:
            logger.warning(f"제목 가져오기 실패: {e}")
            title = 'YouTube Video'

        # 4. 콘텐츠 구조 분석
        content_category = detect_content_structure(transcript_text[:1000], url)

        # 5. 맞춤 프롬프트로 요약
        prompt = get_structure_prompt(
            content_category=content_category,
            title=title,
            url=url,
            text=transcript_text[:15000]
        )

        response = model.generate_content(prompt)
        summary = response.text

        # 6. 스마트 제목 생성
        smart_title = generate_smart_title(title, transcript_text[:500], 'youtube')

        # 7. 자동 태그 생성
        tags = generate_smart_tags(title, summary, 'youtube')

        # 8. Markdown 파일 생성
        file_path = save_youtube_markdown(
            original_title=title,
            smart_title=smart_title,
            url=url,
            content=summary,
            language=language,
            tags=tags,
            content_category=content_category
        )

        return {
            'success': True,
            'file_path': str(file_path.name),
            'full_path': str(file_path),
            'type': 'youtube',
            'title': title,
            'smart_title': smart_title,
            'tags': tags,
            'content_category': content_category
        }

    except Exception as e:
        return {
            'success': False,
            'error': f"YouTube 처리 중 오류: {str(e)}"
        }


def extract_video_id(url):
    """YouTube URL에서 Video ID 추출"""
    import re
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


def save_youtube_markdown(original_title, smart_title, url, content, language, tags, content_category):
    """YouTube Markdown 파일 저장 (Obsidian 최적화 버전)"""
    date_str = datetime.now().strftime("%Y%m%d")
    filename = f"{smart_title}_{date_str}.md"

    # 동적 폴더 경로 생성 (Youtube/content_category/)
    save_path = get_save_path('youtube', content_category)
    file_path = save_path / filename

    # 태그를 YAML 형식으로
    tags_yaml = ', '.join(tags)

    # 태그를 해시태그 형식으로
    hashtags = ' '.join([f'#{tag}' for tag in tags])

    markdown_content = f"""---
title: "{original_title}"
short_title: "{smart_title}"
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
source: {url}
source_type: youtube
content_category: {content_category}
language: {language}
tags: [{tags_yaml}]
status: unread
saved_via: telegram
---

# {original_title}

> [!info]+ 📹 영상 정보
> | 항목 | 내용 |
> |------|------|
> | 📂 타입 | {content_category.replace('_', ' ').title()} |
> | 🌐 언어 | {language} |
> | 📅 저장일 | {datetime.now().strftime("%Y-%m-%d")} |
> | 🔗 원본 | [YouTube에서 보기]({url}) |

---

{content}

---

## 🔗 관련 정보

> [!note]+ 태그 및 연결
> **태그**: {hashtags}
>
> **관련 노트**: (Obsidian에서 연결할 노트를 추가하세요)
> -

"""

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)

    return file_path


def fetch_and_parse_webpage(url, content_type='webpage'):
    """
    웹페이지 공통 처리 함수
    
    Args:
        url: 처리할 URL
        content_type: 'webpage' 또는 'article'
    """
    try:
        # 1. 웹페이지 다운로드
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # 2. HTML 파싱
        soup = BeautifulSoup(response.text, 'html.parser')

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
            max_length = MAX_TRANSCRIPT_LENGTH  # 15000
        else:
            text = soup.get_text()
            max_length = MAX_TEXT_LENGTH  # 10000

        # 텍스트 정리
        lines = (line.strip() for line in text.splitlines())
        text = '\n'.join(line for line in lines if line)

        # 길이 제한
        if len(text) > max_length:
            text = text[:max_length]

        # 3. 콘텐츠 구조 분석
        content_category = detect_content_structure(text[:1000], url)

        # 4. 맞춤 프롬프트로 요약
        prompt = get_structure_prompt(
            content_category=content_category,
            title=title,
            url=url,
            text=text
        )

        ai_response = model.generate_content(prompt)
        summary = ai_response.text

        # 5. 스마트 제목 생성
        smart_title = generate_smart_title(title, text[:500], content_type)

        # 6. 자동 태그 생성
        tags = generate_smart_tags(title, summary, content_type)

        # 7. Markdown 파일 생성 (동적 폴더 경로 사용)
        file_path = save_to_markdown(
            original_title=title,
            smart_title=smart_title,
            url=url,
            content=summary,
            source_type=content_type,
            tags=tags,
            content_category=content_category
        )

        return {
            'success': True,
            'file_path': str(file_path.name),
            'full_path': str(file_path),
            'type': content_type,
            'title': title,
            'smart_title': smart_title,
            'tags': tags,
            'content_category': content_category
        }

    except Exception as e:
        logger.error(f"{content_type} 처리 중 오류: {e}")
        return {
            'success': False,
            'error': f"{content_type} 처리 중 오류: {str(e)}"
        }


def handle_webpage(url):
    """일반 웹페이지 처리"""
    return fetch_and_parse_webpage(url, content_type='webpage')


def handle_article(url):
    """블로그/뉴스 기사 처리"""
    return fetch_and_parse_webpage(url, content_type='article')


def save_to_markdown(original_title, smart_title, url, content, source_type, tags, content_category):
    """Markdown 파일로 저장 (Obsidian 최적화 버전)"""
    # 파일명 생성
    date_str = datetime.now().strftime("%Y%m%d")
    filename = f"{smart_title}_{date_str}.md"

    # 동적 폴더 경로 생성 (source_type/content_category/)
    save_path = get_save_path(source_type, content_category)
    file_path = save_path / filename

    # 태그를 YAML 형식으로
    tags_yaml = ', '.join(tags)

    # 태그를 해시태그 형식으로
    hashtags = ' '.join([f'#{tag}' for tag in tags])

    # 소스 타입별 이모지와 라벨
    type_info = {
        'article': ('📄', 'Article'),
        'webpage': ('🌐', 'Webpage'),
        'youtube': ('📹', 'YouTube')
    }
    emoji, type_label = type_info.get(source_type, ('📝', 'Content'))

    # YAML frontmatter + 본문
    markdown_content = f"""---
title: "{original_title}"
short_title: "{smart_title}"
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
source: {url}
source_type: {source_type}
content_category: {content_category}
tags: [{tags_yaml}]
status: unread
saved_via: telegram
---

# {original_title}

> [!info]+ {emoji} 콘텐츠 정보
> | 항목 | 내용 |
> |------|------|
> | 📂 타입 | {type_label} / {content_category.replace('_', ' ').title()} |
> | 📅 저장일 | {datetime.now().strftime("%Y-%m-%d")} |
> | 🔗 원본 | [원문 보기]({url}) |

---

{content}

---

## 🔗 관련 정보

> [!note]+ 태그 및 연결
> **태그**: {hashtags}
>
> **관련 노트**: (Obsidian에서 연결할 노트를 추가하세요)
> -

"""

    # 파일 저장
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)

    return file_path


def handle_x(url):
    """X/Twitter 트윗 처리 - FixTweet API 사용"""
    try:
        import json
        
        # 1. URL에서 username과 tweet_id 추출
        tweet_info = extract_tweet_info(url)
        if not tweet_info:
            return {
                'success': False,
                'error': 'X/Twitter URL에서 트윗 정보를 추출할 수 없습니다.'
            }
        
        username, tweet_id = tweet_info
        
        # 2. FixTweet API 호출
        api_url = f"https://api.fxtwitter.com/{username}/status/{tweet_id}"
        headers = {'User-Agent': USER_AGENT}
        
        response = requests.get(api_url, headers=headers, timeout=30)
        
        if response.status_code != 200:
            return {
                'success': False,
                'error': f'FixTweet API 오류: HTTP {response.status_code}'
            }
        
        data = response.json()
        
        if data.get('code') != 200:
            return {
                'success': False,
                'error': f'트윗을 가져올 수 없습니다: {data.get("message", "알 수 없는 오류")}'
            }
        
        tweet = data.get('tweet', {})
        
        # 3. 트윗 데이터 추출
        author = tweet.get('author', {})
        author_name = author.get('name', 'Unknown')
        author_screen_name = author.get('screen_name', 'unknown')
        tweet_text = tweet.get('text', '')
        created_at = tweet.get('created_at', '')
        likes = tweet.get('likes', 0)
        retweets = tweet.get('retweets', 0)
        views = tweet.get('views', 0)
        lang = tweet.get('lang', 'unknown')
        
        # 4. 인용 트윗/Article 처리
        quote_content = ""
        quote = tweet.get('quote')
        if quote:
            quote_author = quote.get('author', {})
            quote_text = quote.get('text', '')
            quote_content = f"\n\n---\n\n## 📎 인용된 트윗\n\n**@{quote_author.get('screen_name', 'unknown')}** ({quote_author.get('name', 'Unknown')})\n\n{quote_text}"
            
            # Article 내용이 있으면 추가
            article = quote.get('article')
            if article:
                article_title = article.get('title', '')
                article_preview = article.get('preview_text', '')
                article_content = article.get('content', {})
                
                if article_content:
                    blocks = article_content.get('blocks', [])
                    article_text = '\n\n'.join([block.get('text', '') for block in blocks if block.get('text')])
                    quote_content += f"\n\n### 📄 Article: {article_title}\n\n{article_text[:5000]}"
        
        # 5. AI 요약 생성 (트윗이 길거나 Article이 있는 경우)
        full_content = tweet_text + quote_content
        summary = ""
        
        if len(full_content) > 500:
            try:
                prompt = f"""다음 X(Twitter) 트윗을 분석해서 핵심 요약을 작성하세요.

트윗 내용:
{full_content[:8000]}

**다음 형식으로 작성**:

## 핵심 요약
(트윗의 핵심 메시지를 2-3문장으로)

## 주요 포인트
- (중요한 내용 3-5개)

## 전문가 의견
(이 트윗이 다루는 주제에 대한 전문가적 관점과 추가 인사이트)
"""
                ai_response = model.generate_content(prompt)
                summary = ai_response.text
            except Exception as e:
                logger.warning(f"AI 요약 생성 실패: {e}")
                summary = ""
        
        # 6. 스마트 제목 생성
        smart_title = generate_smart_title(
            f"@{author_screen_name}: {tweet_text[:50]}",
            tweet_text,
            'x'
        )
        
        # 7. 태그 생성
        tags = generate_smart_tags(tweet_text, summary if summary else tweet_text, 'x')
        
        # 8. Markdown 저장 (동적 폴더 경로 사용)
        file_path = save_x_markdown(
            author_name=author_name,
            author_screen_name=author_screen_name,
            smart_title=smart_title,
            url=url,
            tweet_text=tweet_text,
            quote_content=quote_content,
            summary=summary,
            created_at=created_at,
            likes=likes,
            retweets=retweets,
            views=views,
            lang=lang,
            tags=tags,
            content_category='general'
        )
        
        return {
            'success': True,
            'file_path': str(file_path.name),
            'full_path': str(file_path),
            'type': 'x',
            'title': f"@{author_screen_name}",
            'smart_title': smart_title,
            'tags': tags,
            'content_category': 'x'
        }
        
    except Exception as e:
        logger.error(f"X/Twitter 처리 중 오류: {e}")
        return {
            'success': False,
            'error': f"X/Twitter 처리 중 오류: {str(e)}"
        }


def extract_tweet_info(url):
    """X/Twitter URL에서 username과 tweet_id 추출"""
    import re
    # x.com/username/status/1234567890 또는 twitter.com/username/status/1234567890
    pattern = r'(?:x\.com|twitter\.com)/([^/]+)/status/(\d+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1), match.group(2)
    return None


def save_x_markdown(author_name, author_screen_name, smart_title, url,
                    tweet_text, quote_content, summary, created_at,
                    likes, retweets, views, lang, tags, content_category='general'):
    """X 트윗을 Markdown으로 저장 (Obsidian 최적화 버전)"""
    date_str = datetime.now().strftime("%Y%m%d")
    filename = f"{smart_title}_{date_str}.md"

    # 동적 폴더 경로 생성 (X/content_category/)
    save_path = get_save_path('x', content_category)
    file_path = save_path / filename

    tags_yaml = ', '.join(tags)
    hashtags = ' '.join([f'#{tag}' for tag in tags])

    # title에서 줄바꿈 제거 (YAML 파싱 오류 방지)
    safe_title = tweet_text[:50].replace('\n', ' ').replace('\r', ' ').strip()

    markdown_content = f"""---
title: "@{author_screen_name}: {safe_title}..."
short_title: "{smart_title}"
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
source: {url}
source_type: x
author: "@{author_screen_name}"
author_name: "{author_name}"
tweet_date: "{created_at}"
likes: {likes}
retweets: {retweets}
views: {views}
language: {lang}
tags: [{tags_yaml}]
status: unread
saved_via: telegram
---

# 🐦 @{author_screen_name}의 트윗

> [!info]+ 트윗 정보
> | 항목 | 내용 |
> |------|------|
> | 👤 작성자 | **{author_name}** (@{author_screen_name}) |
> | 📅 작성일 | {created_at} |
> | ❤️ 좋아요 | {likes:,} |
> | 🔄 리트윗 | {retweets:,} |
> | 👁️ 조회수 | {views:,} |
> | 🔗 원본 | [X에서 보기]({url}) |

---

## 📝 트윗 본문

> [!quote] 원문
> {tweet_text}

{quote_content}

---

{summary if summary else ""}

---

## 🔗 관련 정보

> [!note]+ 태그 및 연결
> **태그**: {hashtags}
>
> **관련 노트**: (Obsidian에서 연결할 노트를 추가하세요)
> -

"""

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)

    return file_path


def convert_to_nitter_instance(url, instance):
    """X.com URL을 특정 Nitter 인스턴스 URL로 변환"""
    # URL에서 twitter.com 또는 x.com을 nitter 인스턴스로 변경
    nitter_url = url.replace('twitter.com', instance).replace('x.com', instance)

    # 쿼리 파라미터 제거 (s=12 등)
    if '?' in nitter_url:
        nitter_url = nitter_url.split('?')[0]

    # https:// 확인
    if not nitter_url.startswith('http'):
        nitter_url = 'https://' + nitter_url

    return nitter_url


def extract_tweet_content(soup):
    """Nitter HTML에서 트윗 내용 추출"""
    try:
        # Nitter의 트윗 내용 클래스
        tweet_content = soup.find('div', class_='tweet-content')

        if tweet_content:
            # 텍스트만 추출 (링크 제외)
            return tweet_content.get_text(strip=True)

        # 대체 방법: main-tweet 클래스
        main_tweet = soup.find('div', class_='main-tweet')
        if main_tweet:
            content_div = main_tweet.find('div', class_='tweet-content')
            if content_div:
                return content_div.get_text(strip=True)

        return None

    except Exception as e:
        return None


def extract_twitter_author(soup):
    """트윗 작성자 추출"""
    try:
        # 작성자 이름
        author_name = soup.find('a', class_='fullname')
        if author_name:
            return author_name.get_text(strip=True)

        # 대체: username
        username = soup.find('a', class_='username')
        if username:
            return username.get_text(strip=True)

        return "Unknown"

    except Exception as e:
        return "Unknown"


def process_url(url):
    """URL 처리 메인 함수"""
    url_type = detect_url_type(url)

    if url_type == 'youtube':
        return handle_youtube(url)
    elif url_type == 'x':
        return handle_x(url)
    elif url_type == 'article':
        return handle_article(url)
    else:
        return handle_webpage(url)
