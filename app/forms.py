"""
Form classes for Flask Portfolio Template.

Provides WTForms form classes with validation for user input,
including the contact form for service inquiries.
"""

import re

from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, ValidationError


class ContactForm(FlaskForm):
    """
    Contact form for inquiries and messages.

    Fields:
        first_name: Customer's first name
        last_name: Customer's last name
        email: Customer's email address
        phone: Customer's phone number
        message: Additional details and requirements
    """

    first_name = StringField(
        "First Name",
        validators=[
            DataRequired(message="Please enter your first name"),
            Length(min=2, max=50, message="First name must be between 2 and 50 characters"),
        ],
        render_kw={"placeholder": "John", "class": "form-input"},
    )

    last_name = StringField(
        "Last Name",
        validators=[
            DataRequired(message="Please enter your last name"),
            Length(min=2, max=50, message="Last name must be between 2 and 50 characters"),
        ],
        render_kw={"placeholder": "Smith", "class": "form-input"},
    )

    email = EmailField(
        "Email Address",
        validators=[
            DataRequired(message="Please enter your email address"),
            Email(message="Please enter a valid email address"),
            Length(max=120, message="Email address is too long"),
        ],
        render_kw={
            "placeholder": "john.smith@example.com",
            "class": "form-input",
            "type": "email",
        },
    )

    phone = StringField(
        "Phone Number",
        validators=[
            DataRequired(message="Please enter your phone number"),
            Length(min=10, max=20, message="Please enter a valid phone number"),
        ],
        render_kw={"placeholder": "+44 7123 456789", "class": "form-input", "type": "tel"},
    )

    message = TextAreaField(
        "Message",
        validators=[
            DataRequired(message="Please provide details about your requirements"),
            Length(min=10, max=1000, message="Message must be between 10 and 1000 characters"),
        ],
        render_kw={
            "placeholder": "Please provide details about your requirements...",
            "class": "form-textarea",
            "rows": "5",
        },
    )

    def validate_phone(self, field: StringField) -> None:
        """
        Custom validator for international phone numbers.

        NOTE: This validator accepts various international phone number formats.
        Customize the patterns below for your specific region if needed.

        Accepts formats like:
        - UK Mobile: 07xxx xxxxxx, +44 7xxx xxxxxx
        - UK Landline: 01xxx xxxxxx, +44 1xxx xxxxxx
        - US: (555) 123-4567, +1 555 123 4567
        - International: +XX XXX XXX XXXX
        - With/without spaces, dashes, and parentheses

        Args:
            field: The phone field to validate

        Raises:
            ValidationError: If phone number format is invalid
        """
        # Remove spaces, dashes, parentheses, and plus for validation
        phone = re.sub(r"[\s\-\(\)\+]", "", field.data)

        # Accept phone numbers with 10-15 digits (covers most international formats)
        # You can customize these patterns for your region
        if not re.match(r"^\d{10,15}$", phone):
            raise ValidationError(
                "Please enter a valid phone number (10-15 digits, optionally with +, spaces, or dashes)"
            )

    def validate_message(self, field: TextAreaField) -> None:
        """
        Custom validator for message content.

        Checks for potential spam or malicious content patterns.

        Args:
            field: The message field to validate

        Raises:
            ValidationError: If message contains suspicious patterns
        """
        message = field.data.lower()

        # Check for common spam patterns
        spam_patterns = [
            r"<script",  # Script tags
            r"javascript:",  # JavaScript protocol
            r"<iframe",  # Iframes
            r"onclick",  # Event handlers
            r"onerror",  # Error handlers
        ]

        for pattern in spam_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                raise ValidationError(
                    "Your message contains invalid content. Please remove any code or scripts."
                )
