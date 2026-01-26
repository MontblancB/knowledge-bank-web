# 🚀 빠른 시작 가이드

YouTube 영상을 3분 안에 요약하고 Obsidian에 저장하세요!

## 1단계: 설치 (1분)

```bash
cd /Users/se-hyunbaek/Desktop/WorkSpace/77_KnowledgeBank
./setup_gemini.sh
```

## 2단계: API 키 발급 (1분)

1. https://aistudio.google.com/app/apikey 접속
2. Google 계정 로그인
3. **"Create API Key"** 클릭
4. API 키 복사

## 3단계: 환경변수 설정 (30초)

```bash
export GOOGLE_API_KEY='여기에_복사한_API_키_붙여넣기'
```

**영구 설정** (선택사항):
```bash
echo 'export GOOGLE_API_KEY="여기에_API_키"' >> ~/.zshrc
source ~/.zshrc
```

## 4단계: 사용! (30초)

```bash
./ytg https://www.youtube.com/watch?v=VIDEO_ID
```

## 완료! 🎉

파일이 저장된 위치:
- 📁 **로컬**: `./Youtube/20260125_제목.md`
- 📔 **Obsidian**: `[Your_Vault]/Youtube/20260125_제목.md`

---

## Obsidian Vault 경로 찾기

Obsidian을 사용 중이라면:

1. Obsidian 열기
2. 설정 (⚙️) → **About**
3. 맨 아래 **"Vault path"** 확인
4. 경로를 명령어에 추가:

```bash
./ytg https://youtube.com/... ~/Documents/ObsidianVault
```

---

## 명령어 요약

| 명령어 | 설명 | AI |
|--------|------|-----|
| `./ytg URL` | Gemini 사용 (무료!) | Google Gemini |
| `./yt URL` | Claude 사용 (유료) | Anthropic Claude |
| `./ytg URL 경로` | Vault 경로 지정 | Google Gemini |

---

## 문제 해결

### 오류: "youtube-transcript-api가 설치되지 않았습니다"
```bash
pip3 install youtube-transcript-api google-generativeai yt-dlp
```

### 오류: "GOOGLE_API_KEY 환경변수가 설정되지 않았습니다"
```bash
export GOOGLE_API_KEY='your-api-key'
```

### 오류: "자막을 가져올 수 없습니다"
- 해당 영상에 자막이 없거나 비공개입니다
- 다른 영상으로 시도해보세요

### Obsidian vault를 찾을 수 없다는 메시지
```bash
# 방법 1: 경로 직접 지정
./ytg URL ~/Documents/ObsidianVault

# 방법 2: OBSIDIAN_SETUP.md 참고
cat OBSIDIAN_SETUP.md
```

---

## 더 알아보기

- 📖 **전체 문서**: `README.md`
- 📔 **Obsidian 연동**: `OBSIDIAN_SETUP.md`
- 🤖 **AI 옵션 비교**: `AI_OPTIONS.md`
- 💡 **예제**: `example_usage.sh`

---

## 사용 예제

### 기본 사용
```bash
./ytg https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### 짧은 URL
```bash
./ytg https://youtu.be/dQw4w9WgXcQ
```

### Vault 경로 지정
```bash
./ytg https://youtu.be/dQw4w9WgXcQ ~/Documents/Obsidian
```

### 여러 영상 한번에
```bash
./ytg https://youtu.be/VIDEO1
./ytg https://youtu.be/VIDEO2
./ytg https://youtu.be/VIDEO3
```

---

## 💡 팁

### 1. 별칭(alias) 만들기
```bash
echo 'alias yts="~/Desktop/WorkSpace/77_KnowledgeBank/ytg"' >> ~/.zshrc
source ~/.zshrc

# 이제 어디서든:
yts https://youtube.com/...
```

### 2. Obsidian 경로 고정
```bash
echo 'export OBSIDIAN_VAULT="$HOME/Documents/Obsidian"' >> ~/.zshrc
```

### 3. 클립보드에서 URL 가져오기
```bash
./ytg "$(pbpaste)"
```

---

## 바로 시작하기

```bash
# 전체 과정을 한번에:
cd /Users/se-hyunbaek/Desktop/WorkSpace/77_KnowledgeBank && \
./setup_gemini.sh && \
echo "이제 API 키를 설정하세요: export GOOGLE_API_KEY='your-key'" && \
echo "그리고 실행하세요: ./ytg https://youtube.com/..."
```

즐거운 학습 되세요! 📚✨
