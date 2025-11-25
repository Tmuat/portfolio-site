"""
Tests for contact form validation.

Tests form field validation, custom validators, and error handling.
"""

import pytest
from flask import Flask

from app.forms import ContactForm


class TestContactFormValidation:
    """Test contact form field validation."""

    def test_valid_form_data(self, app: Flask, valid_form_data):
        """Test form validation with valid data."""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is True

    def test_missing_first_name(self, app: Flask, valid_form_data):
        """Test validation fails when first name is missing."""
        valid_form_data["first_name"] = ""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "first_name" in form.errors

    def test_first_name_too_short(self, app: Flask, valid_form_data):
        """Test validation fails when first name is too short."""
        valid_form_data["first_name"] = "J"
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "first_name" in form.errors

    def test_missing_last_name(self, app: Flask, valid_form_data):
        """Test validation fails when last name is missing."""
        valid_form_data["last_name"] = ""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "last_name" in form.errors

    def test_last_name_too_short(self, app: Flask, valid_form_data):
        """Test validation fails when last name is too short."""
        valid_form_data["last_name"] = "S"
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "last_name" in form.errors

    def test_missing_email(self, app: Flask, valid_form_data):
        """Test validation fails when email is missing."""
        valid_form_data["email"] = ""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "email" in form.errors

    def test_invalid_email_format(self, app: Flask, valid_form_data):
        """Test validation fails with invalid email format."""
        valid_form_data["email"] = "not-an-email"
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "email" in form.errors

    def test_missing_phone(self, app: Flask, valid_form_data):
        """Test validation fails when phone is missing."""
        valid_form_data["phone"] = ""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "phone" in form.errors

    def test_missing_message(self, app: Flask, valid_form_data):
        """Test validation fails when message is missing."""
        valid_form_data["message"] = ""
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "message" in form.errors

    def test_message_too_short(self, app: Flask, valid_form_data):
        """Test validation fails when message is too short."""
        valid_form_data["message"] = "Short"
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "message" in form.errors


class TestPhoneValidation:
    """Test phone number validation."""

    @pytest.mark.parametrize(
        "phone",
        [
            "07123456789",  # Mobile
            "01234567890",  # Landline
            "07123 456789",  # With space
            "07123-456789",  # With dash
            "+447123456789",  # International
            "447123456789",  # International without +
        ],
    )
    def test_valid_uk_phone_numbers(self, app: Flask, valid_form_data, phone):
        """Test various valid UK phone number formats."""
        valid_form_data["phone"] = phone
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is True

    @pytest.mark.parametrize(
        "phone",
        [
            "123",  # Too short (less than 10 digits)
            "12345678901234567890",  # Too long (more than 15 digits)
            "abcdefghij",  # Non-numeric
            "",  # Empty
        ],
    )
    def test_invalid_phone_numbers(self, app: Flask, valid_form_data, phone):
        """Test validation fails with invalid phone numbers.

        Note: The phone validator is intentionally permissive and accepts
        various international formats (10-15 digits). It does not enforce
        region-specific formatting rules.
        """
        valid_form_data["phone"] = phone
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is False
            assert "phone" in form.errors


class TestMessageValidation:
    """Test message content validation."""

    @pytest.mark.parametrize(
        "message",
        [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<iframe src='evil.com'></iframe>",
            "onclick='alert(1)'",
        ],
    )
    def test_message_rejects_malicious_content(self, app: Flask, valid_form_data, message):
        """Test validation fails with malicious content patterns."""
        # Add enough text to meet minimum length
        valid_form_data["message"] = message + " " * 100
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            # Should fail validation due to malicious content
            assert form.validate() is False
            assert "message" in form.errors

    def test_message_accepts_normal_content(self, app: Flask, valid_form_data):
        """Test validation succeeds with normal message content."""
        valid_form_data["message"] = "I need help with my gutters. Can you provide a quote?"
        with app.test_request_context():
            form = ContactForm(data=valid_form_data)
            assert form.validate() is True
