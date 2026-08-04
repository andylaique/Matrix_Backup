from auth import get_current_user
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from secure_reader.schemas.metrics import MetricsUpdate, MetricsCreate, MetricsRead
from secure_reader.services import metrics

router = APIRouter(prefix="/metrics", tags=["metrics"], dependencies=[Depends(get_current_user)])

@router.get("/", response_model=list[MetricsRead])
def list_metrics(db: Session = Depends(get_db)):
    return metrics.list_metrics(db)

@router.get("/{met_id}", response_model=MetricsRead)
def get_metrics(met_id: int, db: Session = Depends(get_db)):
    metrics_record = metrics.get_metrics(db, met_id)
    if not metrics_record:
        raise HTTPException(status_code=404, detail="Metrics record not found")
    return metrics_record


@router.post("/", response_model=MetricsRead, status_code=status.HTTP_201_CREATED)
def create_metrics(
    data: MetricsCreate, 
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user) 
):
    return metrics.create_metrics(db, data, current_user)


@router.put("/{met_id}", response_model=MetricsRead)
def update_metrics(
    met_id: int, data: MetricsUpdate, db: Session = Depends(get_db)
):
    metrics.get_metrics(db, met_id)
    return metrics.update_metrics(db, met_id, data)

@router.delete("/{met_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metrics(met_id: int, db: Session = Depends(get_db)):
    metrics.get_metrics(db, met_id)
    metrics.delete_metrics(db, met_id)
    return None
