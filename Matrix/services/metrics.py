from fastapi import HTTPException, status, Header, Depends
from sqlalchemy.orm import Session
from typing import Optional
from Matrix.repositories.metrics import metrics
from Matrix.schemas import metrics as schemas
from Matrix.models.metrics import Metrics 
from datetime import datetime

class MockUser:
    def __init__(self, user_id: int, is_admin: bool):
        self.user_id = user_id
        self.is_admin = is_admin

def get_current_user(x_token: Optional[str] = Header(None)) -> MockUser:
    if not x_token or not x_token.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_value = x_token.replace("Bearer ", "").strip()
    
    if token_value == "mock_admin_token":
        return MockUser(user_id=999, is_admin=True)
    elif token_value == "mock_user_token":
        return MockUser(user_id=123, is_admin=False)
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

def require_admin(current_user: MockUser = Depends(get_current_user)) -> MockUser:
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return current_user

def log_extension_metrics(db: Session, data: schemas.MetricsCreate, user_id: int):
    clean_payload = {
        "comments_purified": data.comments_purified,
        "images_described": data.images_described,
        "user_id": user_id,
        "datetimestamp": datetime.now()
    }
    return metrics.create(db, clean_payload)

def fetch_all_metrics(db: Session):
    return metrics.list_all(db)

def fetch_single_metric(db: Session, met_id: int):
    record = metrics.get_by_id(db, met_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metric profile not found")
    return record

def delete_metric_record(db: Session, met_id: int):
    record = fetch_single_metric(db, met_id)
    metrics.delete(db, record)
    return {"detail": "Metric log successfully deleted"}

def delete_all_metrics_records(db: Session):
    db.query(Metrics).delete()
    db.commit()
    return {"detail": "All metrics logs successfully deleted"}
