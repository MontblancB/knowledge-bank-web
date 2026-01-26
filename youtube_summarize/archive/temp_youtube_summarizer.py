#!/usr/bin/env python3
"""
YouTube 영상 요약 스크립트
"""

import re
import os
from datetime import datetime
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai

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
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        # 한국어 또는 영어 자막 우선
        try:
            transcript = transcript_list.find_transcript(['ko', 'en'])
            language = transcript.language_code
        except:
            transcript = transcript_list.find_generated_transcript(['ko', 'en'])
            language = transcript.language_code + " (자동생성)"

        transcript_data = transcript.fetch()
        full_text = ' '.join([entry['text'] for entry in transcript_data])

        return full_text, language
    except Exception as e:
        raise Exception(f"자막을 가져올 수 없습니다: {str(e)}")

def summarize_with_gemini(transcript_text, api_key):
    """Gemini로 요약"""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')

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
{transcript_text[:15000]}
"""

    response = model.generate_content(prompt)
    return response.text

def main():
    # YouTube URL
    youtube_url = "https://youtu.be/0ZlDxNYdXf8?si=3S1cpijYgaJfkKhQ"

    print("🎬 YouTube 요약을 시작합니다...")
    print(f"📹 URL: {youtube_url}\n")

    # Video ID 추출
    video_id = extract_video_id(youtube_url)
    if not video_id:
        print("❌ 유효하지 않은 YouTube URL입니다.")
        return

    print(f"✅ Video ID: {video_id}")

    # 자막 가져오기
    print("📥 자막을 가져오는 중...")
    transcript_text, language = get_transcript(video_id)
    print(f"✅ 자막 추출 완료 (언어: {language}, 길이: {len(transcript_text)} 문자)\n")

    # Gemini로 요약
    print("🤖 AI로 요약하는 중...")
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("❌ GOOGLE_API_KEY 환경변수가 설정되지 않았습니다.")
        return

    summary = summarize_with_gemini(transcript_text, api_key)
    print("✅ 요약 완료\n")

    # 결과 출력
    print("=" * 60)
    print("📊 요약 결과")
    print("=" * 60)
    print(f"\nVideo ID: {video_id}")
    print(f"언어: {language}")
    print(f"자막 길이: {len(transcript_text)} 문자")
    print(f"\n{summary}")
    print("\n" + "=" * 60)

    # 파일 저장 정보 반환
    return {
        'video_id': video_id,
        'url': youtube_url,
        'language': language,
        'transcript_length': len(transcript_text),
        'summary': summary,
    }

if __name__ == "__main__":
    result = main()
