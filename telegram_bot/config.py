"""
Telegram Bot 설정 파일
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# .env 파일 로드
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# 필수 환경 변수
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
OBSIDIAN_VAULT_PATH = os.getenv('OBSIDIAN_VAULT_PATH')

# 선택적 환경 변수
TELEGRAM_ALLOWED_USERS = os.getenv('TELEGRAM_ALLOWED_USERS', '').split(',')

# 검증
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN이 .env 파일에 설정되지 않았습니다.")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY가 .env 파일에 설정되지 않았습니다.")

if not OBSIDIAN_VAULT_PATH:
    raise ValueError("OBSIDIAN_VAULT_PATH가 .env 파일에 설정되지 않았습니다.")

# Obsidian vault 경로 설정
VAULT_PATH = Path(OBSIDIAN_VAULT_PATH).expanduser()
YOUTUBE_PATH = VAULT_PATH / 'Youtube'
ARTICLES_PATH = VAULT_PATH / 'Articles'
WEBCLIPS_PATH = VAULT_PATH / 'WebClips'
X_PATH = VAULT_PATH / 'X'

# 폴더 생성 (부모 디렉토리 포함)
YOUTUBE_PATH.mkdir(parents=True, exist_ok=True)
ARTICLES_PATH.mkdir(parents=True, exist_ok=True)
WEBCLIPS_PATH.mkdir(parents=True, exist_ok=True)
X_PATH.mkdir(parents=True, exist_ok=True)

# Gemini AI 모델 초기화 (한 번만 초기화하여 재사용)
import google.generativeai as genai
genai.configure(api_key=GOOGLE_API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.0-flash-exp')

# 상수 정의
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
MAX_TEXT_LENGTH = 10000
MAX_TRANSCRIPT_LENGTH = 15000

# source_type과 폴더 매핑
SOURCE_TYPE_FOLDERS = {
    'youtube': 'Youtube',
    'article': 'Articles',
    'webpage': 'WebClips',
    'x': 'X'
}

def get_save_path(source_type: str, content_category: str) -> Path:
    """
    source_type과 content_category를 기반으로 저장 경로 반환
    폴더가 없으면 자동 생성
    
    예시: Youtube/tutorial/, Articles/technical_article/
    """
    # source_type에 해당하는 폴더명 가져오기
    folder_name = SOURCE_TYPE_FOLDERS.get(source_type, 'Others')
    
    # content_category 정리 (공백, 특수문자 처리)
    safe_category = content_category.replace(' ', '_').lower()
    
    # 경로 생성: VAULT_PATH / source_type_folder / content_category /
    save_path = VAULT_PATH / folder_name / safe_category
    
    # 폴더가 없으면 생성
    save_path.mkdir(parents=True, exist_ok=True)
    
    return save_path

print(f"📁 Vault 경로: {VAULT_PATH}")
print(f"📹 YouTube: {YOUTUBE_PATH}")
print(f"📄 Articles: {ARTICLES_PATH}")
print(f"🔖 WebClips: {WEBCLIPS_PATH}")
print(f"🅧 X: {X_PATH}")
print(f"🤖 Gemini 모델: gemini-2.0-flash-exp")
