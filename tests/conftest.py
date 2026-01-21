"""Pytest configuration and fixtures."""

import pytest
import os
import sys

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set test environment variables
os.environ.setdefault('BOT_TOKEN', 'test_token_123')
os.environ.setdefault('MANAGER_CHAT_ID', '123456789')
os.environ.setdefault('MODE', 'mvp')


@pytest.fixture
def sample_lead_data():
    """Sample lead data for testing."""
    return {
        'user_id': 12345,
        'username': 'test_user',
        'name': 'Анна Иванова',
        'phone': '+79001234567',
        'date': '15 июня 2025',
        'comment': 'Тестовый комментарий',
        'role': 'Невеста'
    }

