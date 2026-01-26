#!/usr/bin/env python3
"""
YouTube 영상 요약 스크립트 (CLI 버전)
"""

import re
import os
import sys
from datetime import datetime
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
import yt_dlp

def extract_video_id(url):
    """URL에서 video_id 추출"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
        r'youtube\.com\/embed\/([^&\n?#]+)',
        r'youtube\.com\/v\/([^&\n?#]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_transcript(video_id):
    """YouTube 자막 가져오기"""
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id, languages=['ko', 'en'])
        full_text = ' '.join([entry.text for entry in transcript])
        language = transcript.language_code
        return full_text, language
    except Exception as e:
        raise Exception(f"자막을 가져올 수 없습니다: {str(e)}")

def get_video_title(video_id, transcript_text=""):
    """비디오 제목 가져오기 (다중 방법 시도)"""
    # 방법 1: yt-dlp 사용
    try:
        ydl_opts = {'quiet': True, 'no_warnings': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f'https://www.youtube.com/watch?v={video_id}', download=False)
            if info and 'title' in info:
                title = info['title']
                if title and title != video_id:
                    return title
    except:
        pass

    # 방법 2: Gemini로 자막에서 주제 추출
    if transcript_text and len(transcript_text) > 100:
        try:
            import google.generativeai as genai
            api_key = os.getenv('GOOGLE_API_KEY')
            if api_key:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-2.0-flash-exp')

                prompt = f"""다음 YouTube 자막을 보고, 이 영상의 주제를 한 문장으로 요약해주세요.
20자 이내로 간결하게 작성하세요.

자막:
{transcript_text[:1000]}
"""
                response = model.generate_content(prompt)
                subject = response.text.strip()
                if subject and len(subject) > 0:
                    # 특수문자 제거
                    subject = re.sub(r'[<>:"/\\|?*\n\r]', '', subject)
                    return subject[:50]
        except:
            pass

    # 방법 3: 기본값
    return f"YouTube_{video_id}"

def summarize_with_gemini(transcript_text, api_key):
    """Gemini로 요약"""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')

    prompt = f"""다음은 YouTube 동영상의 자막입니다. 이 내용을 아래 형식에 맞춰 한국어로 깔끔하게 정리해주세요:

**중요**: 섹션 제목에 이모지나 아이콘을 추가하지 마세요. 텍스트만 사용하세요.

## 개요
- 동영상의 주제와 목적을 2-3문장으로 요약

## 주요 내용
- 핵심 포인트들을 구조화하여 정리
- 섹션별로 나누어 설명
- 중요한 개념이나 용어는 강조

## 핵심 요약
- 가장 중요한 takeaway를 3-5개의 bullet point로 정리

## 전문가 의견
- 이 영상이 다루는 주제의 전문가 관점에서 내용의 정확성, 실용성, 보완할 점 등을 평가하고 추가 인사이트 제공

자막 내용:
{transcript_text}
"""

    response = model.generate_content(prompt)
    return response.text

def format_summary_for_obsidian(summary):
    """요약 내용을 Obsidian 스타일로 포맷팅 (heroicons 사용)"""
    formatted = summary

    # 먼저 모든 섹션 제목에서 기존 이모지 제거
    formatted = re.sub(r'## [^\w\s]*개요', '## 개요', formatted)
    formatted = re.sub(r'## [^\w\s]*주요 내용', '## 주요 내용', formatted)
    formatted = re.sub(r'## [^\w\s]*핵심 요약', '## 핵심 요약', formatted)
    formatted = re.sub(r'## [^\w\s]*전문가 의견', '## 전문가 의견', formatted)

    # 개요 섹션을 Callout으로 변환 (heroicons: document-text)
    formatted = re.sub(
        r'## 개요\n((?:(?!##).)*)',
        lambda m: f"> [!summary|document-text] 개요\n> " + m.group(1).strip().replace('\n', '\n> ') + "\n\n",
        formatted,
        flags=re.DOTALL
    )

    # 주요 내용에 heroicons 추가 (clipboard-document-list)
    formatted = formatted.replace("## 주요 내용", "## 📋 주요 내용")

    # 핵심 요약을 Callout으로 변환 (heroicons: light-bulb)
    formatted = re.sub(
        r'## 핵심 요약\n((?:(?!##).)*)',
        lambda m: f"> [!important|light-bulb] 핵심 요약\n> " + m.group(1).strip().replace('\n', '\n> ') + "\n\n",
        formatted,
        flags=re.DOTALL
    )

    # 전문가 의견을 Callout으로 변환 (heroicons: academic-cap)
    formatted = re.sub(
        r'## 전문가 의견\n((?:(?!##).)*)',
        lambda m: f"> [!note|academic-cap] 전문가 의견\n> " + m.group(1).strip().replace('\n', '\n> ') + "\n\n",
        formatted,
        flags=re.DOTALL
    )

    return formatted.strip()

def save_to_markdown(video_id, title, url, summary, language, output_dir="Youtube", obsidian_path=None):
    """Markdown 파일로 저장"""
    date_str = datetime.now().strftime("%Y%m%d")
    safe_title = re.sub(r'[<>:"/\\|?*]', '', title)
    filename = f"{date_str}_{safe_title[:50]}.md"

    # 요약을 Obsidian 스타일로 포맷팅
    summary_formatted = format_summary_for_obsidian(summary)

    content = f"""---
title: {title}
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
source: {url}
language: {language}
tags: [youtube, notes]
---

# 🎥 {title}

> [!info] 영상 정보
> **출처**: [{title}]({url})
> **정리 날짜**: {datetime.now().strftime("%Y년 %m월 %d일")}
> **자막 언어**: {language}

---

{summary_formatted}
"""

    # Obsidian Vault에 저장
    if obsidian_path:
        obsidian_youtube_dir = os.path.join(obsidian_path, "Youtube")
        os.makedirs(obsidian_youtube_dir, exist_ok=True)
        filepath = os.path.join(obsidian_youtube_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        return filepath

    # Obsidian 경로가 없으면 기본 경로에 저장
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return filepath

def main():
    if len(sys.argv) < 2:
        print("사용법: python3 yt_summarize.py <YouTube_URL> [Obsidian_Vault_Path]")
        print("예시: python3 yt_summarize.py https://youtu.be/VIDEO_ID")
        print("예시: python3 yt_summarize.py https://youtu.be/VIDEO_ID ~/Documents/Obsidian")
        sys.exit(1)

    youtube_url = sys.argv[1]
    obsidian_path = sys.argv[2] if len(sys.argv) > 2 else os.getenv('OBSIDIAN_VAULT_PATH')

    print("🎬 YouTube 요약을 시작합니다...")
    print(f"📹 URL: {youtube_url}\n")

    video_id = extract_video_id(youtube_url)
    if not video_id:
        print("❌ 유효하지 않은 YouTube URL입니다.")
        sys.exit(1)

    print(f"✅ Video ID: {video_id}")

    print("📥 자막을 가져오는 중...")
    transcript_text, language = get_transcript(video_id)
    print(f"✅ 자막 추출 완료 (언어: {language}, 길이: {len(transcript_text)} 문자)\n")

    print("📝 비디오 제목/주제를 가져오는 중...")
    title = get_video_title(video_id, transcript_text)
    print(f"✅ 제목: {title}\n")

    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("❌ GOOGLE_API_KEY 환경변수가 설정되지 않았습니다.")
        sys.exit(1)

    print("🤖 AI로 요약하는 중...")
    summary = summarize_with_gemini(transcript_text, api_key)
    print("✅ 요약 완료\n")

    print("💾 파일을 저장하는 중...")
    filepath = save_to_markdown(
        video_id, title, youtube_url, summary, language,
        obsidian_path=obsidian_path
    )
    print(f"✅ 저장 완료: {filepath}\n")

    print("=" * 60)
    print("📊 요약 결과")
    print("=" * 60)
    print(f"\n제목: {title}")
    print(f"Video ID: {video_id}")
    print(f"언어: {language}")
    print(f"자막 길이: {len(transcript_text)} 문자")
    print(f"저장 경로: {filepath}")
    print(f"\n{summary}")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
