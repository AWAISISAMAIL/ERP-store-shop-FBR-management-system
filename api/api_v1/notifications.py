from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_user
from schemas.notification import NotificationOut
from services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("/", response_model=List[NotificationOut])
def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get notifications for current user."""
    service = NotificationService(db)
    return service.list_notifications(user_id=current_user.id, skip=skip, limit=limit)

@router.get("/unread-count")
def unread_count(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get count of unread notifications."""
    service = NotificationService(db)
    count = service.get_unread_count(user_id=current_user.id)
    return {"unread_count": count}

@router.post("/{notification_id}/mark-read")
def mark_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Mark a notification as read."""
    service = NotificationService(db)
    notif = service.mark_as_read(notification_id, user_id=current_user.id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"detail": "Notification marked as read"}