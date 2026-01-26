# KnowledgeBank Web 🧠

Obsidian vault를 Quartz로 변환한 개인 지식 저장소 웹사이트입니다.

## 🚀 배포

이 사이트는 Vercel에 자동 배포됩니다.

- **Framework**: Quartz 4.5.2
- **Source**: Obsidian Vault

## 🔄 동기화 방법

### 자동 동기화 (추천)

```bash
./sync-vault.sh
```

이 스크립트는:
1. Obsidian vault의 변경사항을 `content/` 폴더로 복사
2. Git에 자동 커밋
3. GitHub에 푸시
4. Vercel이 자동으로 배포

## 🛠️ 로컬 개발

```bash
# 의존성 설치
npm install

# 로컬 서버 실행
npx quartz build --serve

# 브라우저에서 http://localhost:8080 접속
```

## 📁 프로젝트 구조

```
knowledge-bank-web/
├── content/          # Markdown 파일 (Obsidian vault)
│   ├── Youtube/      # YouTube 영상 요약
│   ├── Articles/     # 블로그/뉴스 기사
│   └── WebClips/     # 웹페이지 클리핑
├── quartz/           # Quartz 코어
├── quartz.config.ts  # 사이트 설정
└── sync-vault.sh     # 동기화 스크립트
```

## 📚 Built with

- [Quartz](https://github.com/jackyzha0/quartz) - Static site generator for Obsidian
