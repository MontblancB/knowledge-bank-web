# YouTube Summary - Claude Code Skill 사용법 🎬

## ✅ 설치 완료!

YouTube Summary 스킬이 Claude Code에 등록되었습니다!

**위치**: `.claude/skills/youtube-summary.md`

---

## 🚀 사용 방법

### 기본 명령어

```
/youtube-summary <YouTube_URL>
```

### Obsidian Vault 지정

```
/youtube-summary <YouTube_URL> <Vault경로>
```

---

## 📋 예제

### 예제 1: 기본 사용
```
/youtube-summary https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### 예제 2: Obsidian과 함께
```
/youtube-summary https://youtu.be/VIDEO_ID ~/Documents/Obsidian
```

### 예제 3: 짧은 URL
```
/youtube-summary https://youtu.be/abc123
```

---

## 🎯 스킬이 하는 일

1. **Python 패키지 확인/설치**
   - `youtube-transcript-api`
   - `google-generativeai`
   - `yt-dlp`

2. **YouTube 자막 추출**
   - 한국어 → 영어 → 자동생성 순으로 시도

3. **Google Gemini AI 요약**
   - gemini-2.5-flash 모델 사용
   - 구조화된 한국어 요약 생성

4. **Markdown 파일 생성**
   - `Youtube/YYYYMMDD_제목.md` 형식
   - 메타데이터 포함 (frontmatter)

5. **Obsidian Vault 복사** (선택)
   - 경로를 제공한 경우 자동 복사

---

## 🔑 필요한 환경변수

### Google Gemini API 키 (필수)

API 키를 `.env` 파일 또는 환경변수로 설정해야 합니다:
```bash
# .env 파일에 설정
GOOGLE_API_KEY=your-api-key-here

# 또는 터미널에서 직접 설정
export GOOGLE_API_KEY='your-api-key-here'
```

확인:
```bash
echo $GOOGLE_API_KEY
```

API 키 발급: https://aistudio.google.com/app/apikey

또는 영구 설정 (`~/.zshrc`에 이미 추가됨):
```bash
source ~/.zshrc
```

---

## 💡 실제 사용 시나리오

### 시나리오 1: 강의 노트 정리

```
/youtube-summary https://www.youtube.com/watch?v=lecture_id
```

**결과:**
- `Youtube/20260125_강의제목.md` 파일 생성
- 강의 핵심 내용 구조화
- Obsidian에서 바로 확인 가능

### 시나리오 2: 연구 자료 수집

```
/youtube-summary https://youtu.be/research_video ~/Documents/Research
```

**결과:**
- 로컬 + Obsidian 두 곳에 저장
- 나중에 다른 노트와 연결 가능

### 시나리오 3: 여러 영상 일괄 처리

각 영상을 순차적으로 명령어 실행:
```
/youtube-summary https://youtu.be/VIDEO1
/youtube-summary https://youtu.be/VIDEO2
/youtube-summary https://youtu.be/VIDEO3
```

---

## 📁 출력 파일 구조

```markdown
---
title: 비디오 제목
date: 2026-01-25 14:30:00
source: https://www.youtube.com/watch?v=VIDEO_ID
tags: [youtube, notes]
---

# 비디오 제목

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

---

## 🛠️ 문제 해결

### "스킬을 찾을 수 없습니다"

**원인**: Claude Code가 `.claude/skills/` 폴더를 인식하지 못함

**해결**:
```bash
# 현재 위치 확인
pwd
# /Users/se-hyunbaek/Desktop/WorkSpace/77_KnowledgeBank

# 스킬 파일 확인
ls -la .claude/skills/
# youtube-summary.md가 있어야 함
```

### "GOOGLE_API_KEY 환경변수가 설정되지 않았습니다"

**해결**:
```bash
# 임시 설정
export GOOGLE_API_KEY='your-api-key-here'

# 또는 영구 설정 확인
source ~/.zshrc
echo $GOOGLE_API_KEY
```

API 키 발급: https://aistudio.google.com/app/apikey

### "자막을 가져올 수 없습니다"

**원인**:
- 영상에 자막이 없음
- 비공개 영상
- 자동 생성 자막도 없음

**해결**:
- 다른 영상으로 시도
- YouTube에서 자막 유무 확인

### Python 패키지 설치 실패

**해결**:
```bash
# 수동 설치
pip3 install youtube-transcript-api google-generativeai yt-dlp

# 또는 가상환경 사용
python3 -m venv venv
source venv/bin/activate
pip install youtube-transcript-api google-generativeai yt-dlp
```

---

## 🎓 TypeScript 앱 vs Claude Skill

### TypeScript 애플리케이션 (이전)

**위치**: `youtube-summary/`

**실행 방법**:
```bash
cd youtube-summary
npm start https://youtube.com/...
```

**장점**:
- 독립 실행 가능
- 다른 사람과 공유 가능
- GitHub에 배포 가능

### Claude Code Skill (현재) ⭐

**위치**: `.claude/skills/youtube-summary.md`

**실행 방법**:
```
/youtube-summary https://youtube.com/...
```

**장점**:
- 어디서든 `/` 명령어로 실행
- Claude Code와 완전 통합
- 더 간편한 사용

---

## 📊 비교표

| 항목 | TypeScript 앱 | Claude Skill |
|------|--------------|--------------|
| 실행 | `npm start URL` | `/youtube-summary URL` |
| 위치 제약 | youtube-summary 폴더 필요 | 어디서든 사용 |
| 설정 | package.json, tsconfig.json | .md 파일만 |
| 공유 | npm 패키지로 배포 | 스킬 파일 공유 |
| 통합 | 독립 앱 | Claude Code 통합 |

---

## 🎉 바로 시작하기

1. **터미널 열기**

2. **작업 디렉토리로 이동**
   ```bash
   cd /Users/se-hyunbaek/Desktop/WorkSpace/77_KnowledgeBank
   ```

3. **환경변수 확인**
   ```bash
   echo $GOOGLE_API_KEY
   # API 키가 출력되어야 함
   ```

4. **Claude Code 실행**
   ```bash
   claude
   ```

5. **스킬 사용!**
   ```
   /youtube-summary https://www.youtube.com/watch?v=dQw4w9WgXcQ
   ```

---

## 🔗 관련 링크

- **Google Gemini API**: https://aistudio.google.com/app/apikey
- **YouTube Transcript API**: https://github.com/jdepoix/youtube-transcript-api
- **Claude Code 문서**: https://code.claude.com/docs
- **Agent SDK 문서**: https://platform.claude.com/docs/en/agent-sdk/overview

---

## 💰 비용

- **Google Gemini**: 완전 무료 (일일 1,500 요청)
- **Claude API**: 스킬 실행 시 사용 (토큰 기반 과금)
  - 짧은 영상: ~$0.01-0.02
  - 긴 영상: ~$0.05-0.10

---

**축하합니다!** 🎊

Claude Code 스킬이 등록되어 `/youtube-summary` 명령어로 언제 어디서든 사용할 수 있습니다!
