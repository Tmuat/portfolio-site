"""
Configuration management for Flask Portfolio Template.

Provides environment-specific configuration classes for development,
testing, and production environments.
"""

import os
from typing import Any

from dotenv import load_dotenv

# Load environment variables from .env file (override=True to pick up changes)
load_dotenv(override=True)


class Config:
    """Base configuration class with common settings."""

    # Flask Configuration
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG: bool = False
    TESTING: bool = False

    # Security Configuration
    WTF_CSRF_ENABLED: bool = True
    WTF_CSRF_TIME_LIMIT: int | None = None  # CSRF token never expires

    # Email Configuration
    # Supports SMTP servers like Zoho, Gmail, SendGrid, etc.
    MAIL_SERVER: str = os.environ.get("MAIL_SERVER", "smtp.zoho.eu")
    MAIL_PORT: int = int(os.environ.get("MAIL_PORT", "587"))
    MAIL_USE_TLS: bool = os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
    MAIL_USE_SSL: bool = os.environ.get("MAIL_USE_SSL", "False").lower() == "true"
    MAIL_USERNAME: str | None = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD: str | None = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER: str | None = os.environ.get(
        "MAIL_DEFAULT_SENDER", os.environ.get("MAIL_USERNAME")
    )
    MAIL_RECIPIENT: str | None = os.environ.get("MAIL_RECIPIENT", "contact@example.com")

    # reCAPTCHA Configuration (Google reCAPTCHA v3)
    RECAPTCHA_ENABLED: bool = os.environ.get("RECAPTCHA_ENABLED", "False").lower() == "true"
    RECAPTCHA_SITE_KEY: str | None = os.environ.get("RECAPTCHA_SITE_KEY")
    RECAPTCHA_SECRET_KEY: str | None = os.environ.get("RECAPTCHA_SECRET_KEY")

    # Rate Limiting Configuration
    RATE_LIMIT_MAX: int = int(os.environ.get("RATE_LIMIT_MAX", "5"))
    RATE_LIMIT_WINDOW: int = int(os.environ.get("RATE_LIMIT_WINDOW", "3600"))  # 1 hour

    # Redis Configuration (optional - for distributed rate limiting)
    # NOTE: This Redis instance may be shared across multiple applications
    # Use unique REDIS_KEY_PREFIX to avoid key collisions
    REDIS_URL: str | None = os.environ.get("REDIS_URL")  # Format: redis://host:port/db
    REDIS_RATE_LIMIT_ENABLED: bool = (
        os.environ.get("REDIS_RATE_LIMIT_ENABLED", "False").lower() == "true"
    )
    REDIS_KEY_PREFIX: str = os.environ.get(
        "REDIS_KEY_PREFIX", "portfolio"
    )  # App identifier for shared Redis

    # Site Information
    # Replace these with your site/business details in .env
    BASE_URL: str = os.environ.get("BASE_URL", "http://localhost:8000")
    SITE_NAME: str = os.environ.get("SITE_NAME", "Your Site Name")
    SITE_PHONE: str = os.environ.get("SITE_PHONE", "+44 1234 567890")
    SITE_EMAIL: str = os.environ.get("SITE_EMAIL", "contact@example.com")
    SITE_ADDRESS: str = os.environ.get("SITE_ADDRESS", "Your Address, City, Country")
    GA_TRACKING_ID: str | None = os.environ.get("GA_TRACKING_ID")

    # Reviews Section Toggle
    REVIEWS_ENABLED: bool = os.environ.get("REVIEWS_ENABLED", "False").lower() == "true"

    # Content Security Policy
    # Adjust if you need to allow additional external resources
    CSP_POLICY: str = os.environ.get(
        "CSP_POLICY",
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdn.tailwindcss.com "
        "https://cdnjs.cloudflare.com; "
        "script-src 'self' 'unsafe-inline' https://www.google.com https://www.gstatic.com "
        "https://cdn.jsdelivr.net https://cdn.tailwindcss.com; "
        "font-src 'self' https://cdnjs.cloudflare.com; "
        "frame-src https://www.google.com; "
        "connect-src 'self' https://places.googleapis.com; "
        "img-src 'self' data: https: http:;",
    )

    @staticmethod
    def init_app(app: Any) -> None:
        """
        Initialize application with configuration.

        Args:
            app: Flask application instance
        """
        pass


class DevelopmentConfig(Config):
    """Development environment configuration."""

    DEBUG: bool = True
    TESTING: bool = False

    # Disable email sending in development (use console backend)
    MAIL_DEBUG: bool = True
    MAIL_SUPPRESS_SEND: bool = False


class TestingConfig(Config):
    """Testing environment configuration."""

    TESTING: bool = True
    DEBUG: bool = True
    WTF_CSRF_ENABLED: bool = False  # Disable CSRF for testing

    # Use in-memory database for testing (if needed in future)
    # SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    # Suppress email sending in tests
    MAIL_SUPPRESS_SEND: bool = True

    # Disable reCAPTCHA for testing
    RECAPTCHA_ENABLED: bool = False

    # Set test email configuration
    MAIL_USERNAME: str = "test@example.com"
    MAIL_PASSWORD: str = "test-password"
    MAIL_RECIPIENT: str = "recipient@example.com"


class ProductionConfig(Config):
    """Production environment configuration."""

    DEBUG: bool = False
    TESTING: bool = False

    # Stricter security settings for production
    SESSION_COOKIE_SECURE: bool = True
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"

    # Require HTTPS in production
    PREFERRED_URL_SCHEME: str = "https"

    @classmethod
    def init_app(cls, app: Any) -> None:
        """
        Initialize production application with additional configuration.

        Args:
            app: Flask application instance
        """
        Config.init_app(app)

        # Log to stderr in production (captured by hosting platform)
        import logging
        from logging import StreamHandler

        file_handler = StreamHandler()
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)


# Configuration dictionary for easy access
config: dict[str, type[Config]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(env: str | None = None) -> type[Config]:
    """
    Get configuration class based on environment.

    Args:
        env: Environment name ('development', 'testing', 'production')
             If None, uses FLASK_ENV environment variable or 'default'

    Returns:
        Configuration class for the specified environment
    """
    if env is None:
        env = os.environ.get("FLASK_ENV", "default")

    return config.get(env, config["default"])
