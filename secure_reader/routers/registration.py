from jose import jwt
from config import settings
from secure_reader.limiter import limiter
from auth import get_current_user
from fastapi import APIRouter, Depends, status, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import func
from secure_reader.services.crypto import decrypt_email, hash_email
from uuid import UUID
from database import get_db
from secure_reader.schemas.registration import RegistrationCreate, RegistrationRead, RegistrationUpdate 
from secure_reader.services import registration
from secure_reader.models import TokenBlacklist, Registration
from secure_reader.schemas.registration import PasswordChangeRequest
from secure_reader.schemas.registration import ForgotPasswordRequest, ResetPasswordRequest
from datetime import timedelta


router = APIRouter(prefix="/registration", tags=["registration"])

profile_router = APIRouter(prefix="/user", tags=["user"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="user/login")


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


@router.get("/monthly")
def get_monthly_registrations(db: Session = Depends(get_db)):
    return {"monthlyData": registration.get_monthly_registration_stats(db)}


@router.get("/regions")
def get_regional_usage(db: Session = Depends(get_db)):
    return {"regionalData": registration.get_regional_registration_stats(db)}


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
    new_user = registration.create_user(db, data)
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
        "location": new_user.location,
        "role": new_user.role,
        "created_at": getattr(new_user, "created_at", None)
    }


@profile_router.put("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    data: PasswordChangeRequest, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if not registration.verify_password(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    
    update_data = {"password": data.new_password}
    registration.update_user(db, current_user.user_id, update_data)
    return {"detail": "Password changed successfully."}


@profile_router.put("/set-password", status_code=status.HTTP_200_OK)
def set_initial_password(
    data: PasswordChangeRequest, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if not registration.verify_password(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Incorrect temporary password.")
    
    update_data = {"password": data.new_password}
    registration.update_user(db, current_user.user_id, update_data)
    return {"detail": "Password updated successfully. Please log in again."}


@profile_router.post("/forgot-password", status_code=status.HTTP_200_OK)
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    target_hash = hash_email(data.email)
    user = db.query(Registration).filter(Registration.email_hash == target_hash).first()
    if not user:
        return {"detail": "A reset link has been sent to your email."}
    
    reset_token = registration.create_access_token(
        data={"sub": str(user.user_id)},
        expires_delta=timedelta(minutes=3)
    )

    print(f"🔐 RESET TOKEN FOR DEV: {reset_token}")

    return {"detail": "A reset link has been sent to your email."}


@profile_router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(data.reset_token, settings.PUBLIC_KEY, algorithms=["RS256"])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=400, detail="Invalid or expired token.")
        
        user = registration.get_user(db, UUID(user_id))
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired token.")
    
    update_data = {"password": data.new_password}
    registration.update_user(db, user.user_id, update_data)
    
    return {"detail": "Password reset successfully. You can now log in."}



@profile_router.put("/{user_id}", response_model=RegistrationRead)
def update_user(
    user_id: UUID, 
    data: RegistrationUpdate, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user) 
):
    user = registration.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if current_user.user_id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this user."
        )
    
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
def delete_user(
    user_id: UUID, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user) 
):
    user = registration.get_user(db, user_id)
    
    if current_user.user_id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this user."
        )
    
    registration.delete_user(db, user_id)
    return None


@profile_router.post("/logout", status_code=status.HTTP_200_OK)
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    is_blacklisted = db.query(TokenBlacklist).filter(TokenBlacklist.token == token).first()
    if is_blacklisted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Token already logged out"
        )
    
    new_blacklist = TokenBlacklist(token=token)
    db.add(new_blacklist)
    db.commit()
        
    return {"detail": "Successfully logged out"}


@profile_router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    target_hash = hash_email(form_data.username)
    
    from secure_reader.models.registration import Registration
    user = db.query(Registration).filter(Registration.email_hash == target_hash).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    if not registration.verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user.last_active = func.now()
    db.commit()

    access_token = registration.create_access_token(data={"sub": f"{user.first_name} {user.last_name}"})
    return {"access_token": access_token, "token_type": "bearer"}