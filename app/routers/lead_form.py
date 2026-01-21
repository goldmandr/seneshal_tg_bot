"""
Lead form handlers.
Handles the lead collection form with validation and confirmation.
NOTE: This form is ONLY for brides (невесты). Organizers use direct links.
"""

import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from app.config import settings
from app.content import content
from app.states import LeadForm, EditForm
from app.services.anti_spam import anti_spam
from app.services.validators import validate_phone, validate_name
from app.services.lead_sender import Lead, LeadSender
from app.storage import get_storage
from app.bot import bot

router = Router(name="lead_form")
logger = logging.getLogger(__name__)


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Get keyboard with cancel button."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=content.get("lead_form", "enter_name", "cancel_button", default="❌ Отмена"),
                callback_data="cancel_lead_form"
            )]
        ]
    )


def get_back_cancel_keyboard() -> InlineKeyboardMarkup:
    """Get keyboard with back and cancel buttons."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_phone", "back_button", default="🔙 Назад"),
                    callback_data="lead_form_back"
                ),
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_phone", "cancel_button", default="❌ Отмена"),
                    callback_data="cancel_lead_form"
                )
            ]
        ]
    )


def get_date_keyboard() -> InlineKeyboardMarkup:
    """Get keyboard for date input with skip option."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=content.get("lead_form", "enter_date", "skip_button", default="⏭️ Пропустить"),
                callback_data="skip_date"
            )],
            [
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_date", "back_button", default="🔙 Назад"),
                    callback_data="lead_form_back"
                ),
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_date", "cancel_button", default="❌ Отмена"),
                    callback_data="cancel_lead_form"
                )
            ]
        ]
    )


def get_comment_keyboard() -> InlineKeyboardMarkup:
    """Get keyboard for comment input with skip option."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=content.get("lead_form", "enter_comment", "skip_button", default="⏭️ Пропустить"),
                callback_data="skip_comment"
            )],
            [
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_comment", "back_button", default="🔙 Назад"),
                    callback_data="lead_form_back"
                ),
                InlineKeyboardButton(
                    text=content.get("lead_form", "enter_comment", "cancel_button", default="❌ Отмена"),
                    callback_data="cancel_lead_form"
                )
            ]
        ]
    )


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """Get confirmation keyboard."""
    buttons = content.get("lead_form", "confirm", "buttons", default={})
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=buttons.get("submit", "✅ Отправить данные менеджеру"),
                callback_data="submit_lead"
            )],
            [InlineKeyboardButton(
                text=buttons.get("edit", "✏️ Изменить"),
                callback_data="edit_lead"
            )],
            [InlineKeyboardButton(
                text=buttons.get("cancel", "❌ Отмена"),
                callback_data="cancel_lead_form"
            )]
        ]
    )


def get_edit_keyboard() -> InlineKeyboardMarkup:
    """Get edit menu keyboard."""
    buttons = content.get("lead_form", "edit_menu", "buttons", default={})
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=buttons.get("name", "👤 Имя"), callback_data="edit_name")],
            [InlineKeyboardButton(text=buttons.get("phone", "📞 Телефон"), callback_data="edit_phone")],
            [InlineKeyboardButton(text=buttons.get("date", "📅 Дату"), callback_data="edit_date")],
            [InlineKeyboardButton(text=buttons.get("comment", "💬 Комментарий"), callback_data="edit_comment")],
            [InlineKeyboardButton(text=buttons.get("back", "🔙 Назад"), callback_data="back_to_confirm")]
        ]
    )


async def show_confirmation(message: Message, state: FSMContext) -> None:
    """Show confirmation screen with entered data."""
    data = await state.get_data()
    
    text_template = content.get("lead_form", "confirm", "text", default="")
    text = text_template.format(
        name=data.get("name", "—"),
        phone=data.get("phone", "—"),
        date=data.get("date", "Не указана"),
        comment=data.get("comment", "Не указан")
    )
    
    await message.answer(text=text, reply_markup=get_confirm_keyboard())
    await state.set_state(LeadForm.confirm_data)


# ==================== START FORM ====================

@router.callback_query(F.data == "start_lead_form")
async def start_lead_form(callback: CallbackQuery, state: FSMContext) -> None:
    """Start the lead form - check anti-spam first."""
    user_id = callback.from_user.id
    
    # Check anti-spam
    if not anti_spam.can_submit(user_id):
        minutes = anti_spam.get_remaining_minutes(user_id)
        text = content.get("lead_form", "anti_spam", "text", default="").format(minutes=minutes)
        
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(
                    text=content.get("lead_form", "anti_spam", "button", default="💬 Написать менеджеру"),
                    url=settings.manager_telegram_url
                )]
            ]
        )
        
        await callback.answer("Подождите перед следующей заявкой", show_alert=True)
        await callback.message.answer(text=text, reply_markup=keyboard)
        return
    
    await callback.answer()
    
    # Start form - ask for name
    text = content.get("lead_form", "enter_name", "text", default="")
    await callback.message.answer(text=text, reply_markup=get_cancel_keyboard())
    await state.set_state(LeadForm.enter_name)


# ==================== NAME INPUT ====================

@router.message(LeadForm.enter_name)
async def process_name(message: Message, state: FSMContext) -> None:
    """Process name input."""
    is_valid, result = validate_name(message.text)
    
    if not is_valid:
        await message.answer(f"⚠️ {result}\n\nПожалуйста, введите корректное имя:")
        return
    
    await state.update_data(name=result)
    
    # Ask for phone
    text = content.get("lead_form", "enter_phone", "text", default="")
    await message.answer(text=text, reply_markup=get_back_cancel_keyboard())
    await state.set_state(LeadForm.enter_phone)


# ==================== PHONE INPUT ====================

@router.message(LeadForm.enter_phone)
async def process_phone(message: Message, state: FSMContext) -> None:
    """Process phone input."""
    is_valid, result = validate_phone(message.text)
    
    if not is_valid:
        error_text = content.get("lead_form", "enter_phone", "error", default="")
        await message.answer(text=error_text, reply_markup=get_back_cancel_keyboard())
        return
    
    await state.update_data(phone=result)
    
    # Ask for date
    text = content.get("lead_form", "enter_date", "text", default="")
    await message.answer(text=text, reply_markup=get_date_keyboard())
    await state.set_state(LeadForm.enter_date)


# ==================== DATE INPUT ====================

@router.message(LeadForm.enter_date)
async def process_date(message: Message, state: FSMContext) -> None:
    """Process date input."""
    await state.update_data(date=message.text.strip())
    
    # Ask for comment
    text = content.get("lead_form", "enter_comment", "text", default="")
    await message.answer(text=text, reply_markup=get_comment_keyboard())
    await state.set_state(LeadForm.enter_comment)


@router.callback_query(F.data == "skip_date")
async def skip_date(callback: CallbackQuery, state: FSMContext) -> None:
    """Skip date input."""
    await callback.answer()
    await state.update_data(date="Не определена")
    
    # Ask for comment
    text = content.get("lead_form", "enter_comment", "text", default="")
    await callback.message.answer(text=text, reply_markup=get_comment_keyboard())
    await state.set_state(LeadForm.enter_comment)


# ==================== COMMENT INPUT ====================

@router.message(LeadForm.enter_comment)
async def process_comment(message: Message, state: FSMContext) -> None:
    """Process comment input."""
    await state.update_data(comment=message.text.strip())
    
    # Show confirmation
    await show_confirmation(message, state)


@router.callback_query(F.data == "skip_comment")
async def skip_comment(callback: CallbackQuery, state: FSMContext) -> None:
    """Skip comment input."""
    await callback.answer()
    await state.update_data(comment="")
    
    # Show confirmation
    await show_confirmation(callback.message, state)


# ==================== NAVIGATION ====================

@router.callback_query(F.data == "lead_form_back")
async def handle_back(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle back button in form."""
    current_state = await state.get_state()
    await callback.answer()
    
    if current_state == LeadForm.enter_phone.state:
        # Go back to name
        text = content.get("lead_form", "enter_name", "text", default="")
        await callback.message.answer(text=text, reply_markup=get_cancel_keyboard())
        await state.set_state(LeadForm.enter_name)
        
    elif current_state == LeadForm.enter_date.state:
        # Go back to phone
        text = content.get("lead_form", "enter_phone", "text", default="")
        await callback.message.answer(text=text, reply_markup=get_back_cancel_keyboard())
        await state.set_state(LeadForm.enter_phone)
        
    elif current_state == LeadForm.enter_comment.state:
        # Go back to date
        text = content.get("lead_form", "enter_date", "text", default="")
        await callback.message.answer(text=text, reply_markup=get_date_keyboard())
        await state.set_state(LeadForm.enter_date)


@router.callback_query(F.data == "cancel_lead_form")
async def cancel_form(callback: CallbackQuery, state: FSMContext) -> None:
    """Cancel the lead form."""
    await callback.answer()
    
    text = content.get("lead_form", "cancelled", "text", default="")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=content.get("lead_form", "cancelled", "button", default="🏠 В главное меню"),
                callback_data="back_to_role"
            )]
        ]
    )
    
    await callback.message.answer(text=text, reply_markup=keyboard)
    await state.clear()


# ==================== EDIT FLOW ====================

@router.callback_query(F.data == "edit_lead")
async def start_edit(callback: CallbackQuery, state: FSMContext) -> None:
    """Start edit flow."""
    await callback.answer()
    
    text = content.get("lead_form", "edit_menu", "text", default="")
    await callback.message.answer(text=text, reply_markup=get_edit_keyboard())
    await state.set_state(EditForm.choose_field)


@router.callback_query(F.data == "back_to_confirm")
async def back_to_confirm(callback: CallbackQuery, state: FSMContext) -> None:
    """Go back to confirmation."""
    await callback.answer()
    await show_confirmation(callback.message, state)


@router.callback_query(F.data == "edit_name")
async def edit_name(callback: CallbackQuery, state: FSMContext) -> None:
    """Edit name field."""
    await callback.answer()
    await callback.message.answer("Введите новое *имя*:")
    await state.set_state(EditForm.edit_name)


@router.message(EditForm.edit_name)
async def process_edit_name(message: Message, state: FSMContext) -> None:
    """Process edited name."""
    is_valid, result = validate_name(message.text)
    if not is_valid:
        await message.answer(f"⚠️ {result}\n\nПожалуйста, введите корректное имя:")
        return
    
    await state.update_data(name=result)
    await show_confirmation(message, state)


@router.callback_query(F.data == "edit_phone")
async def edit_phone(callback: CallbackQuery, state: FSMContext) -> None:
    """Edit phone field."""
    await callback.answer()
    await callback.message.answer("Введите новый *номер телефона*:")
    await state.set_state(EditForm.edit_phone)


@router.message(EditForm.edit_phone)
async def process_edit_phone(message: Message, state: FSMContext) -> None:
    """Process edited phone."""
    is_valid, result = validate_phone(message.text)
    if not is_valid:
        error_text = content.get("lead_form", "enter_phone", "error", default="")
        await message.answer(text=error_text)
        return
    
    await state.update_data(phone=result)
    await show_confirmation(message, state)


@router.callback_query(F.data == "edit_date")
async def edit_date(callback: CallbackQuery, state: FSMContext) -> None:
    """Edit date field."""
    await callback.answer()
    await callback.message.answer("Введите новую *дату свадьбы*:")
    await state.set_state(EditForm.edit_date)


@router.message(EditForm.edit_date)
async def process_edit_date(message: Message, state: FSMContext) -> None:
    """Process edited date."""
    await state.update_data(date=message.text.strip())
    await show_confirmation(message, state)


@router.callback_query(F.data == "edit_comment")
async def edit_comment(callback: CallbackQuery, state: FSMContext) -> None:
    """Edit comment field."""
    await callback.answer()
    await callback.message.answer("Введите новый *комментарий*:")
    await state.set_state(EditForm.edit_comment)


@router.message(EditForm.edit_comment)
async def process_edit_comment(message: Message, state: FSMContext) -> None:
    """Process edited comment."""
    await state.update_data(comment=message.text.strip())
    await show_confirmation(message, state)


# ==================== SUBMIT ====================

@router.callback_query(F.data == "submit_lead")
async def submit_lead(callback: CallbackQuery, state: FSMContext) -> None:
    """Submit the lead."""
    user = callback.from_user
    data = await state.get_data()
    
    await callback.answer("Отправляем заявку...")
    
    # Create lead object (role is always "Невеста" for form submissions)
    lead = Lead(
        user_id=user.id,
        username=user.username,
        name=data.get("name", ""),
        phone=data.get("phone", ""),
        date=data.get("date", ""),
        comment=data.get("comment", ""),
        role="Невеста"  # Form is only for brides
    )
    
    # Send to manager
    sender = LeadSender(bot)
    success = await sender.send_lead(lead)
    
    if success:
        # Record submission for anti-spam
        anti_spam.record_submission(user.id)
        
        # Save to storage (in prod mode)
        storage = get_storage()
        await storage.init()
        await storage.save_lead(lead)
        await storage.record_submission(user.id)
        
        # Show success message
        text = content.get("lead_form", "success", "text", default="")
        buttons_config = content.get("lead_form", "success", "buttons", default=[])
        
        keyboard_rows = []
        for btn in buttons_config:
            url = btn.get("url")
            callback_data = btn.get("callback")
            url_env = btn.get("url_env")
            
            if url_env == "MANAGER_TELEGRAM_URL":
                url = settings.manager_telegram_url
            
            if url:
                keyboard_rows.append([
                    InlineKeyboardButton(text=btn["text"], url=url)
                ])
            elif callback_data:
                keyboard_rows.append([
                    InlineKeyboardButton(text=btn["text"], callback_data=callback_data)
                ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
        await callback.message.answer(text=text, reply_markup=keyboard)
        
        logger.info(f"Lead submitted successfully for user {user.id}")
    else:
        # Show error
        error_text = content.get("errors", "generic", default="")
        await callback.message.answer(text=error_text)
        logger.error(f"Failed to submit lead for user {user.id}")
    
    await state.clear()
