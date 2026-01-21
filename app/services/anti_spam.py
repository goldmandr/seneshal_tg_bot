"""
Anti-spam service to prevent frequent lead submissions.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Optional

from app.config import settings

logger = logging.getLogger(__name__)


class AntiSpamService:
    """
    Manages rate limiting for lead submissions.
    Uses in-memory storage for MVP mode, can be extended to use DB in prod.
    """
    
    def __init__(self) -> None:
        # user_id -> last submission time
        self._submissions: Dict[int, datetime] = {}
        self._interval = timedelta(seconds=settings.anti_spam_interval_seconds)
    
    def can_submit(self, user_id: int) -> bool:
        """Check if user can submit a new lead."""
        last_submission = self._submissions.get(user_id)
        if last_submission is None:
            return True
        return datetime.now() - last_submission >= self._interval
    
    def get_remaining_seconds(self, user_id: int) -> int:
        """Get remaining seconds until user can submit again."""
        last_submission = self._submissions.get(user_id)
        if last_submission is None:
            return 0
        
        elapsed = datetime.now() - last_submission
        remaining = self._interval - elapsed
        
        if remaining.total_seconds() <= 0:
            return 0
        return int(remaining.total_seconds())
    
    def get_remaining_minutes(self, user_id: int) -> int:
        """Get remaining minutes (rounded up) until user can submit again."""
        seconds = self.get_remaining_seconds(user_id)
        return (seconds + 59) // 60  # Round up
    
    def record_submission(self, user_id: int) -> None:
        """Record a new submission for the user."""
        self._submissions[user_id] = datetime.now()
        logger.info(f"Recorded submission for user {user_id}")
    
    def clear_user(self, user_id: int) -> None:
        """Clear submission record for a user (for testing/admin)."""
        self._submissions.pop(user_id, None)


# Singleton instance
anti_spam = AntiSpamService()

