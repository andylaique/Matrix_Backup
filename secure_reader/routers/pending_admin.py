from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from database import get_db
from auth import get_current_user
from secure_reader.schemas.pending_admin import PendingAdminCreate, PendingAdminRead
from secure_reader.services import pending_admin as pending_admin_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/request", status_code=status.HTTP_201_CREATED)
def request_new_admin(
    data: PendingAdminCreate, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only existing admins can request new administrator accounts."
        )
    
    return pending_admin_service.request_pending_admin(db, data, current_user)


@router.post("/approve/{pending_id}")
def approve_admin_request(
    pending_id: UUID, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can approve requests.")
    
    result = pending_admin_service.approve_pending_admin(db, pending_id, current_user)
    
    return {"message": result["detail"], "status": result.get("status", "pending")}

@router.get("/pending", response_model=list[PendingAdminRead])
def list_pending_approvals(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can view pending administrator requests."
        )
    
    return pending_admin_service.list_pending_admins(db)

@router.delete("/reject/{pending_id}", status_code=status.HTTP_200_OK)
def reject_admin_request(
    pending_id: UUID, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required.")

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can reject requests.")
    
    pending = pending_admin_service.get_pending_admin(db, pending_id)
    if not pending:
        raise HTTPException(404, "Pending request not found")
    
    pending_admin_service.delete_pending_admin(db, pending)
    
    return {"message": "Request rejected and deleted."}