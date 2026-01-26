# Telegram Bot - Knowledge Bank

모바일에서 링크를 공유하면 자동으로 Obsidian에 저장하는 Telegram 봇

---

## 🚀 빠른 시작

### 1. 패키지 설치

```bash
cd telegram_bot
pip install -r requirements.txt
```

### 2. 봇 실행

```bash
python bot.py
```

출력 예시:
```
🤖 Knowledge Bank Bot 시작 중...
📁 Vault 경로: /Users/.../Youtube
📹 YouTube: /Users/.../Youtube
📄 Articles: /Users/.../Youtube/Articles
🔖 WebClips: /Users/.../Youtube/WebClips
✅ 봇 준비 완료! 메시지를 기다리는 중...
```

---

## 📱 사용 방법

### 모바일에서

#### 방법 1: URL 직접 전송
1. Telegram 앱 열기
2. 봇 검색 (BotFather에서 만든 봇 이름)
3. URL 붙여넣기 & 전송

#### 방법 2: 공유하기 (추천!)
1. Safari/Chrome/YouTube 앱에서 공유 버튼
2. Telegram 선택
3. 봇 선택
4. 전송

### 봇 응답 예시

```
당신: https://www.youtube.com/watch?v=abc123

봇:
⏳ 처리 중입니다...
📹 타입: YOUTUBE
🔗 URL: https://www.youtube.com/watch?v=abc123

봇: (30초 후)
✅ 저장 완료!
📹 타입: YOUTUBE
📁 파일: 20260126_AI_에이전트_활용법.md
💡 Obsidian에서 확인하세요!
```

---

## 🎯 지원 콘텐츠

| 타입 | 예시 | 저장 위치 |
|------|------|-----------|
| YouTube | youtube.com, youtu.be | Youtube/ |
| 기사/블로그 | medium.com, blog, news | Articles/ |
| 일반 웹페이지 | 기타 모든 URL | WebClips/ |

---

## 🛠️ 명령어

- `/start` - 봇 시작 & 환영 메시지
- `/help` - 도움말 보기

---

## 📁 저장 파일 형식

```markdown
---
title: 제목
date: 2026-01-26 14:30:00
source: https://...
source_type: youtube | article | webpage
tags: [youtube, notes]
saved_via: telegram
---

# 제목

**출처**: [링크](https://...)
**저장 날짜**: 2026년 01월 26일

---

## 요약
...

## 주요 내용
...
```

---

## 🔧 문제 해결

### 봇이 응답하지 않음

```bash
# 1. 토큰 확인
echo $TELEGRAM_BOT_TOKEN

# 2. 봇 재시작
pkill -f bot.py
python bot.py
```

### YouTube 요약 실패

```bash
# 기존 스크립트 테스트
cd ../youtube_summarize
./yts "URL"
```

### 파일이 Obsidian에 안 보임

```bash
# 경로 확인
ls -la "$OBSIDIAN_VAULT_PATH"

# Obsidian에서 Vault 새로고침
```

---

## 🔐 보안

- `.env` 파일은 Git에 커밋하지 마세요
- 봇 토큰을 공유하지 마세요
- 특정 사용자만 허용하려면:
  ```bash
  # .env 파일에 추가
  TELEGRAM_ALLOWED_USERS=123456789,987654321
  ```

---

## 📊 24시간 운영

### 로컬 PC

```bash
nohup python bot.py > bot.log 2>&1 &
```

### 무료 클라우드

- **Railway.app**
- **Fly.io**
- **PythonAnywhere**

---

## 🎓 더 알아보기

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [python-telegram-bot 문서](https://python-telegram-bot.readthedocs.io/)
- [Obsidian](https://obsidian.md/)

---

**Made with ❤️ using AI**
