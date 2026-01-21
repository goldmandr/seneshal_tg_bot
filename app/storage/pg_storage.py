"""
PostgreSQL Storage for production mode.
Persists leads and anti-spam data to database.
"""

import logging
from datetime import datetime
from typing import Optional

import asyncpg

from app.config import settings
from app.services.lead_sender import Lead
from app.storage import BaseStorage

logger = logging.getLogger(__name__)

# SQL for creating tables
CREATE_TABLES_SQL = """
-- Leads table
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    username VARCHAR(255),
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    wedding_date VARCHAR(100),
    comment TEXT,
    role VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for querying by user
CREATE INDEX IF NOT EXISTS idx_leads_user_id ON leads(user_id);
CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at);

-- Anti-spam tracking table
CREATE TABLE IF NOT EXISTS user_submissions (
    user_id BIGINT PRIMARY KEY,
    last_submission_at TIMESTAMP WITH TIME ZONE NOT NULL
);
"""


class PostgresStorage(BaseStorage):
    """PostgreSQL storage implementation."""
    
    def __init__(self) -> None:
        self._pool: Optional[asyncpg.Pool] = None
    
    async def init(self) -> None:
        """Initialize database connection pool and create tables."""
        try:
            self._pool = await asyncpg.create_pool(
                host=settings.postgres_host,
                port=settings.postgres_port,
                user=settings.postgres_user,
                password=settings.postgres_password,
                database=settings.postgres_db,
                min_size=1,
                max_size=10
            )
            
            # Create tables
            async with self._pool.acquire() as conn:
                await conn.execute(CREATE_TABLES_SQL)
            
            logger.info("PostgresStorage initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize PostgresStorage: {e}")
            raise
    
    async def close(self) -> None:
        """Close database connection pool."""
        if self._pool:
            await self._pool.close()
            logger.info("PostgresStorage closed")
    
    async def save_lead(self, lead: Lead) -> Optional[int]:
        """Save lead to database."""
        if not self._pool:
            logger.error("Database pool not initialized")
            return None
        
        try:
            async with self._pool.acquire() as conn:
                lead_id = await conn.fetchval(
                    """
                    INSERT INTO leads (user_id, username, name, phone, wedding_date, comment, role)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    RETURNING id
                    """,
                    lead.user_id,
                    lead.username,
                    lead.name,
                    lead.phone,
                    lead.date,
                    lead.comment,
                    lead.role
                )
                logger.info(f"Lead {lead_id} saved for user {lead.user_id}")
                return lead_id
                
        except Exception as e:
            logger.error(f"Failed to save lead: {e}")
            return None
    
    async def get_last_submission_time(self, user_id: int) -> Optional[float]:
        """Get last submission timestamp from database."""
        if not self._pool:
            return None
        
        try:
            async with self._pool.acquire() as conn:
                result = await conn.fetchval(
                    """
                    SELECT EXTRACT(EPOCH FROM last_submission_at)
                    FROM user_submissions
                    WHERE user_id = $1
                    """,
                    user_id
                )
                return result
                
        except Exception as e:
            logger.error(f"Failed to get submission time: {e}")
            return None
    
    async def record_submission(self, user_id: int) -> None:
        """Record submission time in database."""
        if not self._pool:
            return
        
        try:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO user_submissions (user_id, last_submission_at)
                    VALUES ($1, NOW())
                    ON CONFLICT (user_id) 
                    DO UPDATE SET last_submission_at = NOW()
                    """,
                    user_id
                )
                logger.debug(f"Recorded submission for user {user_id}")
                
        except Exception as e:
            logger.error(f"Failed to record submission: {e}")

