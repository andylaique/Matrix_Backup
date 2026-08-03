from sqlalchemy.orm import Session
from Matrix.models.metrics import Metrics  

class MetricRepository:
    def create(self, db: Session, metric_data: dict) -> Metrics:
        db_obj = Metrics(**metric_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_by_id(self, db: Session, met_id: int) -> Metrics:
        return db.query(Metrics).filter(Metrics.met_id == met_id).first()

    def list_all(self, db: Session) -> list[Metrics]:
        return db.query(Metrics).all()

    def delete(self, db: Session, db_obj: Metrics) -> None:
        db.delete(db_obj)
        db.commit()

metrics = MetricRepository()
