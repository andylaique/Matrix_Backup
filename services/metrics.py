from fastapi import HTTPException, status
from repositories.metrics_repository import metrics_repository
from schemas.metrics import MetricsCreate, MetricsUpdate
from sqlalchemy.orm import Session 

def get_metrics(db: Session, met_id: int):
    metric =  metrics_repository.get(db, met_id)
    if not metric: 
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND, detail="Metric not found"
        )
    return metric

def list_metrics(db: Session):
    return metrics_repository.list_metrics(db)

def create_metrics(db: Session, data: MetricsCreate):
    return metrics_repository.create(db, data.model_dump())

def update_metrics(db: Session, met_id: int,  data: MetricsUpdate):
    metric = get_metrics(db, met_id)
    return metrics_repository.update(db, metric, data.model_dump(exclude_unset=True))

def delete_metrics(db: Session, met_id: int):
    metric = get_metrics(db, met_id)
    metrics_repository.delete(db, metric)