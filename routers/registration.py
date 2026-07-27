from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas.registration import RegistrationCreate, RegistrationRead, RegistrationUpdate 
from services import registration_services

router = APIRouter(prefix="/registration", tags=["registration"])

@router.get("/", response_model=list[RegistrationRead])
def list_users(db: Session = Depends(get_db)):
    return registration_services.list_users(db)

@router.get("/{user_id}", response_model=RegistrationRead)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = registration_services.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=RegistrationRead, status_code=status.HTTP_201_CREATED)
def create_user(data: RegistrationCreate, db: Session = Depends(get_db)):
    existing_user = registration_services.get_user_by_email(db, data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Email already registered"
        )
    return registration_services.create_user(db, data)

@router.put("/{user_id}", response_model=RegistrationRead)
def update_user(
    user_id: int, data: RegistrationUpdate, db: Session = Depends(get_db)
):
    registration_services.get_user(db, user_id)
    
    return registration_services.update_user(db, user_id, data)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    registration_services.get_user(db, user_id)
    
    registration_services.delete_user(db, user_id)
    return None
