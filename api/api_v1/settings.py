from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from core.deps import get_current_owner
from schemas.settings import SettingsUpdate, SettingsFullOut, ShopInfo
from services.settings_service import SettingsService

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("/", response_model=SettingsFullOut)
def get_settings(
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Get all settings (owner only)."""
    service = SettingsService(db)
    service.initialize_defaults()  # ensure defaults exist
    settings = service.get_all()
    shop_info = service.get_shop_info()
    # Build response
    return SettingsFullOut(
        shop=ShopInfo(**shop_info),
        mode=settings.get("mode", "simple"),
        expiry_alert_days=int(settings.get("expiry_alert_days", 3)),
        contact={
            "whatsapp_number": settings.get("whatsapp_number", ""),
            "phone_number": settings.get("phone_number", ""),
            "optional_number": settings.get("optional_number", "")
        },
        groups=[]  # future: other group settings
    )

@router.put("/")
def update_settings(
    update: SettingsUpdate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Update settings (owner only). Only allowed keys will be updated."""
    service = SettingsService(db)
    service.update_settings(update.settings, user_id=current_owner.id)
    return {"detail": "Settings updated successfully"}