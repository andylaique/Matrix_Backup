from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from sqlalchemy.orm import Session
from config import settings
from database import get_db
from Matrix.services import registration

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="registration/login/")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        firstname: str = payload.get("sub")
        if firstname is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = registration.get_user_by_firstname(db, firstname=firstname, lastname=payload.get("lastname"))
    if user is None:
        raise credentials_exception
        
    return user

def require_admin(current_user = Depends(get_current_user)):
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Admin privileges required"
        )
    return current_user