import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import HTTPException, status
import bcrypt
import jwt 
import hashlib
import hmac
from config import settings
from Matrix.repositories.registration_repository import registration_repository
from Matrix.schemas.registration import RegistrationUpdate, RegistrationCreate
from sqlalchemy.orm import Session 
from Matrix.services.crypto import encrypt_email, decrypt_email


def get_email_hash(email: str) -> str:
    """Generates a deterministic hash for indexing and unique matching."""
    return hmac.new(
        settings.EMAIL_HASH_KEY.encode('utf-8'),
        email.strip().lower().encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


def get_user(db: Session, user_id: int):
    user = registration_repository.get(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


def get_user_by_email(db: Session, email: str):
    """Finds a user by looking up their deterministic email hash."""
    target_hash = get_email_hash(email)
    return db.query(registration_repository.model).filter_by(email_hash=target_hash).first()


def get_by_first_name(db: Session, first_name: str, last_name: str):
    return registration_repository.get_by_first_name(db, first_name, last_name)


def list_users(db: Session):
    return registration_repository.list_users(db)


def create_user(db: Session, data: RegistrationCreate):
    existing_user = get_user_by_email(db, data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User with this Email already registered"
        )
        
    user_data = data.model_dump()
    plain_password = user_data.pop("password")

    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    user_data["password"] = hashed_bytes.decode("utf-8")
    
    user_data["email"] = encrypt_email(data.email)
    user_data["email_hash"] = get_email_hash(data.email)
    
    user = registration_repository.create(db, user_data)
    return user


def update_user(db: Session, user_id: int, data: RegistrationUpdate):
    user = get_user(db, user_id)
    update_data = data.model_dump(exclude_unset=True)
    
    if "email" in update_data:
        update_data["email_hash"] = get_email_hash(update_data["email"])
        update_data["email"] = encrypt_email(update_data["email"])
    
    if "password" in update_data:
        plain_password = update_data.pop("password")
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
        update_data["password"] = hashed_bytes.decode("utf-8")
        
    return registration_repository.update(db, user, update_data)


def delete_user(db: Session, user_id: int):
    user = get_user(db, user_id)
    registration_repository.delete(db, user)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Generates an indefinite access token that is valid until explicitly logged out."""
    to_encode = data.copy()
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


def blacklist_token(db: Session, token: str):
    """Stores a revoked token signature in the database to log a user out."""
    from Matrix.models.refresh_token import RefreshToken
    db_token = RefreshToken(token=token, created_at=datetime.now(timezone.utc))
    db.add(db_token)
    db.commit()


def is_token_blacklisted(db: Session, token: str) -> bool:
    """Checks if an access token has already been blacklisted by logging out."""
    from Matrix.models.refresh_token import RefreshToken
    return db.query(RefreshToken).filter_by(token=token).first() is not None
