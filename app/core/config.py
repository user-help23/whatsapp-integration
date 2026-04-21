from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "WhatsApp Notification Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./whatsapp_notifications.db"

    # Twilio
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None

    # Meta WhatsApp
    META_BUSINESS_PHONE_ID: Optional[str] = None
    META_ACCESS_TOKEN: Optional[str] = None
    META_API_VERSION: str = "v17.0"
    META_WEBHOOK_VERIFY_TOKEN: Optional[str] = None

    # Default provider
    DEFAULT_PROVIDER: str = "meta"  # or "twilio"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
