"""
Organizer flow handlers.
Handles the wedding organizer user journey.
According to TZ: all buttons are links (no forms for organizers).
"""

import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from app.config import settings
from app.content import content
from app.states import OrganizerFlow

router = Router(name="organizer")
logger = logging.getLogger(__name__)


async def show_organizer_menu(message: Message, state: FSMContext) -> None:
    """
    Показать меню организатора.
    Все кнопки - ссылки (условия, календарь, записаться на просмотр = ссылка на менеджера).
    """
    menu_config = content.get("organizer", "main_menu")
    text = menu_config.get("text", "")
    buttons_config = menu_config.get("buttons", [])
    
    keyboard_rows = []
    for btn in buttons_config:
        url = btn.get("url")
        callback = btn.get("callback")
        url_env = btn.get("url_env")
        
        if url_env:
            if url_env == "CALENDAR_URL":
                url = settings.calendar_url
            elif url_env == "MANAGER_TELEGRAM_URL":
                url = settings.manager_telegram_url
            else:
                url = getattr(settings, url_env.lower(), "")
        
        if url:
            keyboard_rows.append([
                InlineKeyboardButton(text=btn["text"], url=url)
            ])
        elif callback:
            keyboard_rows.append([
                InlineKeyboardButton(text=btn["text"], callback_data=callback)
            ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(OrganizerFlow.main_menu)


@router.callback_query(F.data == "back_to_organizer_menu")
async def handle_back_to_organizer_menu(callback: CallbackQuery, state: FSMContext) -> None:
    """Вернуться в меню организатора."""
    await callback.answer()
    await show_organizer_menu(callback.message, state)
