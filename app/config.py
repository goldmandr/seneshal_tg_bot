"""
Application configuration using pydantic-settings.
Loads settings from environment variables.
"""

from enum import Enum
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppMode(str, Enum):
    MVP = "mvp"
    PROD = "prod"


class Settings(BaseSettings):
    """Main application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Bot settings
    bot_token: str = Field(..., description="Telegram Bot API Token")
    
    # Manager settings
    manager_chat_id: int = Field(..., description="Chat ID to send leads to")
    manager_telegram_url: str = Field(
        default="https://t.me/seneshal_manager",
        description="Manager's Telegram URL"
    )
    
    # External links
    calendar_url: str = Field(
        default="https://docs.google.com/spreadsheets/d/10aFbWxx8BOXYc-CsRKNAAFcgTqqk5JCXEiBohz7jqTs/edit?usp=sharing",
        description="Google Sheets calendar URL"
    )
    loyalty_program_url: str = Field(
        default="https://drive.google.com/file/d/example",
        description="Loyalty program file URL"
    )
    presentation_url: str = Field(
        default="https://drive.google.com/file/d/example",
        description="Presentation/conditions PDF URL"
    )
    
    # Mode
    mode: AppMode = Field(default=AppMode.MVP, description="Application mode")
    
    # PostgreSQL settings (for prod mode)
    postgres_host: str = Field(default="postgres")
    postgres_port: int = Field(default=5432)
    postgres_user: str = Field(default="seneshal")
    postgres_password: str = Field(default="")
    postgres_db: str = Field(default="seneshal_bot")
    
    # Anti-spam
    anti_spam_interval_seconds: int = Field(
        default=300,
        description="Minimum interval between lead submissions (seconds)"
    )
    
    # Logging
    log_level: str = Field(default="INFO")
    
    @property
    def postgres_dsn(self) -> str:
        """Get PostgreSQL connection string."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    @property
    def is_prod(self) -> bool:
        """Check if running in production mode."""
        return self.mode == AppMode.PROD


# Global settings instance
settings = Settings()

