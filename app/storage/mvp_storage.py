"""
MVP Storage - minimal storage for development/testing.
Does not persist data, leads are only sent to manager.
"""

import logging
from typing import Dict, Optional

from app.services.lead_sender import Lead
from app.storage import BaseStorage

logger = logging.getLogger(__name__)


class MVPStorage(BaseStorage):
    """
    MVP mode storage - no persistence.
    Leads are sent to manager but not stored.
    Anti-spam data is kept in memory.
    """
    
    def __init__(self) -> None:
        # user_id -> last submission timestamp
        self._submissions: Dict[int, float] = {}
        logger.info("MVPStorage initialized (no persistence)")
    
    async def init(self) -> None:
        """No initialization needed for MVP."""
        logger.info("MVPStorage ready")
    
    async def close(self) -> None:
        """No cleanup needed for MVP."""
        logger.info("MVPStorage closed")
    
    async def save_lead(self, lead: Lead) -> Optional[int]:
        """
        In MVP mode, we don't actually save the lead to storage.
        The lead is sent to manager via LeadSender.
        
        Returns a fake ID for consistency.
        """
        logger.info(f"MVP mode: Lead from user {lead.user_id} logged (not persisted)")
        # Return a fake ID
        return lead.user_id
    
    async def get_last_submission_time(self, user_id: int) -> Optional[float]:
        """Get last submission timestamp from memory."""
        return self._submissions.get(user_id)
    
    async def record_submission(self, user_id: int) -> None:
        """Record submission in memory."""
        import time
        self._submissions[user_id] = time.time()
        logger.debug(f"Recorded submission for user {user_id}")

