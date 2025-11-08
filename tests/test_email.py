"""
Tests for email sending functionality.

Tests email message creation, sending, validation, and error handling.
"""

import pytest
from flask import Flask

from app.email import sanitize_email_content, send_contact_email, validate_email_config


class TestEmailSending:
    """Test email sending functionality."""

    def test_send_contact_email_success(self, app: Flask, valid_form_data, mock_mail):
        """Test successful email sending with valid data - dual email flow."""
        with app.app_context():
            # Prepare form data
            form_data = {
                "name": f"{valid_form_data['first_name']} {valid_form_data['last_name']}",
                "email": valid_form_data["email"],
                "phone": valid_form_data["phone"],
                "message": valid_form_data["message"],
            }

            result = send_contact_email(form_data)
            assert result is True
            # Should send 2 emails: business notification + customer confirmation
            assert len(mock_mail.sent_messages) == 2

    def test_email_contains_customer_info(self, app: Flask, valid_form_data, mock_mail):
        """Test business notification email contains all customer information."""
        with app.app_context():
            form_data = {
                "name": "John Smith",
                "email": "john@example.com",
                "phone": "07123456789",
                "message": "Need gutter cleaning",
            }

            send_contact_email(form_data)
            # First message is business notification
            site_email = mock_mail.sent_messages[0]

            # Check business notification contains customer data
            assert "John Smith" in site_email.body
            assert "john@example.com" in site_email.body
            assert "07123456789" in site_email.body
            assert "Need gutter cleaning" in site_email.body

    def test_email_subject_includes_name(self, app: Flask, valid_form_data, mock_mail):
        """Test business notification subject includes customer name."""
        with app.app_context():
            form_data = {
                "name": "Jane Doe",
                "email": "jane@example.com",
                "phone": "07123456789",
                "message": "Need repair",
            }

            send_contact_email(form_data)
            site_email = mock_mail.sent_messages[0]

            assert "Jane Doe" in site_email.subject

    def test_site_email_reply_to_customer(self, app: Flask, valid_form_data, mock_mail):
        """Test business notification reply-to is set to customer email."""
        with app.app_context():
            form_data = {
                "name": "Bob Smith",
                "email": "bob@example.com",
                "phone": "07123456789",
                "message": "Need cleaning",
            }

            send_contact_email(form_data)
            site_email = mock_mail.sent_messages[0]

            assert site_email.reply_to == "bob@example.com"

    def test_customer_confirmation_reply_to_business(self, app: Flask, valid_form_data, mock_mail):
        """Test customer confirmation reply-to is set to business email."""
        with app.app_context():
            form_data = {
                "name": "Bob Smith",
                "email": "bob@example.com",
                "phone": "07123456789",
                "message": "Need cleaning",
            }

            send_contact_email(form_data)
            customer_email = mock_mail.sent_messages[1]

            # Customer confirmation should reply to business email
            assert customer_email.reply_to == app.config.get("MAIL_RECIPIENT")

    def test_email_html_and_text_versions(self, app: Flask, valid_form_data, mock_mail):
        """Test both emails have HTML and plain text versions."""
        with app.app_context():
            form_data = {
                "name": "Alice Johnson",
                "email": "alice@example.com",
                "phone": "07123456789",
                "message": "Need installation",
            }

            send_contact_email(form_data)

            # Check both business and customer emails
            for message in mock_mail.sent_messages:
                assert message.body is not None  # Plain text version
                assert message.html is not None  # HTML version
                assert len(message.body) > 0
                assert len(message.html) > 0

    def test_dual_email_recipients(self, app: Flask, valid_form_data, mock_mail):
        """Test that both business and customer receive emails."""
        with app.app_context():
            form_data = {
                "name": "Test User",
                "email": "customer@example.com",
                "phone": "07123456789",
                "message": "Test message",
            }

            send_contact_email(form_data)

            # Should send 2 emails
            assert len(mock_mail.sent_messages) == 2

            # First email is business notification
            site_email = mock_mail.sent_messages[0]
            assert site_email.recipients[0] == app.config.get("MAIL_RECIPIENT")

            # Second email is customer confirmation
            customer_email = mock_mail.sent_messages[1]
            assert customer_email.recipients[0] == "customer@example.com"

    def test_customer_confirmation_content(self, app: Flask, valid_form_data, mock_mail):
        """Test customer confirmation email contains expected content."""
        with app.app_context():
            form_data = {
                "name": "Sarah Jones",
                "email": "sarah@example.com",
                "phone": "07123456789",
                "message": "Need quote for gutter repair",
            }

            send_contact_email(form_data)
            customer_email = mock_mail.sent_messages[1]

            # Check confirmation email content
            assert "Thank you" in customer_email.subject or "Thank you" in customer_email.body
            assert "Sarah" in customer_email.body  # Should use first name
            assert (
                "Need quote for gutter repair" in customer_email.body
            )  # Should include their message
            assert "24 hours" in customer_email.body  # Expected response time


class TestEmailConfiguration:
    """Test email configuration validation."""

    def test_validate_email_config_complete(self, app: Flask):
        """Test email configuration validation succeeds with complete config."""
        with app.app_context():
            is_valid, error = validate_email_config()
            # In testing environment, email config should be valid
            assert is_valid is True
            assert error == ""

    def test_send_email_missing_config_raises_error(self, app: Flask):
        """Test sending email with missing config raises error."""
        with app.app_context():
            # Temporarily unset email username
            original = app.config.get("MAIL_USERNAME")
            app.config["MAIL_USERNAME"] = None

            form_data = {
                "name": "Test User",
                "email": "test@example.com",
                "phone": "07123456789",
                "message": "Test message",
            }

            with pytest.raises(ValueError):
                send_contact_email(form_data)

            # Restore original config
            app.config["MAIL_USERNAME"] = original


class TestEmailSanitization:
    """Test email content sanitization."""

    @pytest.mark.parametrize(
        "content,expected",
        [
            (
                "Normal content",
                "Normal content",
            ),
            (
                "Line1\nLine2",
                "Line1 Line2",  # Newlines replaced with spaces
            ),
            (
                "Line1\r\nLine2",
                "Line1 Line2",  # CRLF replaced with single space
            ),
            (
                "Content-Type: text/html",
                "text/html",  # Header removed (trimmed)
            ),
            (
                "bcc: evil@example.com",
                "evil@example.com",  # BCC header removed (trimmed)
            ),
        ],
    )
    def test_sanitize_email_content(self, content, expected):
        """Test email content sanitization removes dangerous patterns."""
        result = sanitize_email_content(content)
        assert result == expected

    def test_sanitize_removes_injection_attempts(self):
        """Test sanitization removes email injection attempts."""
        malicious = "Test\nContent-Type: text/html\nbcc: hacker@evil.com"
        sanitized = sanitize_email_content(malicious)

        assert "Content-Type:" not in sanitized
        assert "bcc:" not in sanitized
        assert "\n" not in sanitized


class TestEmailErrorHandling:
    """Test email error handling."""

    def test_send_email_logs_errors(self, app: Flask, caplog):
        """Test email sending errors are logged."""
        with app.app_context():
            # Unset required config to trigger error
            app.config["MAIL_USERNAME"] = None

            form_data = {
                "name": "Test",
                "email": "test@example.com",
                "phone": "07123456789",
                "message": "Test",
            }

            with pytest.raises(ValueError):
                send_contact_email(form_data)

            # Check that error was logged
            assert "Email configuration" in caplog.text
