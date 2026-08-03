from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from Matrix.schemas import metrics as schemas
import Matrix.services.metrics as services

router = APIRouter(prefix="/metrics", tags=["Dashboard Metrics Operations"])

@router.post("/", response_model=schemas.MetricsRead, status_code=status.HTTP_201_CREATED)
def add_automated_metric(
    payload: schemas.MetricsCreate, 
    db: Session = Depends(get_db), 
    current_user: services.MockUser = Depends(services.get_current_user)
):
    return services.log_extension_metrics(db, payload, current_user.user_id)

@router.get("/", response_model=List[schemas.MetricsRead])
def get_global_metrics_pool(
    db: Session = Depends(get_db), 
    admin_user: services.MockUser = Depends(services.require_admin)
):
    return services.fetch_all_metrics(db)

@router.get("/{met_id}", response_model=schemas.MetricsRead)
def get_single_metric(
    met_id: int, 
    db: Session = Depends(get_db), 
    admin_user: services.MockUser = Depends(services.require_admin)
):
    return services.fetch_single_metric(db, met_id)

@router.delete("/{met_id}")
def delete_metric_log(
    met_id: int, 
    db: Session = Depends(get_db), 
    admin_user: services.MockUser = Depends(services.require_admin)
):
    return services.delete_metric_record(db, met_id)

@router.delete("/", status_code=status.HTTP_200_OK)
def clean_entire_metrics_pool(
    db: Session = Depends(get_db), 
    admin_user: services.MockUser = Depends(services.require_admin)
):
    return services.delete_all_metrics_records(db)
