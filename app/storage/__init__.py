"""
Storage module - provides abstraction for lead storage.
Supports both MVP (in-memory/no-op) and prod (PostgreSQL) modes.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.config import settings, AppMode
from app.services.lead_sender import Lead


class BaseStorage(ABC):
    """Abstract base class for lead storage."""
    
    @abstractmethod
    async def init(self) -> None:
        """Initialize storage (create tables, etc.)."""
        pass
    
    @abstractmethod
    async def close(self) -> None:
        """Close storage connections."""
        pass
    
    @abstractmethod
    async def save_lead(self, lead: Lead) -> Optional[int]:
        """
        Save a lead to storage.
        
        Returns lead ID if successful, None otherwise.
        """
        pass
    
    @abstractmethod
    async def get_last_submission_time(self, user_id: int) -> Optional[float]:
        """
        Get timestamp of user's last submission.
        
        Returns Unix timestamp or None if no submissions.
        """
        pass
    
    @abstractmethod
    async def record_submission(self, user_id: int) -> None:
        """Record submission time for anti-spam."""
        pass


def get_storage() -> BaseStorage:
    """
    Factory function to get appropriate storage based on mode.
    """
    if settings.mode == AppMode.PROD:
        from app.storage.pg_storage import PostgresStorage
        return PostgresStorage()
    else:
        from app.storage.mvp_storage import MVPStorage
        return MVPStorage()

