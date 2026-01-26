# 지식 저장소 (KnowledgeBank) 프로젝트 설계 문서

## 📋 프로젝트 개요

온라인에서 발견한 유용한 정보를 쉽게 저장하고, 나중에 찾아보기 쉽도록 관리하는 개인 지식 저장소 시스템

**핵심 컨셉**: 모바일에서 링크 공유 → Telegram 봇 → AI 요약 → Obsidian 저장

---

## 🎯 프로젝트 목표

- ✅ **모바일 우선**: 스마트폰에서 즉시 저장
- ✅ **자동화**: URL만 보내면 자동 처리
- ✅ **AI 요약**: 긴 콘텐츠를 핵심만 정리
- ✅ **검색 용이**: 태그, 제목, 내용으로 쉽게 찾기
- ✅ **평생 보관**: Markdown 텍스트 파일로 영구 저장
- ✅ **완전 무료**: Google Gemini + Telegram 무료 API

---

## 🏗️ 시스템 아키텍처

```
[모바일/PC] 링크 공유
    ↓
[Telegram 봇] URL 수신 & 타입 자동 감지
    ↓
┌──────────────┬───────────────┬──────────────┐
│   YouTube    │   Article     │   WebClip    │
│ 기존 스크립트 │   웹 크롤링    │   간단 저장   │
└──────────────┴───────────────┴──────────────┘
    ↓
[Google Gemini API] AI 기반 요약 및 구조화
    ↓
[Markdown 생성] YAML frontmatter + 본문
    ↓
[Obsidian Vault 저장]
~/Documents/Obsidian/KnowledgeBank/
    ├── Youtube/
    ├── Articles/
    └── WebClips/
    ↓
[Telegram 알림] "✅ 저장 완료! 📁 경로"
```

---

## 📁 프로젝트 구조

```
77_KnowledgeBank/
├── telegram_bot/              # 🆕 Telegram 봇 (새로 구현)
│   ├── bot.py                # 메인 봇 서버
│   ├── handlers.py           # URL 처리 로직
│   │   ├── handle_youtube()  # YouTube URL 처리
│   │   ├── handle_article()  # 블로그/뉴스 처리
│   │   └── handle_webpage()  # 일반 웹페이지 처리
│   ├── content_analyzer.py   # ✨ AI 기반 콘텐츠 분석 (v1.1)
│   │   ├── generate_smart_title()      # 제목 축약
│   │   ├── detect_content_structure()  # 콘텐츠 타입 감지
│   │   ├── generate_smart_tags()       # 태그 자동 생성
│   │   └── get_structure_prompt()      # 맞춤 프롬프트
│   ├── config.py             # 설정 (경로, API 키 등)
│   ├── requirements.txt      # Python 패키지
│   └── README.md            # 봇 사용 가이드
│
├── youtube_summarize/         # ✅ 기존 (재사용)
│   ├── scripts/              # Python 스크립트
│   │   └── summarize.py     # YouTube 요약 로직
│   ├── yts                   # 실행 스크립트
│   └── Youtube/              # (기존 저장 위치, 참고용)
│
├── .env                       # 환경 변수 (Git에서 제외)
│   ├── TELEGRAM_BOT_TOKEN    # Telegram 봇 토큰
│   ├── GOOGLE_API_KEY        # Google Gemini API 키
│   └── OBSIDIAN_VAULT_PATH   # Obsidian 저장 경로
│
├── .gitignore                # Git 제외 파일
├── README.md                 # 프로젝트 전체 문서
└── CLAUDE.md                 # 이 문서 (설계 및 구현 계획)

---

~/Documents/Obsidian/KnowledgeBank/  # Obsidian Vault
├── .obsidian/                # Obsidian 설정 (자동 생성)
├── Youtube/                  # YouTube 영상 요약
│   └── 20260126_AI_에이전트_활용법.md
├── Articles/                 # 블로그/뉴스 기사
│   └── 20260126_React_19_새기능.md
└── WebClips/                 # 일반 웹페이지
    └── 20260126_TypeScript_가이드.md
```

---

## 💾 데이터 저장 방식

### 저장 포맷: Markdown + YAML Frontmatter

**왜 Markdown?**
- ✅ 평생 읽을 수 있는 텍스트 포맷
- ✅ Git 버전 관리 가능
- ✅ 모든 에디터에서 열람 가능
- ✅ Obsidian, VSCode, Notion 등 호환
- ✅ 검색 엔진(grep, ripgrep) 사용 가능
- ✅ 특정 앱에 종속되지 않음

### Markdown 파일 구조 예시

#### YouTube 영상 (v1.2 Obsidian 최적화)
```markdown
---
title: "AI 에이전트 활용 테스트 자동화 완전 가이드 - 실전 예제와 함께"
short_title: "AI_에이전트_테스트_자동화"
date: 2026-01-26 14:30:00
source: https://youtube.com/watch?v=abc123
source_type: youtube
content_category: video_lecture
language: ko
tags: [ai, 테스트, 자동화, python, 실전, 튜토리얼]
status: unread
saved_via: telegram
---

# AI 에이전트 활용 테스트 자동화 완전 가이드

> [!info]+ 📹 영상 정보
> | 항목 | 내용 |
> |------|------|
> | 📂 타입 | Video Lecture |
> | 🌐 언어 | ko |
> | 📅 저장일 | 2026-01-26 |
> | 🔗 원본 | [YouTube에서 보기](https://youtube.com/watch?v=abc123) |

---

> [!abstract] TL;DR
> AI 에이전트를 활용한 테스트 자동화 구현 방법을 다루는 실전 튜토리얼입니다.

---

## 📚 강의 개요

이 강의는 AI 에이전트를 활용해서 테스트 자동화를 구현하는 방법을 다룹니다.

## 🎯 학습 목표

- AI 에이전트의 기본 개념 이해
- 테스트 자동화 시스템 구축
- 실전 프로젝트 적용 방법

## 📝 주요 내용

### 파트 1: AI 에이전트 소개 (0:00-5:00)
- AI 에이전트란?
- 테스트 자동화에 적합한 이유

### 파트 2: 환경 설정 (5:00-10:00)
- 필요한 도구 설치
- 프로젝트 구조

### 파트 3: 실전 예제 (10:00-15:00)
- 로그인 테스트 자동화
- API 테스트 자동화

> [!tip] 핵심 포인트
> - AI 에이전트는 자연어로 테스트 시나리오 작성 가능
> - 유지보수가 쉬운 테스트 코드 생성

## ✅ 액션 아이템

- [ ] 예제 프로젝트 다운로드
- [ ] 나만의 테스트 케이스 작성해보기

---

> [!quote] AI 분석
> 이 강의는 AI 에이전트를 활용한 테스트 자동화 분야에서 실무적 접근을 잘 제시합니다. 특히 자연어 기반 테스트 시나리오 작성은 비개발자도 테스트 케이스 작성에 참여할 수 있게 해 협업 효율을 높입니다. 다만, 대규모 테스트 스위트에서의 성능과 AI 모델의 일관성 문제는 추가 검토가 필요합니다.

---

## 🔗 관련 정보

> [!note]+ 태그 및 연결
> **태그**: #ai #테스트 #자동화 #python #실전 #튜토리얼
>
> **관련 노트**: (Obsidian에서 연결할 노트를 추가하세요)
> -
```

#### 블로그/뉴스 기사 (v1.2 Obsidian 최적화)
```markdown
---
title: "React 19의 새로운 기능들: Server Components와 Actions 완벽 가이드"
short_title: "React_19_새기능_가이드"
date: 2026-01-26 15:00:00
source: https://react.dev/blog/react-19
source_type: article
content_category: technical_article
tags: [react, frontend, javascript, server_components, actions, web개발]
status: unread
saved_via: telegram
---

# React 19의 새로운 기능들

> [!info]+ 📄 문서 정보
> | 항목 | 내용 |
> |------|------|
> | 📂 타입 | Technical Article |
> | 📅 저장일 | 2026-01-26 |
> | 🔗 원본 | [원문 보기](https://react.dev/blog/react-19) |

---

> [!abstract] TL;DR
> React 19는 Server Components와 Actions를 도입하여 개발자 경험을 혁신적으로 개선합니다.

---

## 🔍 문제 정의

기존 React의 클라이언트 중심 렌더링은 초기 로딩 속도와 SEO에 한계가 있었습니다.

## 💡 해결 방법

### Server Components
서버에서 렌더링되어 번들 크기를 줄이고 초기 로딩 속도를 개선합니다.

### Actions
비동기 작업을 선언적으로 처리하는 새로운 패턴을 제공합니다.

## ⚙️ 기술적 세부사항

- 서버 컴포넌트는 'use server' 지시어 사용
- Actions는 useTransition과 통합
- 자동 에러 처리 및 로딩 상태 관리

> [!success] 장점
> - 번들 크기 감소
> - 초기 로딩 속도 향상
> - 개발자 경험 개선

> [!warning] 한계
> - 러닝 커브
> - 기존 코드 마이그레이션 필요

## 🚀 실무 적용

- 신규 프로젝트에 우선 적용
- 점진적으로 기존 프로젝트 마이그레이션

> [!tip] 핵심 Takeaway
> - React 19는 프론트엔드 개발의 패러다임 전환
> - 서버/클라이언트 컴포넌트 혼용이 핵심
> - 성능과 개발 경험 모두 개선

---

> [!quote] AI 분석
> React 19의 Server Components는 Next.js의 성공적인 실험을 프레임워크 레벨로 끌어올린 중요한 발전입니다. 특히 초기 로딩 성능 개선과 번들 크기 감소는 실측 데이터로도 입증되었습니다. 다만, 기존 React 개발자들이 새로운 멘탈 모델에 적응하는 데 시간이 필요하며, 서버/클라이언트 경계를 잘못 설정하면 오히려 복잡도가 증가할 수 있습니다.

---

## 🔗 관련 정보

> [!note]+ 태그 및 연결
> **태그**: #react #frontend #javascript #server_components #actions #web개발
>
> **관련 노트**: (Obsidian에서 연결할 노트를 추가하세요)
> -
```

### 파일명 규칙

```
제목_날짜.md
```

**예시**:
- `AI_에이전트_활용법_20260126.md`
- `React_19_새기능_20260126.md`
- `TypeScript_고급_패턴_20260126.md`

**파일명 생성 로직 (v1.2 개선)**:
```python
# 1. 날짜: YYYYMMDD
date_str = datetime.now().strftime("%Y%m%d")

# 2. AI로 제목 축약 (40자 이내)
smart_title = generate_smart_title(
    original_title=title,
    content_preview=content[:500],
    content_type='youtube'
)
# 예: "ChatGPT 활용법: 개발자를 위한 10가지 팁"
#  → "ChatGPT_개발자_활용_10가지_팁"

# 3. 안전한 파일명으로 변환
safe_title = re.sub(r'[^\w가-힣_-]', '', smart_title)
safe_title = safe_title[:40]  # 최대 40자

# 4. 조합 (제목_날짜 형식)
filename = f"{safe_title}_{date_str}.md"
# 결과: ChatGPT_개발자_활용_10가지_팁_20260126.md
```

---

## 🤖 Telegram 봇 구현

### Telegram 봇 선택 이유

**장점**:
- ✅ iOS/Android 둘 다 지원
- ✅ 구현이 매우 간단
- ✅ 공유하기 메뉴에 자동 등록
- ✅ 푸시 알림으로 결과 확인
- ✅ 추가 앱 설치 불필요
- ✅ 완전 무료 (API 제한 없음)

**비교한 다른 방법들**:
- iOS Shortcuts: iOS만 가능
- 이메일: 느림
- PWA: 개발 복잡

### 봇 생성 방법

1. Telegram에서 **@BotFather** 검색
2. `/newbot` 명령어 입력
3. 봇 이름: `My Knowledge Bank`
4. 봇 사용자명: `my_knowledge_bot` (고유해야 함)
5. **토큰 저장**: `.env` 파일에 추가

### 핵심 기능

#### 1. URL 타입 자동 감지
```python
def detect_url_type(url):
    if 'youtube.com' in url or 'youtu.be' in url:
        return 'youtube'
    elif is_article(url):  # 뉴스/블로그 감지
        return 'article'
    else:
        return 'webpage'
```

#### 2. YouTube 처리 (기존 스크립트 재사용)
```python
def handle_youtube(url):
    # 기존 youtube_summarize/yts 스크립트 호출
    subprocess.run(['./youtube_summarize/yts', url])
    # Obsidian 폴더로 파일 이동
```

#### 3. 일반 웹페이지 처리
```python
def handle_webpage(url):
    # 1. requests로 HTML 가져오기
    html = requests.get(url).text

    # 2. BeautifulSoup으로 본문 추출
    soup = BeautifulSoup(html, 'html.parser')
    content = extract_main_content(soup)

    # 3. Gemini로 요약
    summary = gemini.summarize(content)

    # 4. Markdown 생성
    markdown = create_markdown(title, summary, url)

    # 5. Obsidian 폴더에 저장
    save_to_obsidian(markdown, 'WebClips')
```

#### 4. 처리 상태 알림
```python
# 처리 시작
await bot.send_message("⏳ 처리 중입니다...")

# URL 타입 감지
await bot.send_message("📹 YouTube 영상 감지")

# 완료
await bot.send_message(
    "✅ 저장 완료!\n"
    f"📁 Youtube/20260126_AI_에이전트.md\n"
    f"🏷️ #AI #개발 #자동화"
)
```

---

## 📱 사용 방법

### 모바일에서 링크 저장

#### 방법 1: 직접 전송
```
1. Telegram 앱 열기
2. @my_knowledge_bot 검색
3. URL 붙여넣기 & 전송
```

#### 방법 2: 공유하기 (더 편함!)
```
1. Safari/Chrome/앱에서 공유 버튼 클릭
2. Telegram 선택
3. 봇 선택
4. 전송
```

### 봇 응답 예시

```
📱 당신: https://www.youtube.com/watch?v=abc123

🤖 봇:
⏳ YouTube 영상 처리 중...
📹 제목: AI 에이전트 활용법
⏱️ 길이: 15분

🤖 봇: (30초 후)
✅ 저장 완료!
📁 파일: Youtube/20260126_AI_에이전트_활용법.md
🏷️ 태그: #AI #개발
📊 요약: 5개 섹션으로 정리됨

💡 Obsidian에서 확인하세요!
```

---

## 🗂️ Obsidian 연동

### Obsidian 선택 이유

**Obsidian vs Notion 비교 결과**:

| 항목 | Obsidian (선택!) | Notion |
|------|------------------|--------|
| 저장 방식 | 로컬 파일 | 클라우드 |
| 비용 | 완전 무료 | 무료 제한 있음 |
| 속도 | 매우 빠름 | 느림 (네트워크) |
| 오프라인 | 가능 | 불가능 |
| 데이터 소유 | 완전 소유 | 서비스 종속 |
| 구현 난이도 | 쉬움 (파일 저장) | 복잡 (API) |
| 검색 | 강력 | 강력 |
| 백링크 | 강력 | 약함 |
| 협업 | 약함 | 강력 |

**결론**: Obsidian이 개인 지식 저장소에 최적

### Obsidian 기능 활용

#### 1. 태그 시스템
```markdown
tags: [AI, 개발, 자동화]
```
- Obsidian에서 `#AI` 태그 클릭 → 관련 노트 모두 표시

#### 2. 백링크
```markdown
[[20260125_Claude_Code_소개]]와 연관된 내용
```
- 자동으로 연결된 노트 추적

#### 3. 검색
- `Cmd/Ctrl + O`: 빠른 파일 검색
- `Cmd/Ctrl + Shift + F`: 전체 내용 검색
- 정규식 지원

#### 4. 그래프 뷰
- 노트 간의 연결 시각화
- 지식의 연결 관계 파악

#### 5. Callout 블록 (v1.2 적용)

본 프로젝트에서 생성하는 마크다운 파일은 Obsidian Callout 문법을 사용하여 가독성을 높입니다.

**사용되는 Callout 유형**:

| Callout | 용도 | 예시 |
|---------|------|------|
| `> [!info]+` | 메타정보 테이블 (접이식) | 영상/문서 정보 |
| `> [!abstract]` | TL;DR 핵심 요약 | 1-2문장 요약 |
| `> [!tip]` | 핵심 포인트, 팁 | 꼭 기억할 것 |
| `> [!success]` | 장점 | 이 방법의 장점 |
| `> [!warning]` | 한계, 주의사항 | 제한점 |
| `> [!quote]` | AI 분석, 인용 | 전문가 의견 |
| `> [!note]+` | 태그 및 관련 노트 (접이식) | 연결 정보 |

**Callout 문법**:
```markdown
> [!tip] 제목
> 내용을 여기에 작성합니다.
> 여러 줄도 가능합니다.

> [!warning]+ 접이식 제목
> + 기호를 붙이면 접이식(collapsible)이 됩니다.
> 기본적으로 펼쳐진 상태입니다.

> [!info]- 접힌 상태
> - 기호를 붙이면 기본적으로 접힌 상태입니다.
```

### 모바일 동기화 방법

#### 방법 1: iCloud Drive (무료, iOS)
```
1. Obsidian Vault를 iCloud Drive에 위치
2. iPhone/iPad에서 Obsidian 앱 설치
3. 자동 동기화
```

#### 방법 2: Obsidian Sync (유료, $10/월)
```
- 공식 동기화 서비스
- 모든 기기 동기화
- 버전 히스토리
```

#### 방법 3: Git + Working Copy (무료, iOS)
```
- Git으로 저장소 관리
- Working Copy 앱으로 모바일 접근
- 개발자에게 추천
```

---

## 🔧 구현 단계

### Phase 1: 기본 기능 (필수)

**소요 시간**: ~1시간

1. ✅ **환경 설정** (5분)
   - Obsidian Vault 생성
   - `.env` 파일 설정
   - Telegram Bot Token 발급

2. ✅ **Telegram 봇 기본 구조** (15분)
   - `bot.py`: 메시지 수신
   - `config.py`: 설정 관리
   - `requirements.txt`: 패키지 목록

3. ✅ **YouTube 처리 연동** (10분)
   - 기존 `yts` 스크립트 호출
   - Obsidian 폴더로 파일 이동
   - 완료 알림

4. ✅ **테스트 & 실행** (10분)
   - 봇 실행
   - 모바일에서 테스트
   - 디버깅

### Phase 2: 웹페이지 크롤링 (확장)

**소요 시간**: ~1-2시간

5. ⚪ **일반 URL 크롤링**
   - requests + BeautifulSoup
   - 본문 추출 로직
   - 메타데이터 파싱

6. ⚪ **AI 요약 추가**
   - Gemini API 연동
   - 구조화된 요약
   - 태그 자동 생성

7. ⚪ **타입별 분류**
   - Articles: 블로그/뉴스
   - WebClips: 일반 페이지
   - 자동 감지 로직

### Phase 3: 고급 기능 (선택)

**소요 시간**: ~2-3시간

8. ⚪ **태그 자동 추천**
   - AI 기반 태그 생성
   - 기존 태그와 통합

9. ⚪ **중복 방지**
   - URL 해시 저장
   - 이미 저장된 URL 감지

10. ⚪ **검색 명령어**
    - `/search AI` → 관련 노트 검색
    - Telegram에서 바로 검색

11. ⚪ **통계 대시보드**
    - 저장 개수, 태그 분포
    - 주간/월간 리포트

---

## 📦 기술 스택

### 백엔드 (Python)
```
python-telegram-bot==20.7   # Telegram 봇
python-dotenv==1.0.0        # 환경 변수
requests==2.31.0            # HTTP 요청
beautifulsoup4==4.12.0      # HTML 파싱
google-generativeai==0.3.2  # Gemini AI
youtube-transcript-api==0.6.1  # YouTube 자막
```

### AI/ML
- **Google Gemini 2.0 Flash**: 무료 AI 요약
- **youtube-transcript-api**: 자막 추출

### 저장소
- **Obsidian**: 로컬 Markdown 뷰어
- **Git** (선택): 버전 관리 & 백업

---

## 🔐 환경 변수 (.env)

```bash
# Telegram Bot Token (필수)
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Google Gemini API Key (필수)
GOOGLE_API_KEY=your-gemini-api-key-here

# Obsidian Vault 경로 (필수)
OBSIDIAN_VAULT_PATH=~/Documents/Obsidian/KnowledgeBank

# Telegram Chat ID (선택, 특정 사용자만 허용)
TELEGRAM_ALLOWED_USERS=123456789,987654321
```

**API 키 발급**:
- Telegram Bot: https://t.me/BotFather
- Google Gemini: https://aistudio.google.com/app/apikey (무료)

---

## 🚀 실행 방법

### 1. 패키지 설치
```bash
cd telegram_bot
pip install -r requirements.txt
```

### 2. 봇 실행
```bash
python bot.py
```

출력:
```
🤖 Knowledge Bank Bot 시작됨!
📁 Obsidian Vault: ~/Documents/Obsidian/KnowledgeBank
✅ 준비 완료! 메시지를 기다리는 중...
```

### 3. 24시간 운영 (선택)

#### 옵션 A: 로컬 PC (nohup)
```bash
nohup python telegram_bot/bot.py > bot.log 2>&1 &
```

#### 옵션 B: 무료 클라우드
- **Railway.app** (무료 플랜)
- **Fly.io** (무료 플랜)
- **PythonAnywhere** (무료 플랜)

#### 옵션 C: 라즈베리 파이
- 저전력 24시간 서버
- 집에서 개인 서버 운영

---

## 🔍 검색 방법

### Obsidian 내에서

1. **파일명 검색**: `Cmd/Ctrl + O`
2. **전체 검색**: `Cmd/Ctrl + Shift + F`
3. **태그 검색**: `#AI` 클릭
4. **백링크**: 우측 패널

### 터미널에서

```bash
# 제목으로 검색
ls ~/Documents/Obsidian/KnowledgeBank/**/*AI*.md

# 내용으로 검색 (grep)
grep -r "AI 에이전트" ~/Documents/Obsidian/KnowledgeBank/

# 내용으로 검색 (ripgrep, 더 빠름)
rg "AI 에이전트" ~/Documents/Obsidian/KnowledgeBank/

# 태그로 검색
grep -r "tags:.*AI" ~/Documents/Obsidian/KnowledgeBank/
```

### 통합 검색 스크립트 (나중에 구현)

```bash
# 간단한 검색
python search.py "AI 에이전트"

# 고급 검색
python search.py --tag "AI" --date "2026-01" --type "youtube"

# 결과:
# 📹 Youtube/20260126_AI_에이전트_활용법.md
# 📄 Articles/20260125_AI_에이전트_트렌드.md
```

---

## 🎯 사용 시나리오

### 시나리오 1: YouTube 영상 저장

```
1. 모바일에서 YouTube 앱으로 영상 시청
2. 공유 버튼 → Telegram → 봇 선택
3. [봇] "⏳ 처리 중..."
4. [봇] "✅ 저장 완료! Youtube/20260126_제목.md"
5. Obsidian 앱에서 요약 확인
```

### 시나리오 2: 블로그 글 저장

```
1. Safari에서 React 블로그 읽는 중
2. 저장하고 싶은 글 발견
3. 공유 → Telegram → 봇
4. [봇] "⏳ 기사 분석 중..."
5. [봇] "✅ Articles/20260126_React_19.md"
6. 나중에 검색으로 찾기
```

### 시나리오 3: 지식 연결

```
1. Obsidian에서 "AI 에이전트" 관련 노트 읽기
2. [[다른_노트]] 형식으로 연결
3. 그래프 뷰에서 지식 맵 시각화
4. 새로운 인사이트 발견
```

---

## 📊 예상 효과

### 정량적 효과
- ⏱️ 정보 저장 시간: **3분 → 10초** (95% 단축)
- 📱 모바일 접근성: **PC 필수 → 스마트폰만으로 가능**
- 💰 비용: **완전 무료** (Gemini API 무료 티어)
- 📚 저장 용량: **무제한** (로컬 저장)

### 정성적 효과
- 🧠 **지식 축적**: 흩어진 정보를 체계적으로 관리
- 🔍 **검색 용이**: 태그, 제목, 내용으로 즉시 검색
- 🔗 **지식 연결**: 백링크로 관련 정보 연결
- 📱 **즉시 저장**: 생각날 때 바로 저장
- ♾️ **영구 보존**: Markdown 텍스트로 평생 보관

---

## 🔄 향후 확장 계획

### 단기 (1-2개월)
- [ ] PDF 문서 처리
- [ ] ~~트위터 스레드 저장~~ (현재 기술적 제한)
- [ ] 이미지/스크린샷 OCR
- [ ] 검색 명령어 추가
- [ ] YouTube 처리 속도 개선

### 중기 (3-6개월)
- [ ] 의미 기반 검색 (Vector DB)
- [ ] 자동 태그 추천
- [ ] 월간 리포트 생성

### 장기 (6개월+)
- [ ] 브라우저 확장 프로그램
- [ ] 모바일 앱 (React Native)
- [ ] 다중 사용자 지원
- [ ] AI 챗봇 (저장된 지식 기반 Q&A)

---

## 🐛 트러블슈팅

### 문제 1: Telegram 봇이 응답하지 않음

**원인**: 토큰 오류 또는 네트워크 문제

**해결**:
```bash
# 1. 토큰 확인
echo $TELEGRAM_BOT_TOKEN

# 2. 봇 상태 확인
curl https://api.telegram.org/bot<TOKEN>/getMe

# 3. 봇 재시작
pkill -f bot.py
python bot.py
```

### 문제 2: YouTube 요약 실패

**원인**: 자막이 없거나 API 키 오류

**해결**:
```bash
# 1. 수동으로 테스트
cd youtube_summarize
./yts "https://youtube.com/watch?v=..."

# 2. Gemini API 키 확인
echo $GOOGLE_API_KEY

# 3. 로그 확인
tail -f bot.log
```

### 문제 3: Obsidian에 파일이 안 보임

**원인**: 경로 오류 또는 권한 문제

**해결**:
```bash
# 1. 경로 확인
ls -la ~/Documents/Obsidian/KnowledgeBank/

# 2. 권한 확인
chmod -R 755 ~/Documents/Obsidian/KnowledgeBank/

# 3. Obsidian에서 Vault 다시 열기
```

---

## 📚 참고 자료

### 공식 문서
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Google Gemini API](https://ai.google.dev/docs)
- [Obsidian Documentation](https://help.obsidian.md/)
- [python-telegram-bot](https://python-telegram-bot.readthedocs.io/)

### 튜토리얼
- [Telegram Bot 만들기](https://core.telegram.org/bots/tutorial)
- [Obsidian 시작하기](https://help.obsidian.md/Getting+started)
- [Markdown 가이드](https://www.markdownguide.org/)

---

## 🤝 기여 및 피드백

이 프로젝트는 개인 지식 관리 시스템입니다.

**개선 아이디어**:
- 새로운 콘텐츠 소스 추가 (Reddit, HackerNews 등)
- AI 모델 개선 (더 나은 요약)

---

## 📝 버전 히스토리

### v0.1 (계획) - 2026-01-26
- ✅ 프로젝트 설계 완료
- ✅ 아키텍처 설계
- ✅ Obsidian 저장 방식 결정
- ⚪ Telegram 봇 구현 예정

### v1.0 (구현 완료) - 2026-01-26
- ✅ **Telegram 봇 기본 기능** - 완벽 작동
- ✅ **YouTube 요약 연동** - youtube-transcript-api 1.2.3 사용
- ✅ **Obsidian 저장** - Youtube/, Articles/, WebClips/ 폴더 자동 분류
- ✅ **블로그/뉴스 처리** - 웹 크롤링 + Gemini AI 요약
- ✅ **일반 웹페이지 처리** - BeautifulSoup + Gemini
- ❌ **트위터/X** - 현재 기술적 제한으로 지원 불가
  - 이유: 로그인 필수, API 유료화, 크롤링 차단
  - 대안: 스크린샷, Thread Reader, 수동 복사

### v1.1 (구현 완료) - 2026-01-26
- ✅ **AI 기반 제목 축약** - Gemini가 긴 제목을 40자 이내로 핵심만 추출
- ✅ **콘텐츠 성향별 구조화** - 튜토리얼/기술블로그/뉴스/의견/강의/레퍼런스 등 자동 감지
- ✅ **맞춤 요약 구조** - 각 콘텐츠 타입에 최적화된 요약 형식 적용
- ✅ **자동 태그 생성** - AI가 내용을 분석해서 5-8개 태그 자동 생성
- ✅ **강화된 메타데이터** - content_category, smart_title, tags 추가
- ✅ **개선된 파일 구조** - 이모지, 섹션 구분, 나의 메모 공간 추가

### v1.2 (구현 완료) - 2026-01-26
- ✅ **Obsidian Callout 지원** - `> [!tip]`, `> [!warning]`, `> [!abstract]` 등 Callout 블록 적용
- ✅ **TL;DR 섹션** - 모든 문서 상단에 핵심 요약 추가
- ✅ **정보 테이블** - 접이식 메타정보 테이블 (`> [!info]+`)
- ✅ **장단점 구분** - `> [!success]`, `> [!warning]` Callout으로 시각적 구분
- ✅ **AI 분석 섹션** - `> [!quote]` Callout으로 전문가 의견 표시
- ✅ **관련 노트 섹션** - 태그 및 연결할 노트 공간 추가
- ✅ **status 메타데이터** - `status: unread` frontmatter 추가
- ✅ **파일명 형식 통일** - `제목_날짜.md` 형식으로 통일

### v1.3 (계획)
- [ ] PDF 문서 처리
- [ ] 검색 명령어 (/search)
- [ ] 통계 대시보드
- [ ] 중복 URL 감지

---

## 💡 핵심 철학

> "정보는 저장하는 것이 아니라, 찾을 수 있어야 의미가 있다."

> "평생 읽을 수 있는 포맷으로 저장하자." (Markdown)

> "복잡한 것보다 간단하고 실용적인 것이 낫다." (Obsidian > Notion)

---

**문서 작성일**: 2026-01-26
**최종 수정일**: 2026-01-26
**작성자**: Claude & User
**문서 버전**: 1.2
