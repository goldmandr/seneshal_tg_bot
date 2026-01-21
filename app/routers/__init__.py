"""
Routers module - contains all bot command and callback handlers.
"""

from aiogram import Router

from app.routers.start import router as start_router
from app.routers.role import router as role_router
from app.routers.bride import router as bride_router
from app.routers.organizer import router as organizer_router
from app.routers.lead_form import router as lead_form_router


def setup_routers() -> Router:
    """
    Setup and combine all routers into main router.
    
    Returns configured main router.
    """
    main_router = Router()
    
    # Include all sub-routers
    main_router.include_router(start_router)
    main_router.include_router(role_router)
    main_router.include_router(bride_router)
    main_router.include_router(organizer_router)
    main_router.include_router(lead_form_router)
    
    return main_router

