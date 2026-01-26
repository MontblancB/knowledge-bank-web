# YouTube Summarize

YouTube 영상을 자동으로 요약하고 Obsidian에 저장하는 AI 기반 도구

---

## 🚀 빠른 시작

```bash
# 최신 버전 (권장)
./yts "https://www.youtube.com/watch?v=VIDEO_ID"

# Gemini 버전
./ytg "https://www.youtube.com/watch?v=VIDEO_ID"

# Claude 버전
./yt "https://www.youtube.com/watch?v=VIDEO_ID"
```

---

## 📁 폴더 구조

```
youtube_summarize/
├── 📄 README.md                    # 이 파일
├── 🔑 .env                         # API 키 설정
├── 🎯 yt, ytg, yts                 # 실행 스크립트
│
├── 📂 Youtube/                     # 요약 결과 저장
├── 📂 scripts/                     # Python 스크립트
├── 📂 docs/                        # 문서
├── 📂 bin/                         # 설정 스크립트
├── 📂 youtube-summary/             # Claude Code Skill
└── 📂 archive/                     # 임시 파일
```

---

## ⚙️ 설정

`.env` 파일에 API 키를 설정하세요:

```bash
# Google Gemini API Key (무료)
GOOGLE_API_KEY=your-api-key-here

# Anthropic API Key (Claude, 유료) 
ANTHROPIC_API_KEY=your-api-key-here

# Obsidian Vault 경로 (선택)
OBSIDIAN_VAULT_PATH=/path/to/vault
```

---

## 📖 사용법

### 기본 사용

```bash
./yts "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Obsidian에 저장

```bash
./yts "URL" ~/Documents/Obsidian
```

### 지원 URL 형식

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`

---

## 🎯 주요 기능

✅ YouTube 자막 자동 추출 (한국어/영어)  
✅ AI 기반 구조화된 요약  
✅ Markdown 형식 자동 생성  
✅ Obsidian Vault 자동 저장  
✅ 메타데이터 자동 추가  
✅ 무료 AI 옵션 (Google Gemini)

---

## 📊 AI 백엔드 비교

| 항목 | Google Gemini | Anthropic Claude |
|------|---------------|------------------|
| **비용** | 완전 무료 | 유료 |
| **속도** | 빠름 | 빠름 |
| **품질** | 좋음 | 최고 |
| **일일 제한** | 1,500 요청 | 비용 기반 |
| **권장** | ✅ 일반 사용 | 🎯 프리미엄 품질 |

---

## 📚 상세 문서

- **빠른 시작**: `docs/QUICKSTART.md`
- **한국어 가이드**: `docs/시작하기.md`
- **사용 설명서**: `docs/사용가이드.md`
- **AI 옵션**: `docs/AI_OPTIONS.md`
- **Obsidian 연동**: `docs/OBSIDIAN_SETUP.md`
- **Claude Skill**: `docs/SKILL_USAGE.md`

---

## 🛠️ 기술 스택

- **언어**: Python 3.7+, TypeScript
- **AI**: Google Gemini, Anthropic Claude
- **라이브러리**:
  - `youtube-transcript-api` - 자막 추출
  - `google-generativeai` - Gemini API
  - `anthropic` - Claude API
  - `@anthropic-ai/claude-agent-sdk` - Agent SDK

---

## 📝 출력 예시

```markdown
---
title: AI 에이전트를 활용한 테스트 자동화
date: 2026-01-25 10:30:00
source: https://www.youtube.com/watch?v=VIDEO_ID
language: ko
tags: [youtube, notes]
---

# AI 에이전트를 활용한 테스트 자동화

## 개요
- 동영상의 주제와 목적 요약

## 주요 내용
- 핵심 포인트 구조화

## 핵심 요약
- 중요한 takeaway

## 추가 노트
- 특별한 인사이트
```

---

**Made with ❤️ by YouTube Summary Agent**
