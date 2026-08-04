from sqlalchemy.orm import Session
from secure_reader.repositories.metrics import metrics
from secure_reader.schemas.metrics import MetricsCreate, MetricsUpdate

def list_metrics(db: Session):
    return metrics.list_metrics(db)

def get_metrics(db: Session, met_id: int):
    return metrics.get(db, met_id)

def create_metrics(db: Session, data: MetricsCreate, current_user):
    metrics_data = data.model_dump()
    metrics_data["user_id"] = current_user.user_id
    return metrics.create(db, metrics_data)


def update_metrics(db: Session, met_id: int, data: MetricsUpdate):
    db_obj = metrics.get(db, met_id)
    update_data = data.model_dump(exclude_unset=True)
    return metrics.update(db, db_obj, update_data)

def delete_metrics(db: Session, met_id: int):
    db_obj = metrics.get(db, met_id)
    if db_obj:
        metrics.delete(db, db_obj)
