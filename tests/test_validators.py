"""Tests for input validators."""

import pytest
from app.services.validators import validate_phone, validate_name


class TestPhoneValidation:
    """Test cases for phone number validation."""
    
    def test_valid_phone_with_plus(self):
        """Test valid phone with + prefix."""
        valid, result = validate_phone("+79001234567")
        assert valid is True
        assert result == "+79001234567"
    
    def test_valid_phone_with_8(self):
        """Test valid Russian phone starting with 8."""
        valid, result = validate_phone("89001234567")
        assert valid is True
        assert result == "+79001234567"  # Normalized
    
    def test_valid_phone_with_7(self):
        """Test valid phone starting with 7."""
        valid, result = validate_phone("79001234567")
        assert valid is True
        assert result == "+79001234567"
    
    def test_valid_phone_with_spaces(self):
        """Test phone with spaces."""
        valid, result = validate_phone("+7 900 123 45 67")
        assert valid is True
        assert result == "+79001234567"
    
    def test_valid_phone_with_dashes(self):
        """Test phone with dashes."""
        valid, result = validate_phone("+7-900-123-45-67")
        assert valid is True
        assert result == "+79001234567"
    
    def test_valid_phone_with_parentheses(self):
        """Test phone with parentheses."""
        valid, result = validate_phone("+7(900)1234567")
        assert valid is True
        assert result == "+79001234567"
    
    def test_invalid_phone_too_short(self):
        """Test phone that's too short."""
        valid, result = validate_phone("123456789")  # 9 digits
        assert valid is False
        assert "10 цифр" in result.lower()
    
    def test_invalid_phone_too_long(self):
        """Test phone that's too long."""
        valid, result = validate_phone("+7900123456789012345")  # 20 digits
        assert valid is False
        assert "длинный" in result.lower()
    
    def test_valid_international_phone(self):
        """Test valid international phone."""
        valid, result = validate_phone("+14155551234")  # US number
        assert valid is True
        assert result == "+14155551234"
    
    def test_valid_phone_minimum_10_digits(self):
        """Test phone with exactly 10 digits."""
        valid, result = validate_phone("9001234567")
        assert valid is True


class TestNameValidation:
    """Test cases for name validation."""
    
    def test_valid_simple_name(self):
        """Test simple valid name."""
        valid, result = validate_name("Анна")
        assert valid is True
        assert result == "Анна"
    
    def test_valid_full_name(self):
        """Test full name with spaces."""
        valid, result = validate_name("Анна Иванова")
        assert valid is True
        assert result == "Анна Иванова"
    
    def test_valid_name_with_hyphen(self):
        """Test name with hyphen."""
        valid, result = validate_name("Анна-Мария")
        assert valid is True
        assert result == "Анна-Мария"
    
    def test_valid_name_stripped(self):
        """Test that name is stripped of whitespace."""
        valid, result = validate_name("  Анна  ")
        assert valid is True
        assert result == "Анна"
    
    def test_invalid_name_too_short(self):
        """Test name that's too short."""
        valid, result = validate_name("A")
        assert valid is False
        assert "короткое" in result.lower()
    
    def test_invalid_name_empty(self):
        """Test empty name."""
        valid, result = validate_name("")
        assert valid is False
    
    def test_invalid_name_with_brackets(self):
        """Test name with forbidden characters."""
        valid, result = validate_name("Anna<script>")
        assert valid is False
        assert "недопустимые" in result.lower()
    
    def test_valid_name_with_apostrophe(self):
        """Test name with apostrophe."""
        valid, result = validate_name("O'Connor")
        assert valid is True
        assert result == "O'Connor"

