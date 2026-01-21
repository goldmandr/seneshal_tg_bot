"""
FSM States for the bot dialogs.
Implements all conversation states as a finite state machine.
"""

from aiogram.fsm.state import State, StatesGroup


class RoleSelection(StatesGroup):
    """State for role selection (Bride/Organizer)."""
    waiting_for_role = State()


class BrideFlow(StatesGroup):
    """States for the Bride flow."""
    has_organizer = State()  # Question about having a wedding organizer
    main_menu = State()  # Main menu with options


class OrganizerFlow(StatesGroup):
    """States for the Organizer flow."""
    main_menu = State()  # Main menu with options


class LeadForm(StatesGroup):
    """States for lead form submission."""
    enter_name = State()
    enter_phone = State()
    enter_date = State()
    enter_comment = State()
    confirm_data = State()


class EditForm(StatesGroup):
    """States for editing form data."""
    choose_field = State()
    edit_name = State()
    edit_phone = State()
    edit_date = State()
    edit_comment = State()

