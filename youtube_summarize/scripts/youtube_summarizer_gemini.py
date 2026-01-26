#!/usr/bin/env python3
"""
YouTube 동영상 요약 및 정리 스크립트 (Google Gemini 버전)
YouTube 링크를 받아 자막을 추출하고 내용을 정리하여 저장합니다.
"""

import sys
import os
import re
from datetime import datetime
from pathlib import Path

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    print("youtube-transcript-api가 설치되지 않았습니다.")
    print("설치하려면: pip3 install youtube-transcript-api")
    sys.exit(1)

try:
    import google.generativeai as genai
except ImportError:
    print("google-generativeai 라이브러리가 설치되지 않았습니다.")
    print("설치하려면: pip3 install google-generativeai")
    sys.exit(1)


def extract_video_id(url):
    """YouTube URL에서 비디오 ID 추출"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
        r'youtube\.com\/embed\/([^&\n?#]+)',
        r'youtube\.com\/v\/([^&\n?#]+)'
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def get_transcript(video_id):
    """YouTube 비디오의 자막 가져오기"""
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        try:
            transcript = transcript_list.find_transcript(['ko', 'en'])
        except:
            transcript = transcript_list.find_generated_transcript(['ko', 'en'])

        transcript_data = transcript.fetch()
        full_text = ' '.join([entry['text'] for entry in transcript_data])
        return full_text, transcript.language_code

    except Exception as e:
        print(f"자막을 가져오는 중 오류 발생: {e}")
        return None, None


def summarize_with_gemini(transcript_text, api_key):
    """Google Gemini를 사용하여 내용 요약 및 정리"""
    genai.configure(api_key=api_key)
    # gemini-2.5-flash: 최신 안정 버전 (빠르고 무료)
    # gemini-3-flash-preview: 최신 프리뷰 버전
    model = genai.GenerativeModel('gemini-2.5-flash')

    prompt = f"""다음은 YouTube 동영상의 자막입니다. 이 내용을 아래 형식에 맞춰 한국어로 깔끔하게 정리해주세요:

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


def get_video_info(video_id):
    """비디오 정보 가져오기 (제목 등)"""
    try:
        import subprocess
        result = subprocess.run(
            ['yt-dlp', '--get-title', f'https://www.youtube.com/watch?v={video_id}'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception as e:
        print(f"비디오 제목을 가져오는 중 오류 (yt-dlp 사용): {e}")

    return f"YouTube_{video_id}"


def save_to_file(content, video_id, video_title, output_dir="Youtube"):
    """정리된 내용을 파일로 저장"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    today = datetime.now().strftime("%Y%m%d")
    safe_title = re.sub(r'[^\w\s-]', '', video_title).strip()
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    filename = f"{today}_{safe_title}.md"

    filepath = output_path / filename

    full_content = f"""---
title: {video_title}
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
source: https://www.youtube.com/watch?v={video_id}
tags: [youtube, notes]
---

# {video_title}

**출처**: [YouTube 링크](https://www.youtube.com/watch?v={video_id})
**정리 날짜**: {datetime.now().strftime("%Y년 %m월 %d일")}

---

{content}
"""

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(full_content)

    return filepath


def find_obsidian_vault():
    """Obsidian vault 경로 찾기"""
    home = Path.home()
    common_paths = [
        home / "Documents" / "Obsidian",
        home / "Obsidian",
        home / "Documents" / "Notes",
        home / "iCloud Drive (Archive)" / "Documents" / "Obsidian",
        home / "Library" / "Mobile Documents" / "iCloud~md~obsidian" / "Documents",
        home / "Desktop" / "Obsidian",
    ]

    for path in common_paths:
        if path.exists():
            # .obsidian 폴더가 있는지 확인
            obsidian_folders = list(path.rglob(".obsidian"))
            if obsidian_folders:
                return obsidian_folders[0].parent
            return path

    return None


def copy_to_obsidian(filepath, obsidian_vault=None):
    """Obsidian vault에 파일 복사"""
    if obsidian_vault is None:
        obsidian_vault = find_obsidian_vault()

    if obsidian_vault is None:
        print("\n⚠️  Obsidian vault를 찾을 수 없습니다.")
        print("다음 중 하나를 선택하세요:")
        print("1. Obsidian vault 경로를 직접 지정: python3 youtube_summarizer_gemini.py <URL> <vault_path>")
        print("2. Youtube 폴더에만 저장 (현재 상태)")
        return False

    obsidian_vault = Path(obsidian_vault)
    youtube_folder = obsidian_vault / "Youtube"
    youtube_folder.mkdir(exist_ok=True)

    import shutil
    dest_path = youtube_folder / filepath.name
    shutil.copy2(filepath, dest_path)

    print(f"\n✅ Obsidian vault에 저장됨: {dest_path}")
    return True


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 youtube_summarizer_gemini.py <YouTube_URL> [Obsidian_Vault_경로]")
        sys.exit(1)

    youtube_url = sys.argv[1]
    obsidian_vault = sys.argv[2] if len(sys.argv) > 2 else None

    # API 키 확인
    api_key = os.getenv('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("GOOGLE_API_KEY 또는 GEMINI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("설정 방법: export GOOGLE_API_KEY='your-api-key'")
        print("\nAPI 키 발급: https://aistudio.google.com/app/apikey")
        sys.exit(1)

    print(f"🎬 YouTube URL 처리 중: {youtube_url}")

    # 비디오 ID 추출
    video_id = extract_video_id(youtube_url)
    if not video_id:
        print("❌ 유효하지 않은 YouTube URL입니다.")
        sys.exit(1)

    print(f"📹 비디오 ID: {video_id}")

    # 자막 가져오기
    print("📝 자막을 가져오는 중...")
    transcript, language = get_transcript(video_id)

    if not transcript:
        print("❌ 자막을 가져올 수 없습니다.")
        sys.exit(1)

    print(f"🌐 자막 언어: {language}")
    print(f"📊 자막 길이: {len(transcript)} 문자")

    # Gemini로 요약
    print("🤖 Gemini AI로 내용을 정리하는 중...")
    try:
        summary = summarize_with_gemini(transcript, api_key)
    except Exception as e:
        print(f"❌ 요약 중 오류 발생: {e}")
        sys.exit(1)

    # 비디오 정보
    print("🔍 비디오 정보 가져오는 중...")
    video_title = get_video_info(video_id)

    # 파일 저장
    print("💾 파일로 저장하는 중...")
    filepath = save_to_file(summary, video_id, video_title)
    print(f"✅ 로컬 저장 완료: {filepath}")

    # Obsidian에 복사
    print("\n📔 Obsidian vault에 복사 시도 중...")
    copy_to_obsidian(filepath, obsidian_vault)

    print("\n🎉 완료!")
    print(f"📁 파일 위치: {filepath}")


if __name__ == "__main__":
    main()
