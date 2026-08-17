from sqlalchemy.orm import Session
from repositories.base import BaseRepository
from models.settings import Setting
from core.config import settings as app_settings
from typing import List, Dict
from schemas.settings import SettingItem

class SettingsService:
    def __init__(self, db: Session):
        self.repo = BaseRepository[Setting](Setting, db)

    def initialize_defaults(self):
        """Seed settings if not exists."""
        defaults = {
            "mode": "simple",
            "expiry_alert_days": str(app_settings.EXPIRY_ALERT_DAYS),
            "whatsapp_number": "",
            "phone_number": "",
            "optional_number": ""
        }
        for key, value in defaults.items():
            existing = self.repo.db.query(Setting).filter(Setting.key == key).first()
            if not existing:
                self.repo.create({"key": key, "value": value, "group": self._get_group(key)})

    def _get_group(self, key: str) -> str:
        mapping = {
            "mode": "general",
            "expiry_alert_days": "inventory",
            "whatsapp_number": "contact",
            "phone_number": "contact",
            "optional_number": "contact"
        }
        return mapping.get(key, "general")

    def get_all(self) -> Dict[str, str]:
        settings = self.repo.db.query(Setting).all()
        return {s.key: s.value for s in settings}

    def get_mode(self) -> str:
        setting = self.repo.db.query(Setting).filter(Setting.key == "mode").first()
        return setting.value if setting else "simple"

    def update_settings(self, settings_list: List[SettingItem], user_id: int):
        for item in settings_list:
            # Prevent updating shop name/address or security keys via this endpoint
            if item.key in ["shop_name", "shop_address"] or item.key.startswith("FBR_"):
                continue
            setting = self.repo.db.query(Setting).filter(Setting.key == item.key).first()
            if setting:
                setting.value = item.value
                setting.updated_by = user_id
            else:
                # create new
                self.repo.create({
                    "key": item.key,
                    "value": item.value,
                    "group": item.group or self._get_group(item.key),
                    "created_by": user_id
                })
        self.repo.db.commit()

    def get_shop_info(self) -> dict:
        return {
            "shop_name": app_settings.SHOP_NAME,
            "shop_address": app_settings.SHOP_ADDRESS
        }