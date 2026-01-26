#!/bin/bash
# YouTube Summarizer (Gemini 버전) 설치 스크립트

echo "🚀 YouTube Summarizer (Gemini 무료 버전) 설치를 시작합니다..."

# Python 패키지 설치
echo "📦 필요한 Python 패키지를 설치합니다..."
pip3 install youtube-transcript-api google-generativeai yt-dlp

# 실행 권한 부여
chmod +x youtube_summarizer_gemini.py
chmod +x ytg

echo ""
echo "✅ 설치가 완료되었습니다!"
echo ""
echo "📝 사용 방법:"
echo "1. Google AI Studio에서 무료 API 키를 발급받으세요:"
echo "   https://aistudio.google.com/app/apikey"
echo ""
echo "2. API 키를 환경변수로 설정하세요:"
echo "   export GOOGLE_API_KEY='your-api-key-here'"
echo ""
echo "   또는 ~/.zshrc에 추가:"
echo "   echo 'export GOOGLE_API_KEY=\"your-api-key-here\"' >> ~/.zshrc"
echo "   source ~/.zshrc"
echo ""
echo "3. YouTube 링크를 처리하려면:"
echo "   ./ytg <YouTube_URL>"
echo ""
echo "4. Obsidian vault 경로를 직접 지정하려면:"
echo "   ./ytg <YouTube_URL> /path/to/obsidian/vault"
echo ""
echo "💡 Gemini 1.5 Flash는 완전 무료로 사용할 수 있습니다!"
echo "   - 분당 15 요청"
echo "   - 일일 1500 요청"
echo "   - 빠른 속도와 긴 컨텍스트 지원"
echo ""
