#!/bin/bash
# Notion Auto Summarize 로컬 실행 스크립트

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# .env 파일 로드
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
else
    echo "❌ .env 파일이 없습니다."
    echo "   .env.example을 .env로 복사하고 값을 입력하세요:"
    echo "   cp .env.example .env"
    exit 1
fi

# 필수 환경변수 확인
if [ -z "$NOTION_TOKEN" ] || [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ 필수 환경변수가 설정되지 않았습니다."
    echo "   .env 파일에 NOTION_TOKEN과 GOOGLE_API_KEY를 입력하세요."
    exit 1
fi

echo "🚀 Notion Auto Summarize 시작..."
echo "📅 $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# Python 스크립트 실행
python3 notion_auto_summarize.py

echo ""
echo "✅ 완료: $(date '+%Y-%m-%d %H:%M:%S')"
