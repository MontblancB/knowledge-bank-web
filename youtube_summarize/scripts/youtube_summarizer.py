#!/usr/bin/env python3
"""
YouTube 동영상 요약 및 정리 스크립트
YouTube 링크를 받아 자막을 추출하고 내용을 정리하여 저장합니다.
"""

import sys
import os
import re
from datetime import datetime
from pathlib import Path
import json

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api.formatters import TextFormatter
except ImportError:
    print("youtube-transcript-api가 설치되지 않았습니다.")
    print("설치하려면: pip3 install youtube-transcript-api")
    sys.exit(1)

try:
    import anthropic
except ImportError:
    print("anthropic 라이브러리가 설치되지 않았습니다.")
    print("설치하려면: pip3 install anthropic")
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
        # 한국어 자막 우선, 없으면 영어, 없으면 자동 생성 자막
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        try:
            transcript = transcript_list.find_transcript(['ko', 'en'])
        except:
            transcript = transcript_list.find_generated_transcript(['ko', 'en'])

        transcript_data = transcript.fetch()

        # 텍스트만 추출
        full_text = ' '.join([entry['text'] for entry in transcript_data])
        return full_text, transcript.language_code

    except Exception as e:
        print(f"자막을 가져오는 중 오류 발생: {e}")
        return None, None


def summarize_with_claude(transcript_text, api_key):
    """Claude API를 사용하여 내용 요약 및 정리"""
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""다음은 YouTube 동영상의 자막입니다. 이 내용을 아래 형식에 맞춰 한국어로 깔끔하게 정리해주세요:

## 개요
- 동영상의 주제와 목적을 2-3문장으로 요약

## 주요 내용
- 핵심 포인트들을 구조화하여 정리
- 섹션별로 나누어 설명
- 중요한 개념이나 용어는 강조

## 핵심 요약
- 가장 중요한 takeaway를 3-5개의 bullet point로 정리

## 추가 노트
- 특별히 주목할 만한 인사이트나 참고사항

자막 내용:
{transcript_text}
"""

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return message.content[0].text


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

    # yt-dlp가 없거나 실패한 경우 기본값 사용
    return f"YouTube_{video_id}"


def save_to_file(content, video_id, video_title, output_dir="Youtube"):
    """정리된 내용을 파일로 저장"""
    # Youtube 폴더 생성
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # 파일명 생성 (날짜_제목.md)
    today = datetime.now().strftime("%Y%m%d")
    safe_title = re.sub(r'[^\w\s-]', '', video_title).strip()
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    filename = f"{today}_{safe_title}.md"

    filepath = output_path / filename

    # 메타데이터 추가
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
        home / "Library" / "Mobile Documents" / "iCloud~md~obsidian" / "Documents"
    ]

    for path in common_paths:
        if path.exists():
            return path

    return None


def copy_to_obsidian(filepath, obsidian_vault=None):
    """Obsidian vault에 파일 복사"""
    if obsidian_vault is None:
        obsidian_vault = find_obsidian_vault()

    if obsidian_vault is None:
        print("Obsidian vault를 찾을 수 없습니다.")
        print("Obsidian vault 경로를 직접 지정해주세요.")
        return False

    obsidian_vault = Path(obsidian_vault)
    youtube_folder = obsidian_vault / "Youtube"
    youtube_folder.mkdir(exist_ok=True)

    import shutil
    dest_path = youtube_folder / filepath.name
    shutil.copy2(filepath, dest_path)

    print(f"Obsidian vault에 저장됨: {dest_path}")
    return True


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 youtube_summarizer.py <YouTube_URL> [Obsidian_Vault_경로]")
        sys.exit(1)

    youtube_url = sys.argv[1]
    obsidian_vault = sys.argv[2] if len(sys.argv) > 2 else None

    # API 키 확인
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        print("설정 방법: export ANTHROPIC_API_KEY='your-api-key'")
        sys.exit(1)

    print(f"YouTube URL 처리 중: {youtube_url}")

    # 비디오 ID 추출
    video_id = extract_video_id(youtube_url)
    if not video_id:
        print("유효하지 않은 YouTube URL입니다.")
        sys.exit(1)

    print(f"비디오 ID: {video_id}")

    # 자막 가져오기
    print("자막을 가져오는 중...")
    transcript, language = get_transcript(video_id)

    if not transcript:
        print("자막을 가져올 수 없습니다.")
        sys.exit(1)

    print(f"자막 언어: {language}")
    print(f"자막 길이: {len(transcript)} 문자")

    # Claude로 요약
    print("내용을 정리하는 중...")
    summary = summarize_with_claude(transcript, api_key)

    # 비디오 정보
    video_title = get_video_info(video_id)

    # 파일 저장
    print("파일로 저장하는 중...")
    filepath = save_to_file(summary, video_id, video_title)
    print(f"저장 완료: {filepath}")

    # Obsidian에 복사
    print("Obsidian vault에 복사하는 중...")
    copy_to_obsidian(filepath, obsidian_vault)

    print("\n✅ 완료!")
    print(f"📁 파일 위치: {filepath}")


if __name__ == "__main__":
    main()
