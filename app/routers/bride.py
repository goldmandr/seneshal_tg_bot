"""
Bride flow handlers.
Handles the wedding bride user journey according to TZ.
Flow: организатор вопрос → календарь → приглашение на просмотр
"""

import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from app.config import settings
from app.content import content
from app.states import BrideFlow

router = Router(name="bride")
logger = logging.getLogger(__name__)


async def show_bride_organizer_question(message: Message, state: FSMContext) -> None:
    """
    Показать вопрос: Есть ли свадебный организатор?
    Варианты: "Помощь с выбором" (ссылка) и "Есть организатор" (callback)
    """
    bride_config = content.get("bride")
    text = bride_config.get("has_organizer_question", "")
    options = bride_config.get("has_organizer_options", [])
    
    keyboard_rows = []
    for opt in options:
        url_env = opt.get("url_env")
        callback = opt.get("callback")
        
        if url_env:
            # Кнопка со ссылкой (Помощь с выбором)
            url = getattr(settings, url_env.lower(), "") or settings.manager_telegram_url
            keyboard_rows.append([
                InlineKeyboardButton(text=opt["text"], url=url)
            ])
        elif callback:
            # Кнопка с callback (Есть организатор)
            keyboard_rows.append([
                InlineKeyboardButton(text=opt["text"], callback_data=callback)
            ])
    
    # Добавляем кнопку "Назад"
    keyboard_rows.append([
        InlineKeyboardButton(text="🔙 Назад к выбору роли", callback_data="back_to_role")
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(BrideFlow.has_organizer)


async def show_calendar_message(message: Message, state: FSMContext) -> None:
    """
    Сообщение 4: Календарь свободных дат.
    """
    calendar_config = content.get("bride", "calendar_message")
    text = calendar_config.get("text", "")
    buttons_config = calendar_config.get("buttons", [])
    
    keyboard_rows = []
    for btn in buttons_config:
        url_env = btn.get("url_env")
        if url_env:
            if url_env == "CALENDAR_URL":
                url = settings.calendar_url
            elif url_env == "MANAGER_TELEGRAM_URL":
                url = settings.manager_telegram_url
            else:
                url = getattr(settings, url_env.lower(), "")
            
            keyboard_rows.append([
                InlineKeyboardButton(text=btn["text"], url=url)
            ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    await message.answer(text=text, reply_markup=keyboard)


async def show_viewing_invitation(message: Message, state: FSMContext) -> None:
    """
    Сообщение 5: Приглашение на просмотр.
    """
    viewing_config = content.get("bride", "viewing_invitation")
    text = viewing_config.get("text", "")
    buttons_config = viewing_config.get("buttons", [])
    
    keyboard_rows = []
    for btn in buttons_config:
        url = btn.get("url")
        callback = btn.get("callback")
        url_env = btn.get("url_env")
        
        if url_env:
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
    await state.set_state(BrideFlow.main_menu)


@router.callback_query(F.data == "bride_has_organizer")
async def handle_has_organizer(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Обработка ответа "Есть организатор агентства".
    Показываем сообщение 4 (календарь) и сообщение 5 (приглашение на просмотр).
    """
    logger.info(f"User {callback.from_user.id} confirmed having organizer")
    
    await callback.answer()
    
    # Сохраняем в состояние
    await state.update_data(has_organizer="yes")
    
    # Показываем сообщение 4: календарь
    await show_calendar_message(callback.message, state)
    
    # Показываем сообщение 5: приглашение на просмотр
    await show_viewing_invitation(callback.message, state)


@router.callback_query(F.data == "back_to_bride_menu")
async def handle_back_to_bride_menu(callback: CallbackQuery, state: FSMContext) -> None:
    """Вернуться к приглашению на просмотр."""
    await callback.answer()
    await show_viewing_invitation(callback.message, state)
