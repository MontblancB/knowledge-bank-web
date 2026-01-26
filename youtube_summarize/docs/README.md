# YouTube Summarizer 📹

YouTube 동영상의 자막을 추출하고 AI를 사용하여 내용을 깔끔하게 정리하는 도구입니다.

## 🌟 두 가지 버전 제공

| 버전 | AI | 비용 | 품질 | 명령어 |
|------|----|----|------|--------|
| **Gemini** ⭐ 추천 | Google Gemini 1.5 | 완전 무료 | ⭐⭐⭐⭐⭐ | `./ytg` |
| **Claude** | Anthropic Claude | 유료 | ⭐⭐⭐⭐⭐ | `./yt` |

**→ 일반 사용자는 Gemini 버전(무료) 추천!**

## 기능

- ✅ YouTube 자막 자동 추출 (한국어/영어 지원)
- ✅ AI를 사용한 지능형 내용 요약 및 정리
- ✅ Markdown 형식으로 저장
- ✅ Obsidian vault 자동 연동
- ✅ 메타데이터 포함 (날짜, 출처 링크 등)
- ✅ 무료 옵션 제공 (Google Gemini)

## 🚀 빠른 시작 (Gemini - 무료!)

1. **설치**
   ```bash
   ./setup_gemini.sh
   ```

2. **API 키 발급** (무료, 1분 소요)
   - https://aistudio.google.com/app/apikey
   - "Create API Key" 클릭

3. **API 키 설정**
   ```bash
   export GOOGLE_API_KEY='your-api-key-here'
   ```

4. **사용**
   ```bash
   ./ytg https://www.youtube.com/watch?v=VIDEO_ID
   ```

**상세 가이드**: `QUICKSTART.md` 참고

## 설치 (Claude 버전)

1. **설치 스크립트 실행**
   ```bash
   ./setup.sh
   ```

2. **API 키 설정**
   ```bash
   export ANTHROPIC_API_KEY='your-api-key-here'
   ```

## 사용법

### Gemini 버전 (무료, 추천!)
```bash
./ytg https://www.youtube.com/watch?v=VIDEO_ID
```

### Claude 버전 (유료, 고품질)
```bash
./yt https://www.youtube.com/watch?v=VIDEO_ID
```

### Obsidian vault 경로 직접 지정
```bash
./ytg https://www.youtube.com/watch?v=VIDEO_ID /path/to/obsidian/vault
```

## 출력 형식

생성되는 Markdown 파일은 다음 구조를 따릅니다:

```markdown
---
title: 비디오 제목
date: 2024-01-25 10:30:00
source: https://www.youtube.com/watch?v=VIDEO_ID
tags: [youtube, notes]
---

# 비디오 제목

## 개요
- 동영상의 주제와 목적 요약

## 주요 내용
- 핵심 포인트들을 구조화하여 정리

## 핵심 요약
- 중요한 takeaway 정리

## 추가 노트
- 특별히 주목할 만한 인사이트
```

## 파일 저장 위치

1. **로컬 Youtube 폴더**: `./Youtube/YYYYMMDD_제목.md`
2. **Obsidian vault**: `[Obsidian_Vault]/Youtube/YYYYMMDD_제목.md`

## 지원하는 YouTube URL 형식

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://www.youtube.com/v/VIDEO_ID`

## 요구사항

- Python 3.7+
- 인터넷 연결
- Anthropic API 키

## 문제 해결

### 자막을 찾을 수 없다는 오류
- 해당 동영상에 자막이 없거나 비공개 설정일 수 있습니다.
- 자동 생성 자막도 없는 동영상은 처리할 수 없습니다.

### Obsidian vault를 찾을 수 없다는 메시지
- 명령어 실행 시 vault 경로를 직접 지정해주세요.
- 또는 스크립트의 `find_obsidian_vault()` 함수에 사용자 vault 경로를 추가하세요.

### API 키 오류
- `ANTHROPIC_API_KEY` 환경변수가 올바르게 설정되었는지 확인하세요.
- `echo $ANTHROPIC_API_KEY` 명령으로 확인할 수 있습니다.

## 라이선스

MIT License
