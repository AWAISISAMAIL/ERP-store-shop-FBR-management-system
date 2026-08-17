from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SHOP_NAME: str = "My Shop"
    SHOP_ADDRESS: str = "Address"
    MASTER_KEY: str
    SECRET_KEY: str
    DATABASE_URL: str = "sqlite:///./shop.db"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    FBR_API_URL: str = ""
    FBR_API_KEY: str = ""
    FBR_SECRET_KEY: str = ""
    EXPIRY_ALERT_DAYS: int = 3

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()