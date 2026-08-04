import os
from cryptography.fernet import Fernet
from config import settings
import hashlib 

fernet = Fernet(settings.EMAIL_ENCRYPTION_KEY.encode())

def encrypt_email(plain_email: str) -> str:
    clean_email = plain_email.strip().lower()
    encrypted_bytes = fernet.encrypt(clean_email.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")

def decrypt_email(encrypted_email: str) -> str:
    decrypted_bytes = fernet.decrypt(encrypted_email.encode("utf-8"))
    return decrypted_bytes.decode("utf-8")

def hash_email(email: str) -> str:
    return hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()