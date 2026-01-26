#!/bin/bash

# KnowledgeBank Vault 동기화 스크립트
# Obsidian vault의 변경사항을 Quartz content로 복사하고 GitHub에 자동 푸시

VAULT_PATH="/Users/se-hyunbaek/Library/Mobile Documents/iCloud~md~obsidian/Documents/KnowledgeBank"
CONTENT_PATH="./content"

echo "🔄 KnowledgeBank Vault 동기화 시작..."

# Obsidian vault에서 content로 복사
echo "📁 파일 복사 중..."
rsync -av --delete \
  --exclude='.obsidian' \
  --exclude='.DS_Store' \
  --exclude='Twitter' \
  "$VAULT_PATH/Youtube/" "$CONTENT_PATH/Youtube/"

rsync -av --delete \
  --exclude='.obsidian' \
  --exclude='.DS_Store' \
  "$VAULT_PATH/Articles/" "$CONTENT_PATH/Articles/"

rsync -av --delete \
  --exclude='.obsidian' \
  --exclude='.DS_Store' \
  "$VAULT_PATH/WebClips/" "$CONTENT_PATH/WebClips/"

# Git 상태 확인
if [[ -n $(git status -s) ]]; then
  echo "📝 변경사항 감지됨. Git 커밋 중..."

  git add content/
  git commit -m "📚 Sync: $(date '+%Y-%m-%d %H:%M:%S')"

  echo "🚀 GitHub에 푸시 중..."
  git push origin main

  echo "✅ 동기화 완료!"
else
  echo "✅ 변경사항 없음. 동기화 건너뜀."
fi
