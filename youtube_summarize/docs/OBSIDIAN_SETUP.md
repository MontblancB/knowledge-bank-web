# Obsidian 연동 가이드 📔

YouTube Summarizer를 Obsidian과 연동하는 방법을 안내합니다.

## Obsidian Vault 설정

### 1. Obsidian이 설치되지 않은 경우

1. **Obsidian 다운로드**
   - https://obsidian.md/ 에서 다운로드
   - macOS, Windows, Linux 모두 지원

2. **새 Vault 생성**
   - Obsidian 실행
   - "Create new vault" 선택
   - Vault 이름 입력 (예: "KnowledgeBank")
   - 저장 위치 선택 (예: `~/Documents/Obsidian`)

### 2. Obsidian이 이미 설치된 경우

#### A. 자동으로 Vault 찾기

스크립트가 자동으로 다음 경로에서 Vault를 찾습니다:
- `~/Documents/Obsidian`
- `~/Obsidian`
- `~/Documents/Notes`
- `~/Desktop/Obsidian`
- `~/Library/Mobile Documents/iCloud~md~obsidian/Documents` (iCloud)

#### B. Vault 경로 직접 지정

현재 사용 중인 Vault 경로를 명령어에 직접 지정:

```bash
./ytg https://www.youtube.com/watch?v=VIDEO_ID ~/Documents/MyVault
```

#### C. Vault 경로 찾는 방법

Obsidian에서 현재 Vault 경로 확인:
1. Obsidian 열기
2. 설정 (⚙️) → About → 아래쪽 "Vault path" 확인
3. 또는 Finder에서 Vault 폴더 우클릭 → "Get Info" → 경로 복사

### 3. Youtube 폴더가 자동으로 생성됩니다

스크립트 실행 시:
- 로컬: `./Youtube/` 폴더에 저장
- Obsidian: `[Your_Vault]/Youtube/` 폴더에 복사

## 추천 Obsidian 플러그인

YouTube 정리 노트를 더 잘 활용하기 위한 플러그인:

### 1. **Dataview** (추천!)
```dataview
TABLE date, source
FROM "Youtube"
WHERE contains(tags, "youtube")
SORT date DESC
```

### 2. **Tag Wrangler**
- 태그 관리 및 일괄 수정

### 3. **Calendar**
- 날짜별로 정리된 노트 보기

### 4. **Templater**
- 커스텀 템플릿 사용

## Obsidian 템플릿 설정 (선택사항)

YouTube 노트에 일관된 형식을 적용하려면:

1. **Templates 폴더 생성**
   - Vault에 `Templates` 폴더 생성

2. **YouTube 템플릿 생성**

   `Templates/YouTube.md` 파일 생성:
   ```markdown
   ---
   title: {{title}}
   date: {{date}}
   source: {{source}}
   tags: [youtube, {{tags}}]
   ---

   # {{title}}

   ## 메모
   -

   ## 질문
   -

   ## 액션 아이템
   - [ ]
   ```

3. **Core Plugins에서 Templates 활성화**
   - Settings → Core plugins → Templates 켜기
   - Template folder location: `Templates`

## 환경변수 영구 설정

API 키를 매번 입력하지 않으려면:

### macOS/Linux (zsh)
```bash
echo 'export GOOGLE_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### macOS/Linux (bash)
```bash
echo 'export GOOGLE_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

### Vault 경로도 고정하려면
```bash
echo 'export OBSIDIAN_VAULT="$HOME/Documents/Obsidian"' >> ~/.zshrc
```

그리고 스크립트 수정:
```bash
./ytg https://youtube.com/... $OBSIDIAN_VAULT
```

## 문제 해결

### Q: Obsidian vault를 찾을 수 없다는 메시지가 나옵니다
**A**: 다음 방법을 시도하세요:
1. Vault 경로를 직접 지정: `./ytg URL /path/to/vault`
2. 스크립트의 `find_obsidian_vault()` 함수에 경로 추가
3. `OBSIDIAN_VAULT` 환경변수 설정

### Q: 파일이 Youtube 폴더에만 저장됩니다
**A**: Obsidian vault를 찾지 못한 것입니다. 위의 방법으로 경로를 지정하세요.

### Q: Obsidian에서 파일이 보이지 않습니다
**A**:
1. Obsidian에서 Vault 새로고침 (Cmd/Ctrl + R)
2. Settings → Files & Links → "Detect all file extensions" 확인
3. 파일이 실제로 복사되었는지 Finder에서 확인

## 사용 예시

### 기본 사용
```bash
# Gemini 버전 (무료, 추천!)
./ytg https://www.youtube.com/watch?v=dQw4w9WgXcQ

# Claude 버전
./yt https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### Vault 경로 지정
```bash
./ytg https://youtu.be/VIDEO_ID ~/Documents/MyObsidianVault
```

### 여러 영상 처리
```bash
for url in $(cat youtube_urls.txt); do
    ./ytg "$url"
    sleep 2  # API 요청 제한을 위해 대기
done
```

## Obsidian에서 활용하기

### 1. 링크 연결
노트 간 연결로 지식 그래프 만들기:
```markdown
관련 노트: [[다른_YouTube_노트]]
```

### 2. 태그 활용
```markdown
tags: [youtube, python, ai, tutorial]
```

### 3. 검색
- `tag:#youtube` - 모든 YouTube 노트 검색
- `path:Youtube/` - Youtube 폴더의 모든 파일

### 4. Graph View
- Settings → Core plugins → Graph view 활성화
- 노트 간 연결 시각화

## 추가 자동화 (고급)

### Hazel/Automator로 자동 정리
- 특정 키워드가 있는 노트 자동 분류
- 오래된 노트 자동 아카이브
- 태그 기반 폴더 정리

### Alfred Workflow
YouTube URL을 클립보드에 복사한 상태로:
```bash
yt {clipboard}
```

## 도움말

더 많은 정보:
- Obsidian Forum: https://forum.obsidian.md/
- Obsidian Discord: https://discord.gg/obsidianmd
- YouTube Summarizer 이슈: 이 프로젝트의 README.md 참고
