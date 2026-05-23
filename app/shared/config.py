import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
DOTENV_PATH = BASE_DIR / ".env"
if DOTENV_PATH.exists():
    load_dotenv(DOTENV_PATH)


class Settings:
    def __init__(self) -> None:
        self.app_name = os.getenv("APP_NAME", "PyMercury")
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///data/app.db")
        self.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")
        self.admin_username = os.getenv("ADMIN_USERNAME", "admin")
        self.admin_password_hash = os.getenv(
            "ADMIN_PASSWORD_HASH",
            "pbkdf2_sha256$260000$cHltZXJjdXJ5LWRlZmF1bHQtYWRtaW4tc2FsdA$hUF5TxAnYnU2K91NJQmGVhC9jfLU9sCVZQuXxeJqCnY",
        )
        self.upload_dir = Path(os.getenv("UPLOAD_DIR", "app/static/uploads"))
        self.footer_text = os.getenv("FOOTER_TEXT", "PyMercury - Python web framework")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
