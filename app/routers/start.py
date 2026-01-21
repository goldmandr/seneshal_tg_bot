"""
Start command handler - entry point for the bot.
Sends welcome messages sequence according to TZ.
"""

import logging
from pathlib import Path

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from app.config import settings
from app.content import content
from app.states import RoleSelection

router = Router(name="start")
logger = logging.getLogger(__name__)

ASSETS_PATH = Path(__file__).parent.parent.parent / "assets"


def resolve_url(btn_config: dict) -> str:
    """Resolve URL from button config."""
    url = btn_config.get("url")
    if url:
        return url
    
    url_env = btn_config.get("url_env")
    if url_env:
        if url_env == "PRESENTATION_URL":
            return settings.presentation_url
        elif url_env == "MANAGER_TELEGRAM_URL":
            return settings.manager_telegram_url
        elif url_env == "LOYALTY_PROGRAM_URL":
            return settings.loyalty_program_url
        elif url_env == "CALENDAR_URL":
            return settings.calendar_url
        else:
            return getattr(settings, url_env.lower(), "")
    
    return ""


async def send_welcome_message_1(message: Message) -> None:
    """
    Сообщение 1: Видео + текст о Seneshal + кнопки.
    Кнопки: "Ознакомиться с условиями", "Узнать подробности через менеджера"
    """
    msg_config = content.get("welcome", "message_1")
    text = msg_config.get("text", "")
    buttons_config = msg_config.get("buttons", [])
    
    # Build keyboard
    keyboard_rows = []
    for btn in buttons_config:
        url = resolve_url(btn)
        if url:
            keyboard_rows.append([
                InlineKeyboardButton(text=btn["text"], url=url)
            ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    # Try to send with video
    video_path = ASSETS_PATH / msg_config.get("media_file", "welcome_video.mp4")
    
    if video_path.exists():
        try:
            video = FSInputFile(video_path)
            await message.answer_video(
                video=video,
                caption=text,
                reply_markup=keyboard
            )
            return
        except Exception as e:
            logger.warning(f"Failed to send video: {e}")
    
    # Fallback: send text only
    fallback_text = text + "\n\n" + content.get("errors", "media_not_found", default="")
    await message.answer(text=fallback_text, reply_markup=keyboard)


async def send_welcome_message_2(message: Message) -> None:
    """
    Сообщение 2: Фото + текст о программе лояльности.
    Кнопка: "Программа лояльности для молодожёнов"
    """
    msg_config = content.get("welcome", "message_2")
    text = msg_config.get("text", "")
    buttons_config = msg_config.get("buttons", [])
    
    # Build keyboard
    keyboard_rows = []
    for btn in buttons_config:
        url = resolve_url(btn)
        if url:
            keyboard_rows.append([
                InlineKeyboardButton(text=btn["text"], url=url)
            ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    # Try to send with photo
    photo_path = ASSETS_PATH / msg_config.get("media_file", "loyalty_photo.jpg")
    
    if photo_path.exists():
        try:
            photo = FSInputFile(photo_path)
            await message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=keyboard
            )
            return
        except Exception as e:
            logger.warning(f"Failed to send photo: {e}")
    
    # Fallback: send text only
    fallback_text = text + "\n\n" + content.get("errors", "media_not_found", default="")
    await message.answer(text=fallback_text, reply_markup=keyboard)


async def send_role_selection(message: Message, state: FSMContext) -> None:
    """
    Сообщение 3: Выбор роли (Невеста / Организатор).
    """
    role_config = content.get("role_selection")
    text = role_config.get("question", "")
    buttons = role_config.get("buttons", {})
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=buttons.get("bride", "👰 Невесты"),
                callback_data="role_bride"
            )],
            [InlineKeyboardButton(
                text=buttons.get("organizer", "🤵 Организатора"),
                callback_data="role_organizer"
            )]
        ]
    )
    
    await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(RoleSelection.waiting_for_role)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """
    Handle /start command.
    Sends welcome sequence and asks for role.
    """
    logger.info(f"User {message.from_user.id} started the bot")
    
    # Clear any existing state
    await state.clear()
    
    # Send welcome sequence (messages 1, 2, 3)
    await send_welcome_message_1(message)
    await send_welcome_message_2(message)
    await send_role_selection(message, state)
