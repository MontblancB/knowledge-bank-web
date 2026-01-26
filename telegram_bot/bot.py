"""
Knowledge Bank Telegram Bot
모바일에서 링크를 공유하면 자동으로 Obsidian에 저장
"""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_USERS
from handlers import process_url, detect_url_type

# 로깅 설정
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """봇 시작 명령어"""
    welcome_message = """
🤖 **Knowledge Bank Bot에 오신 것을 환영합니다!**

이 봇은 온라인에서 발견한 유용한 정보를 자동으로 저장해드립니다.

📌 **사용 방법**:
1. 저장하고 싶은 URL을 전송하세요
2. 봇이 자동으로 타입을 감지합니다
3. AI가 요약하고 Obsidian에 저장합니다

✅ **지원 콘텐츠**:
- 📹 YouTube 영상
- 📄 블로그/뉴스 기사
- 🔖 일반 웹페이지

💡 **팁**:
- 모바일에서 공유 버튼 → Telegram → 이 봇 선택
- URL만 보내면 자동 처리됩니다!

궁금한 점이 있으면 /help를 입력하세요.
"""
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """도움말"""
    help_text = """
📖 **도움말**

**명령어**:
/start - 봇 시작
/help - 도움말 보기
/stats - 저장 통계 (개발 예정)

**URL 전송**:
그냥 URL을 보내면 자동으로 처리됩니다!

예시:
```
https://www.youtube.com/watch?v=abc123
https://medium.com/@author/article
https://example.com/page
```

**처리 과정**:
1. ⏳ URL 타입 감지 중...
2. 📥 콘텐츠 다운로드 중...
3. 🤖 AI 요약 생성 중...
4. 💾 Obsidian에 저장 중...
5. ✅ 완료!

**저장 위치**:
- YouTube: Youtube/
- 기사: Articles/
- 웹페이지: WebClips/

Obsidian 앱에서 확인하세요!
"""
    await update.message.reply_text(help_text)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """메시지 처리"""
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    message_text = update.message.text

    logger.info(f"사용자 @{username} ({user_id})로부터 메시지: {message_text}")

    # 허용된 사용자 확인 (설정된 경우)
    if TELEGRAM_ALLOWED_USERS and TELEGRAM_ALLOWED_USERS[0]:
        if str(user_id) not in TELEGRAM_ALLOWED_USERS:
            await update.message.reply_text("❌ 이 봇을 사용할 권한이 없습니다.")
            return

    # URL 추출
    urls = extract_urls(message_text)

    if not urls:
        await update.message.reply_text(
            "🔗 URL을 찾을 수 없습니다.\n\n"
            "링크를 보내주세요. 예시:\n"
            "https://www.youtube.com/watch?v=abc123"
        )
        return

    # 첫 번째 URL 처리
    url = urls[0]
    url_type = detect_url_type(url)

    # 타입별 이모지
    type_emoji = {
        'youtube': '📹',
        'article': '📄',
        'webpage': '🔖'
    }
    emoji = type_emoji.get(url_type, '🔗')

    # 처리 시작 알림
    status_message = await update.message.reply_text(
        f"⏳ 처리 중입니다...\n\n"
        f"{emoji} 타입: {url_type.upper()}\n"
        f"🔗 URL: {url[:50]}..."
    )

    try:
        # URL 처리
        result = process_url(url)

        if result['success']:
            # 성공 메시지 (개선된 버전)
            tags_str = ', '.join([f'#{tag}' for tag in result.get('tags', [])[:5]])
            category = result.get('content_category', 'general').replace('_', ' ').title()

            success_text = f"""
✅ **저장 완료!**

{emoji} **타입**: {result['type'].upper()}
🏷️ **카테고리**: {category}
📁 **파일**: {result['file_path']}
{'📌 **제목**: ' + result.get('smart_title', '')[:40] if result.get('smart_title') else ''}

🏷️ **태그**: {tags_str if tags_str else '#notes'}

💡 Obsidian에서 확인하세요!
"""
            await status_message.edit_text(success_text)
            logger.info(f"✅ 성공: {result['file_path']}")

        else:
            # 실패 메시지
            error_text = f"""
❌ **처리 실패**

오류: {result.get('error', '알 수 없는 오류')}

다시 시도하거나 다른 URL을 보내주세요.
"""
            await status_message.edit_text(error_text)
            logger.error(f"❌ 실패: {result.get('error')}")

    except Exception as e:
        logger.error(f"예외 발생: {str(e)}", exc_info=True)
        await status_message.edit_text(
            f"❌ **오류 발생**\n\n{str(e)}\n\n관리자에게 문의하세요."
        )


def extract_urls(text):
    """텍스트에서 URL 추출"""
    import re
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """에러 핸들러"""
    logger.error(f"Update {update} caused error {context.error}")


def main():
    """메인 함수"""
    print("🤖 Knowledge Bank Bot 시작 중...")

    # Application 생성
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # 핸들러 등록
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # 에러 핸들러
    application.add_error_handler(error_handler)

    print("✅ 봇 준비 완료! 메시지를 기다리는 중...")
    print("📱 Telegram에서 봇에게 URL을 보내보세요!")
    print("⏹️  종료하려면 Ctrl+C를 누르세요.\n")

    # 봇 실행
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
