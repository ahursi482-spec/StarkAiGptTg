import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "30"))
DATABASE_PATH = os.getenv("DATABASE_PATH", "stark_ai.db")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Ты STARK AI — полезный и точный ИИ-ассистент. Отвечай на языке пользователя."
)

def validate_config():
    missing = []
    if not BOT_TOKEN or BOT_TOKEN == "PASTE_TELEGRAM_BOT_TOKEN_HERE":
        missing.append("BOT_TOKEN")
    if not GEMINI_API_KEY or GEMINI_API_KEY == "PASTE_GEMINI_API_KEY_HERE":
        missing.append("GEMINI_API_KEY")
    if missing:
        raise RuntimeError(
            "Не заполнены переменные в .env: " + ", ".join(missing) +
            ". Скопируй .env.example в .env и добавь свои ключи."
        )
    if DAILY_LIMIT < 1:
        raise RuntimeError("DAILY_LIMIT должен быть не меньше 1.")
