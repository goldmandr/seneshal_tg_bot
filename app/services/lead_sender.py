"""
Lead sender service - sends lead notifications to manager.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from aiogram import Bot

from app.config import settings
from app.content import content

logger = logging.getLogger(__name__)


@dataclass
class Lead:
    """Lead data structure."""
    user_id: int
    username: Optional[str]
    name: str
    phone: str
    date: str
    comment: str
    role: str
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class LeadSender:
    """Sends lead notifications to manager chat."""
    
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.manager_chat_id = settings.manager_chat_id
    
    async def send_lead(self, lead: Lead) -> bool:
        """
        Send lead notification to manager.
        
        Returns True if successful, False otherwise.
        """
        try:
            message_template = content.get("lead_notification", "template")
            
            message = message_template.format(
                name=lead.name,
                phone=lead.phone,
                date=lead.date or "Не указана",
                comment=lead.comment or "Не указан",
                role=lead.role,
                user_id=lead.user_id,
                username=lead.username or "не указан",
                timestamp=lead.timestamp.strftime("%d.%m.%Y %H:%M:%S")
            )
            
            await self.bot.send_message(
                chat_id=self.manager_chat_id,
                text=message
            )
            
            logger.info(f"Lead sent to manager for user {lead.user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send lead to manager: {e}")
            return False

