import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(dotenv_path=BASE_DIR / ".env")

class Settings:
    APP_NAME: str = "SecureReader API"
    
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    
    JWT_SECRET: str = os.getenv("JWT_SECRET")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    EMAIL_ENCRYPTION_KEY: str = os.getenv("EMAIL_ENCRYPTION_KEY")


settings = Settings()

if not settings.JWT_SECRET or not settings.EMAIL_ENCRYPTION_KEY or not settings.DATABASE_URL:
    raise RuntimeError(
        "CRITICAL ERROR: Environment variables are missing! "
        "Please ensure your '.env' file exists in the root directory "
        "and contains values for DATABASE_URL, JWT_SECRET, and EMAIL_ENCRYPTION_KEY."
    )