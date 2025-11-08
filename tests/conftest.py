"""
Pytest configuration and fixtures for Joe Adams Gutters website tests.

Provides reusable test fixtures for Flask app, test client, and mocked services.
"""

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app


@pytest.fixture
def app() -> Flask:
    """
    Create and configure a Flask application instance for testing.

    Returns:
        Flask application configured for testing
    """
    app = create_app("testing")
    return app


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """
    Create a test client for the Flask application.

    Args:
        app: Flask application instance

    Returns:
        Flask test client for making requests
    """
    return app.test_client()


@pytest.fixture
def runner(app: Flask):
    """
    Create a test CLI runner for the Flask application.

    Args:
        app: Flask application instance

    Returns:
        Flask CLI runner for testing CLI commands
    """
    return app.test_cli_runner()


@pytest.fixture
def valid_form_data() -> dict[str, str]:
    """
    Provide valid contact form data for testing.

    Returns:
        Dictionary with valid form field values
    """
    return {
        "first_name": "John",
        "last_name": "Smith",
        "email": "john.smith@example.com",
        "phone": "07123456789",
        "message": "I need my gutters cleaned. I have a 3-bedroom house in Fareham.",
    }


@pytest.fixture
def invalid_form_data() -> dict[str, str]:
    """
    Provide invalid contact form data for testing validation.

    Returns:
        Dictionary with invalid form field values
    """
    return {
        "name": "J",  # Too short
        "email": "not-an-email",  # Invalid email
        "phone": "123",  # Invalid phone
        "service": "",  # Missing
        "message": "Short",  # Too short
    }


@pytest.fixture(autouse=True)
def reset_rate_limit():
    """
    Reset rate limiting storage before each test.

    This fixture automatically runs before each test to ensure
    rate limiting doesn't affect test results.
    """
    from app import rate_limit_storage

    rate_limit_storage.clear()
    yield
    rate_limit_storage.clear()


@pytest.fixture
def mock_mail(monkeypatch, app):
    """
    Mock Flask-Mail to prevent actual email sending during tests.

    Args:
        monkeypatch: Pytest monkeypatch fixture
        app: Flask application fixture

    Returns:
        List to track sent messages
    """
    sent_messages = []

    def mock_send(self, message):
        """Mock send that tracks messages instead of sending."""
        sent_messages.append(message)

    from flask_mail import Mail

    monkeypatch.setattr(Mail, "send", mock_send)

    # Return a simple object with sent_messages attribute
    class MockMailTracker:
        pass

    tracker = MockMailTracker()
    tracker.sent_messages = sent_messages
    return tracker
