#!/bin/bash
# YouTube Summarizer 설치 스크립트

echo "🚀 YouTube Summarizer 설치를 시작합니다..."

# Python 패키지 설치
echo "📦 필요한 Python 패키지를 설치합니다..."
pip3 install youtube-transcript-api anthropic yt-dlp

# 실행 권한 부여
chmod +x youtube_summarizer.py
chmod +x yt

echo ""
echo "✅ 설치가 완료되었습니다!"
echo ""
echo "📝 사용 방법:"
echo "1. ANTHROPIC_API_KEY 환경변수를 설정하세요:"
echo "   export ANTHROPIC_API_KEY='your-api-key-here'"
echo ""
echo "2. YouTube 링크를 처리하려면:"
echo "   ./yt <YouTube_URL>"
echo ""
echo "   또는"
echo "   python3 youtube_summarizer.py <YouTube_URL>"
echo ""
echo "3. Obsidian vault 경로를 직접 지정하려면:"
echo "   ./yt <YouTube_URL> /path/to/obsidian/vault"
echo ""
