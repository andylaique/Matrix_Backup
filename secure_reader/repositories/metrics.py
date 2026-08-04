from os import read

from secure_reader.models.metrics import Metrics
from sqlalchemy.orm import Session

class MetricRepository:
    def __init__(self):
        self.model = Metrics 

    def get(self, db: Session, met_id: int):
        return db.query(self.model).filter(self.model.met_id == met_id).first()

    def list_metrics(self, db: Session):
        return db.query(self.model).all()

    def create(self, db: Session, data: dict):
        metrics = self.model(**data)
        db.add(metrics)
        db.commit()
        db.refresh(metrics)
        return metrics

    def update(self, db: Session, db_obj: Metrics, data: dict):
        for field, value in data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, db_obj: Metrics):
        db.delete(db_obj)
        db.commit()

metrics= MetricRepository()











