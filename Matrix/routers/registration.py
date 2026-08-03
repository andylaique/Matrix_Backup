from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from Matrix.services.crypto import decrypt_email
from uuid import UUID
from database import get_db
from Matrix.schemas.registration import RegistrationCreate, RegistrationRead, RegistrationUpdate 
from Matrix.services import registration

router = APIRouter(prefix="/registration", tags=["registration"])

profile_router = APIRouter(prefix="/user_profile", tags=["user_profile"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="registration/login")


@router.get("/", response_model=list[RegistrationRead])
def list_users(db: Session = Depends(get_db)):
    users = registration.list_users(db)
    
    for user in users:
        if user.email:
            user.email = decrypt_email(user.email)
            
    return users


@router.get("/{user_id}", response_model=RegistrationRead)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    user = registration.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    user.email = decrypt_email(user.email)
    return user


@router.post("/", response_model=RegistrationRead, status_code=status.HTTP_201_CREATED)
def create_user(data: RegistrationCreate, db: Session = Depends(get_db)):
    existing_user = registration.get_user_by_email(db, data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="User with this Email already registered"
        )

    new_user = registration.create_user(db, data)
    new_user.email = decrypt_email(new_user.email)

    return new_user


@profile_router.put("/{user_id}", response_model=RegistrationRead)
def update_user(
    user_id: UUID, data: RegistrationUpdate, db: Session = Depends(get_db)
):
    registration.get_user(db, user_id)
    return registration.update_user(db, user_id, data)


@profile_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, db: Session = Depends(get_db)):
    registration.get_user(db, user_id)
    registration.delete_user(db, user_id)
    return None


@profile_router.post("/logout", status_code=status.HTTP_200_OK)
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if registration.is_token_blacklisted(db, token):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Token already logged out"
        )
        
    registration.blacklist_token(db, token)
    return {"detail": "Successfully logged out from server-side"}


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = registration.get_user_by_name_string(db, full_name_string=form_data.username)
    
    if not user or not registration.verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect name or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token = registration.create_access_token(data={"sub": f"{user.first_name} {user.last_name}"})
    return {"access_token": access_token, "token_type": "bearer"}
