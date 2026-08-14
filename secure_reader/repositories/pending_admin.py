from secure_reader.models.pending_admin import PendingAdmin
from sqlalchemy.orm import Session
from uuid import UUID

class PendingAdminRepository:
    def __init__(self):
        self.model = PendingAdmin 

    def get(self, db: Session, pending_id: UUID):
        return db.query(self.model).filter(self.model.pending_id == pending_id).first()

    def list_pending(self, db: Session):
        return db.query(self.model).all()

    def create(self, db: Session, data: dict):
        pending = self.model(**data)
        db.add(pending)
        db.commit()
        db.refresh(pending)
        return pending

    def update(self, db: Session, db_obj: PendingAdmin, data: dict):
        for field, value in data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, db_obj: PendingAdmin):
        db.delete(db_obj)
        db.commit()

pending_admin = PendingAdminRepository()