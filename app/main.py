"""
Main entry point for the Seneshal Telegram Bot.
"""

import asyncio
import logging
import sys

from app.bot import bot, dp, setup_logging
from app.config import settings
from app.routers import setup_routers
from app.storage import get_storage


logger = logging.getLogger(__name__)


async def on_startup() -> None:
    """Startup hook - initialize resources."""
    logger.info("Starting Seneshal Bot...")
    logger.info(f"Mode: {settings.mode.value}")
    
    # Initialize storage
    storage = get_storage()
    await storage.init()
    
    # Get bot info
    bot_info = await bot.get_me()
    logger.info(f"Bot started: @{bot_info.username}")


async def on_shutdown() -> None:
    """Shutdown hook - cleanup resources."""
    logger.info("Shutting down Seneshal Bot...")
    
    # Close storage
    storage = get_storage()
    await storage.close()
    
    # Close bot session
    await bot.session.close()
    
    logger.info("Bot stopped")


async def main() -> None:
    """Main function to run the bot."""
    # Setup logging
    setup_logging()
    
    # Setup routers
    main_router = setup_routers()
    dp.include_router(main_router)
    
    # Register startup/shutdown hooks
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    try:
        # Start polling
        logger.info("Starting polling...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        raise
    finally:
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

