from cryptography.fernet import Fernet
from config import settings

fernet = Fernet(settings.EMAIL_ENCRYPTION_KEY.encode())

def encrypt_email(plain_email: str) -> str:
    """Safely normalizes and encrypts an email address."""
    if not plain_email:
        return ""
    clean_email = plain_email.strip().lower()
    encrypted_bytes = fernet.encrypt(clean_email.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")

def decrypt_email(encrypted_email: str) -> str:
    """Decrypts a token token, falling back to the original string if parsing fails."""
    if not encrypted_email:
        return ""
    try:
        decrypted_bytes = fernet.decrypt(encrypted_email.encode("utf-8"))
        return decrypted_bytes.decode("utf-8")
    except Exception:
        return encrypted_email
