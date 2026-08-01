import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME: str = "SecureReader API"
    
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/securereader_db")
    
    JWT_SECRET: str = os.getenv("JWT_SECRET", "super_secret_fallback_key_12345")
    EMAIL_HASH_KEY: str = os.getenv("EMAIL_HASH_KEY", "super_secret_fallback_hash_key")

    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))
    EMAIL_ENCRYPTION_KEY: str = os.getenv("EMAIL_ENCRYPTION_KEY", "fallback_key_only_for_local_dev_1234=")


settings = Settings()
