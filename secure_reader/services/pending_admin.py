import os
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from secure_reader.repositories.pending_admin import pending_admin
from secure_reader.schemas.pending_admin import PendingAdminCreate
from secure_reader.services import registration
from secure_reader.models.registration import Registration
from secure_reader.services.crypto import hash_email  
from secure_reader.services.email import send_email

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
    
    approved_ids = pending.approved_by_ids.split(",") if pending.approved_by_ids else []
    if str(current_user.user_id) in approved_ids:
        raise HTTPException(400, "You have already approved this request.")
    
    pending.approval_count += 1
    approved_ids.append(str(current_user.user_id))
    pending.approved_by_ids = ",".join(approved_ids)
    
    if pending.approval_count >= APPROVAL_THRESHOLD:
        
        new_password = os.getenv("DEFAULT_ADMIN_PASSWORD") 

        registration.create_user(db, {
            "first_name": pending.first_name,
            "last_name": pending.last_name,
            "email": pending.email,
            "password": new_password,
            "location": "System",
            "role": "admin"
        })

        send_email(
            to_email=pending.email,
            subject="Welcome! Your Admin Account is Ready",
            html_content=f"""
            <h2>Welcome to SecureReader!</h2>
            <p>Your administrator account has been approved by the team.</p>
            <p><strong>Email:</strong> {pending.email}<br>
            <strong>Temporary Password:</strong> {new_password}</p>
            <p>Please log in and change your password immediately.</p>
            """
        )
        
        pending_admin.delete(db, pending) 
        return {"detail": "Approved! Admin account created.", "status": "approved"}
def list_pending_admins(db: Session):
    return pending_admin.list_pending(db)