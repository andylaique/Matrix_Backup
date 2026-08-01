from Matrix.models.registration import Registration
from sqlalchemy.orm import Session

class RegistrationRepository:
    def __init__(self):
        self.model = Registration 

    def get(self, db: Session, user_id: int):
        return db.query(self.model).filter(self.model.user_id == user_id).first()

    def get_by_email(self, db: Session, email: str):
        return db.query(self.model).filter(self.model.email == email).first()

    def get_by_first_name(self, db: Session, first_name: str, last_name: str):
        return db.query(self.model).filter(
            self.model.first_name == first_name,
            self.model.last_name == last_name
        ).first()


    def list_users(self, db: Session):
        return db.query(self.model).all()

    def create(self, db: Session, data: dict):
        user = self.model(**data)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, db_obj: Registration, data: dict):
        for field, value in data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, db_obj: Registration):
        db.delete(db_obj)
        db.commit()

registration_repository = RegistrationRepository()