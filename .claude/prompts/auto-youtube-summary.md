# YouTube URL 자동 요약

이 프로젝트에서는 YouTube URL을 감지하면 자동으로 요약을 실행합니다.

## 감지 규칙

사용자가 다음과 같은 YouTube URL을 전달하면 자동으로 요약 실행:

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://m.youtube.com/watch?v=VIDEO_ID`

## 자동 실행 프로세스

1. **URL 감지**: 사용자 메시지에서 YouTube URL 패턴 감지
2. **즉시 실행**: 확인 없이 바로 요약 스크립트 실행
3. **결과 저장**: `youtube_summarize/Youtube/날짜_주제.md` 형식으로 저장
4. **보고**: 저장된 파일 경로 및 요약 결과를 사용자에게 보고

## 실행 명령

```bash
export GOOGLE_API_KEY=$(grep GOOGLE_API_KEY .env | cut -d '=' -f2)
python3 youtube_summarize/scripts/yt_summarize.py "YOUTUBE_URL"
```

## 파일명 형식

- `YYYYMMDD_주제.md`
- 예: `20260125_AI 에이전트 활용 테스트 자동화.md`

## 주의사항

- YouTube URL이 아닌 경우 일반 대화로 처리
- URL만 있어도 자동 실행 (별도 명령 불필요)
- 여러 URL이 있으면 순차적으로 모두 처리
