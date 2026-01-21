"""
Role selection handler.
Routes user to Bride or Organizer flow based on selection.
"""

import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from app.states import RoleSelection, BrideFlow, OrganizerFlow
from app.routers.bride import show_bride_organizer_question
from app.routers.organizer import show_organizer_menu

router = Router(name="role")
logger = logging.getLogger(__name__)


@router.callback_query(F.data == "role_bride")
async def handle_bride_role(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle Bride role selection."""
    logger.info(f"User {callback.from_user.id} selected Bride role")
    
    await callback.answer()
    
    # Save role to state
    await state.update_data(role="Невеста")
    
    # Show bride flow
    await show_bride_organizer_question(callback.message, state)


@router.callback_query(F.data == "role_organizer")
async def handle_organizer_role(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle Organizer role selection."""
    logger.info(f"User {callback.from_user.id} selected Organizer role")
    
    await callback.answer()
    
    # Save role to state
    await state.update_data(role="Организатор")
    
    # Show organizer menu
    await show_organizer_menu(callback.message, state)


@router.callback_query(F.data == "back_to_role")
async def handle_back_to_role(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle Back to role selection."""
    from app.routers.start import send_role_selection
    
    logger.info(f"User {callback.from_user.id} returned to role selection")
    
    await callback.answer()
    await state.clear()
    
    await send_role_selection(callback.message, state)

