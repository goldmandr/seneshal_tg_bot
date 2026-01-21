"""
Input validation utilities.
"""

import re
from typing import Tuple


def validate_phone(phone: str) -> Tuple[bool, str]:
    """
    Validate phone number.
    
    Returns:
        Tuple of (is_valid, normalized_phone or error_message)
    """
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Count digits only
    digits = re.sub(r'\D', '', cleaned)
    
    if len(digits) < 10:
        return False, "Номер должен содержать минимум 10 цифр"
    
    if len(digits) > 15:
        return False, "Слишком длинный номер"
    
    # Normalize Russian numbers
    if cleaned.startswith('8') and len(digits) == 11:
        cleaned = '+7' + digits[1:]
    elif cleaned.startswith('7') and len(digits) == 11:
        cleaned = '+' + cleaned
    elif not cleaned.startswith('+'):
        cleaned = '+' + cleaned
    
    return True, cleaned


def validate_name(name: str) -> Tuple[bool, str]:
    """
    Validate name input.
    
    Returns:
        Tuple of (is_valid, cleaned_name or error_message)
    """
    cleaned = name.strip()
    
    if len(cleaned) < 2:
        return False, "Имя слишком короткое"
    
    if len(cleaned) > 100:
        return False, "Имя слишком длинное"
    
    # Check for suspicious characters
    if re.search(r'[<>{}[\]\\]', cleaned):
        return False, "Имя содержит недопустимые символы"
    
    return True, cleaned

