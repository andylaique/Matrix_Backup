from fastapi import HTTPException, status
import bcrypt
from repositories.registration_repository import registration_repository
from schemas.registration import RegistrationUpdate, RegistrationCreate
from sqlalchemy.orm import Session 

def get_user(db: Session, user_id: int):
    user = registration_repository.get(db, user_id)
    if not user:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user

def get_user_by_email(db: Session, email: str):
    user = registration_repository.get_by_email(db, email)
    return user

def list_users(db: Session):
    return registration_repository.list_users(db)

def create_user(db: Session, data: RegistrationCreate):
    existing_user = registration_repository.get_by_email(db, data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )
    
    user_data = data.model_dump()
    plain_password = user_data.pop("password")

    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    
    user_data["password_hash"] = hashed_bytes.decode("utf-8")
    
    user = registration_repository.create(db, user_data)
    return user


def update_user(db: Session, user_id:int, data: RegistrationUpdate):
    user = get_user(db, user_id)

    update_data = data.model_dump(exclude_unset=True)
    
    if "password" in update_data:
        plain_password = update_data.pop("password")
        
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
        update_data["password_hash"] = hashed_bytes.decode("utf-8")
        
    return registration_repository.update(db, user, update_data)

def delete_user(db: Session, user_id:int):
    user = get_user(db, user_id)
    registration_repository.delete(db, user)