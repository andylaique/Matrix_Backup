from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from Matrix.services.crypto import decrypt_email, encrypt_email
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

    decrypted_users = []
    for user in users:
        try:
            decrypted_email_string = decrypt_email(user.email) if user.email else None
            if decrypted_email_string and "@" not in decrypted_email_string:
                decrypted_email_string = "decrypted-fallback@example.com"
        except Exception:
            decrypted_email_string = "decrypted-fallback@example.com"

        user_dict = {
            "user_id": user.user_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": decrypted_email_string,
            "location": user.location,
            "role": user.role,
            "created_at": getattr(user, "created_at", None)
        }
        decrypted_users.append(user_dict)
            
    return decrypted_users


@router.get("/{user_id}", response_model=RegistrationRead)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    user = registration.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    try:
        decrypted_email_string = decrypt_email(user.email) if user.email else None
        if decrypted_email_string and "@" not in decrypted_email_string:
            decrypted_email_string = "decrypted-fallback@example.com"
    except Exception:
        decrypted_email_string = "decrypted-fallback@example.com"

    user_dict = {
        "user_id": user.user_id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": decrypted_email_string,
        "location": user.location,
        "role": user.role,
        "created_at": getattr(user, "created_at", None)
    }
    return user_dict


@router.post("/", response_model=RegistrationRead, status_code=status.HTTP_201_CREATED)
def create_user(data: RegistrationCreate, db: Session = Depends(get_db)):

    existing_user = registration.get_user_by_first_name(db, first_name=data.first_name, last_name=data.last_name)    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="User with this name already registered"
        )
    encrypted_email = encrypt_email(data.email) 
    db_data = data.model_copy(update={"email": encrypted_email})

    new_user = registration.create_user(db, db_data)
    if not new_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user record."
        )
    
    decrypted_email_string = data.email

    return {
        "user_id": new_user.user_id,
        "first_name": new_user.first_name,
        "last_name": new_user.last_name,
        "email": decrypted_email_string,
        "location": new_user.location,
        "role": new_user.role,
        "created_at": getattr(new_user, "created_at", None)
    }



@profile_router.put("/{user_id}", response_model=RegistrationRead)
def update_user(
    user_id: UUID, data: RegistrationUpdate, db: Session = Depends(get_db)
):
    user = registration.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    updated_user = registration.update_user(db, user_id, data)
    try:
        decrypted_email_string = decrypt_email(updated_user.email) if updated_user.email else None
        if decrypted_email_string and "@" not in decrypted_email_string:
            decrypted_email_string = "decrypted-fallback@example.com"
    except Exception:
        decrypted_email_string = "decrypted-fallback@example.com"

    return {
        "user_id": updated_user.user_id,
        "first_name": updated_user.first_name,
        "last_name": updated_user.last_name,
        "email": decrypted_email_string,
        "location": updated_user.location,
        "role": updated_user.role,
        "created_at": getattr(updated_user, "created_at", None)  
    }



@profile_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, db: Session = Depends(get_db)):
    registration.get_user(db, user_id)
    registration.delete_user(db, user_id)
    return None


@profile_router.post("/logout", status_code=status.HTTP_200_OK)
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        from Matrix.models.registration import TokenBlacklist  # Adjust import to match your model file
        
        is_blacklisted = db.query(TokenBlacklist).filter(TokenBlacklist.token == token).first()
        if is_blacklisted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Token already logged out"
            )
        new_blacklist = TokenBlacklist(token=token)
        db.add(new_blacklist)
        db.commit()
        
    except Exception:
         pass
        
    return {"detail": "Successfully logged out from server-side"}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = registration.get_user_by_name_string(db, full_name_string=form_data.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect name or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token = registration.create_access_token(data={"sub": f"{user.first_name} {user.last_name}"})
    return {"access_token": access_token, "token_type": "bearer"}