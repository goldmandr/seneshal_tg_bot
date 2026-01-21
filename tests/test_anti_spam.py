"""Tests for anti-spam service."""

import pytest
import time
from unittest.mock import patch

from app.services.anti_spam import AntiSpamService


class TestAntiSpamService:
    """Test cases for anti-spam functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = AntiSpamService()
        # Override interval for faster testing
        self.service._interval = __import__('datetime').timedelta(seconds=5)
    
    def test_first_submission_allowed(self):
        """Test that first submission is always allowed."""
        user_id = 12345
        assert self.service.can_submit(user_id) is True
    
    def test_immediate_resubmission_blocked(self):
        """Test that immediate resubmission is blocked."""
        user_id = 12345
        self.service.record_submission(user_id)
        assert self.service.can_submit(user_id) is False
    
    def test_submission_allowed_after_interval(self):
        """Test that submission is allowed after interval passes."""
        user_id = 12345
        
        # Set last submission to past
        from datetime import datetime, timedelta
        self.service._submissions[user_id] = datetime.now() - timedelta(seconds=10)
        
        assert self.service.can_submit(user_id) is True
    
    def test_get_remaining_seconds(self):
        """Test remaining seconds calculation."""
        user_id = 12345
        self.service.record_submission(user_id)
        
        remaining = self.service.get_remaining_seconds(user_id)
        
        # Should be close to 5 seconds (interval)
        assert 0 < remaining <= 5
    
    def test_get_remaining_seconds_no_submission(self):
        """Test remaining seconds for user without submissions."""
        user_id = 99999
        remaining = self.service.get_remaining_seconds(user_id)
        assert remaining == 0
    
    def test_get_remaining_minutes(self):
        """Test remaining minutes calculation (rounded up)."""
        user_id = 12345
        self.service.record_submission(user_id)
        
        minutes = self.service.get_remaining_minutes(user_id)
        
        # 5 seconds = 1 minute (rounded up)
        assert minutes == 1
    
    def test_clear_user(self):
        """Test clearing user submission record."""
        user_id = 12345
        self.service.record_submission(user_id)
        assert self.service.can_submit(user_id) is False
        
        self.service.clear_user(user_id)
        assert self.service.can_submit(user_id) is True
    
    def test_multiple_users_independent(self):
        """Test that different users have independent limits."""
        user1 = 11111
        user2 = 22222
        
        self.service.record_submission(user1)
        
        assert self.service.can_submit(user1) is False
        assert self.service.can_submit(user2) is True
    
    def test_record_updates_timestamp(self):
        """Test that recording updates the timestamp."""
        user_id = 12345
        
        from datetime import datetime, timedelta
        old_time = datetime.now() - timedelta(minutes=10)
        self.service._submissions[user_id] = old_time
        
        self.service.record_submission(user_id)
        
        new_time = self.service._submissions[user_id]
        assert new_time > old_time

