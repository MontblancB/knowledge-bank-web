# YouTube Summary - Claude Code Skill 🎬

YouTube 영상을 자동으로 요약하고 Obsidian에 저장하는 Claude Agent SDK 기반 스킬입니다.

## ✨ 기능

- 🎥 **YouTube 자막 자동 추출** (한국어/영어/자동생성)
- 🤖 **Google Gemini AI 요약** (무료!)
- 📝 **구조화된 Markdown 생성**
- 📔 **Obsidian Vault 자동 연동**
- 🏷️ **메타데이터 자동 추가**

## 🚀 설치

### 1. 의존성 설치

```bash
npm install
```

### 2. 환경변수 설정

`.env` 파일을 생성하세요:

```bash
cp .env.example .env
```

다음 API 키를 설정하세요:

```env
# Google Gemini API (무료)
GOOGLE_API_KEY=your_google_api_key

# Claude API (필수)
ANTHROPIC_API_KEY=your_anthropic_api_key
```

#### API 키 발급

- **Google Gemini**: https://aistudio.google.com/app/apikey (무료)
- **Claude**: https://console.anthropic.com/

## 📖 사용법

### 기본 사용

```bash
npm start <YouTube_URL>
```

### Obsidian Vault 지정

```bash
npm start <YouTube_URL> <Obsidian_Vault경로>
```

### 예제

```bash
# 기본 사용
npm start https://www.youtube.com/watch?v=dQw4w9WgXcQ

# Obsidian vault 지정
npm start https://youtu.be/dQw4w9WgXcQ ~/Documents/Obsidian

# 짧은 URL도 지원
npm start https://youtu.be/VIDEO_ID
```

## 🎯 동작 방식

1. **자막 추출**: youtube-transcript-api로 YouTube 자막 가져오기
2. **AI 요약**: Google Gemini 2.5 Flash로 내용 정리
3. **파일 생성**: Markdown 형식으로 저장
   - 로컬: `./Youtube/YYYYMMDD_제목.md`
   - Obsidian: `[Vault]/Youtube/YYYYMMDD_제목.md`

## 📁 출력 형식

생성되는 Markdown 파일 예시:

```markdown
---
title: 영상 제목
date: 2026-01-25 12:00:00
source: https://www.youtube.com/watch?v=VIDEO_ID
tags: [youtube, notes]
---

# 영상 제목

**출처**: [YouTube 링크](https://www.youtube.com/watch?v=VIDEO_ID)
**정리 날짜**: 2026년 01월 25일

---

## 개요
- 동영상의 주제와 목적 요약

## 주요 내용
- 핵심 포인트들을 구조화하여 정리

## 핵심 요약
- 가장 중요한 takeaway

## 추가 노트
- 특별히 주목할 만한 인사이트
```

## 🛠️ 개발

### TypeScript 타입 체크

```bash
npm run typecheck
```

### 개발 모드 (watch)

```bash
npm run dev
```

### 빌드

```bash
npm run build
```

## 🔧 트러블슈팅

### "youtube-transcript-api가 설치되지 않았습니다"

에이전트가 자동으로 설치를 시도합니다. 수동으로 설치하려면:

```bash
pip3 install youtube-transcript-api google-generativeai
```

### "GOOGLE_API_KEY 환경변수가 설정되지 않았습니다"

`.env` 파일에 Google API 키를 추가하세요:

```env
GOOGLE_API_KEY=your_api_key_here
```

### "자막을 가져올 수 없습니다"

- 해당 영상에 자막이 없거나 비공개일 수 있습니다
- 자동 생성 자막도 없는 영상은 처리할 수 없습니다

## 📦 의존성

- **@anthropic-ai/claude-agent-sdk**: Claude Agent SDK
- **dotenv**: 환경변수 관리
- **tsx**: TypeScript 실행
- **typescript**: TypeScript 컴파일러

## 📄 라이선스

MIT

## 🤝 기여

이슈와 Pull Request를 환영합니다!

## 🔗 관련 링크

- [Claude Agent SDK 문서](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Google Gemini API](https://ai.google.dev/)
- [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api)
