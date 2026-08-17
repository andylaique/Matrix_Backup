import os
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from secure_reader.repositories.pending_admin import pending_admin
from secure_reader.schemas.pending_admin import PendingAdminCreate
from secure_reader.services import registration
from secure_reader.models.registration import Registration
from secure_reader.models.pending_admin import PendingAdmin 
from secure_reader.services.crypto import hash_email  
from secure_reader.services.email import send_email
from secure_reader.schemas.registration import RegistrationCreate 

APPROVAL_THRESHOLD = int(os.getenv("ADMIN_APPROVAL_THRESHOLD", 4))

def request_pending_admin(db: Session, data: PendingAdminCreate, current_user):
    hashed_target_email = hash_email(data.email)
    
    existing = db.query(Registration).filter(
        Registration.email_hash == hashed_target_email
    ).first()
    
    if existing:
        raise HTTPException(400, "An account with this email already exists.")
    
    pending_data = data.model_dump()
    pending_data["requested_by"] = current_user.user_id
    pending_data["approval_count"] = 0

    if not pending_data.get("location"):
        pending_data["location"] = "Not Specified"
    
    created_pending= pending_admin.create(db, pending_data)
    admins = db.query(Registration).filter(Registration.role == "admin").all()
    for admin in admins:
        if admin.email:
            send_email(
                to_email=admin.email,
                subject="Action Required: New Admin Approval Request",
                html_content=f"""
                <h2>New Admin Request</h2>
                <p><strong>{current_user.first_name} {current_user.last_name}</strong> has requested a new admin account for <strong>{data.first_name} {data.last_name}</strong>.</p>
                <p>Please log in to the dashboard to approve or deny this request.</p>
                """
            )
    
    return created_pending

def approve_pending_admin(db: Session, pending_id: UUID, current_user):
    pending = pending_admin.get(db, pending_id)
    if not pending:
        raise HTTPException(404, "Pending request not found")

    if current_user.user_id in pending.approved_by_ids:
        raise HTTPException(400, "You have already approved this request.")
        
    pending.approved_by_ids.append(current_user.user_id)
    
    pending.approval_count += 1
    
    db.commit()
    
    if pending.approval_count >= APPROVAL_THRESHOLD:
        new_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "TempPass123!") 

        registration.create_user(
            db,
            RegistrationCreate(
                first_name=pending.first_name,
                last_name=pending.last_name,
                email=pending.email,
                password=new_password,
                location=pending.location,
                role="admin",
                confirm_password=new_password 
            )
        )

        try:
            pending_admin.delete(db, pending) 
            db.commit()
            return {"detail": "Approved! Admin account created.", "status": "approved"}
        except Exception as e:
            db.rollback()  
            print(f"CRITICAL ERROR: Could not delete pending record: {e}")
            raise HTTPException(500, "Failed to complete admin creation process.")
    
    return {"detail": f"Approved ({pending.approval_count}/{APPROVAL_THRESHOLD}). Waiting for more votes."}

def get_pending_admin(db: Session, pending_id: UUID):
    return pending_admin.get(db, pending_id)

def delete_pending_admin(db: Session, pending: PendingAdmin):
    pending_admin.delete(db, pending)

def list_pending_admins(db: Session):
    return pending_admin.list_pending(db)