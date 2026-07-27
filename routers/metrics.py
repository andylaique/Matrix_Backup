from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas.metrics import MetricsUpdate, MetricsCreate, MetricsRead
from services import metrics_services

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/", response_model=list[MetricsRead])
def list_metrics(db: Session = Depends(get_db)):
    return metrics_services.list_metrics(db)

@router.get("/{met_id}", response_model=MetricsRead)
def get_metrics(met_id: int, db: Session = Depends(get_db)):
    metrics = metrics_services.get_metrics(db, met_id)
    if not metrics:
        raise HTTPException(status_code=404, detail="Metrics record not found")
    return metrics

@router.post("/", response_model=MetricsRead, status_code=status.HTTP_201_CREATED)
def create_metrics(data: MetricsCreate, db: Session = Depends(get_db)):
    return metrics_services.create_metrics(db, data)

@router.put("/{met_id}", response_model=MetricsRead)
def update_metrics(
    met_id: int, data: MetricsUpdate, db: Session = Depends(get_db)
):
    metrics_services.get_metrics(db, met_id)
    return metrics_services.update_metrics(db, met_id, data)

@router.delete("/{met_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metrics(met_id: int, db: Session = Depends(get_db)):
    metrics_services.get_metrics(db, met_id)
    metrics_services.delete_metrics(db, met_id)
    return None