from pydantic import BaseModel
from typing import List, Optional

class SettingItem(BaseModel):
    key: str
    value: str
    group: Optional[str] = None

class SettingsUpdate(BaseModel):
    settings: List[SettingItem]   # multiple keys update karne ke liye

class SettingsGroupOut(BaseModel):
    group: str
    items: List[SettingItem]

class ShopInfo(BaseModel):
    shop_name: str
    shop_address: str

class SettingsFullOut(BaseModel):
    shop: ShopInfo
    mode: str
    expiry_alert_days: int
    contact: dict
    groups: List[SettingsGroupOut]   # any other settings (future)