"""
Flask application factory for Portfolio Template.

This module creates and configures the Flask application using the
application factory pattern for better testability and flexibility.
"""

import os
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from flask import Flask, render_template
from flask_caching import Cache
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect

from config import get_config

# Initialize Flask extensions
mail = Mail()
csrf = CSRFProtect()
cache = Cache()

# Simple in-memory rate limiting storage
# Format: {ip_address: [(timestamp, timestamp, ...)]}
rate_limit_storage: dict[str, list[datetime]] = defaultdict(list)


def create_app(config_name: str | None = None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config_name: Configuration environment name ('development', 'testing', 'production')
                    If None, uses FLASK_ENV environment variable

    Returns:
        Configured Flask application instance
    """
    # Create Flask app instance
    app = Flask(__name__, instance_relative_config=True)

    # Load configuration
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    config_class = get_config(config_name)
    app.config.from_object(config_class)
    config_class.init_app(app)

    # Ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Initialize Flask extensions
    mail.init_app(app)
    csrf.init_app(app)

    # Initialize caching with filesystem cache (shared across workers)
    # Cache directory is created in the instance folder
    cache_dir = os.path.join(app.instance_path, "cache")
    os.makedirs(cache_dir, exist_ok=True)
    cache.init_app(
        app,
        config={
            "CACHE_TYPE": "FileSystemCache",
            "CACHE_DIR": cache_dir,
            "CACHE_DEFAULT_TIMEOUT": 604800,  # 1 week (7 days)
            "CACHE_THRESHOLD": 50,  # Maximum number of items in cache
        },
    )

    # Setup AI-optimized logging
    from app.logging_config import (
        log_exceptions,
        log_request_end,
        log_request_start,
        setup_logging,
    )

    setup_logging(app)
    log_request_start(app)
    log_request_end(app)
    log_exceptions(app)

    app.logger.info(
        f"AI_CONFIG_LOADED: Configuration applied "
        f"| config_name={config_name} "
        f"| mail_configured={bool(app.config.get('MAIL_USERNAME'))} "
        f"| recaptcha_enabled={app.config.get('RECAPTCHA_ENABLED')} "
        f"| rate_limit_max={app.config.get('RATE_LIMIT_MAX')}"
    )

    # Register blueprints
    from app.routes import bp as main_bp

    app.register_blueprint(main_bp)
    app.logger.info("AI_BLUEPRINT: Main blueprint registered successfully")

    # Register error handlers
    register_error_handlers(app)

    # Register security headers middleware
    register_security_headers(app)

    # Register template context processors
    register_template_context(app)

    app.logger.info("AI_STARTUP_COMPLETE: Application initialization finished successfully")

    return app


def register_error_handlers(app: Flask) -> None:
    """
    Register error handlers for common HTTP errors.

    Args:
        app: Flask application instance
    """

    @app.errorhandler(404)
    def not_found_error(error: Any) -> tuple[str, int]:
        """Handle 404 Not Found errors."""
        from flask import request

        app.logger.warning(
            f"AI_ERROR_404: Page not found "
            f"| path={request.path} "
            f"| method={request.method} "
            f"| referrer={request.referrer}"
        )
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error: Any) -> tuple[str, int]:
        """Handle 500 Internal Server errors."""
        from flask import request

        app.logger.error(
            f"AI_ERROR_500: Internal server error "
            f"| error_type={type(error).__name__} "
            f"| error_message={str(error)} "
            f"| path={request.path} "
            f"| method={request.method}",
            exc_info=True,
        )
        return render_template("errors/500.html"), 500

    @app.errorhandler(403)
    def forbidden_error(error: Any) -> tuple[str, int]:
        """Handle 403 Forbidden errors (e.g., CSRF failures)."""
        from flask import request

        app.logger.warning(
            f"AI_ERROR_403: Forbidden access attempt "
            f"| error={str(error)} "
            f"| path={request.path} "
            f"| method={request.method} "
            f"| possible_csrf_violation=True"
        )
        return render_template("errors/404.html"), 403  # Use 404 template for security


def register_security_headers(app: Flask) -> None:
    """
    Register middleware to add security headers to all responses.

    Args:
        app: Flask application instance
    """

    @app.after_request
    def set_security_headers(response: Any) -> Any:
        """Add security headers to every response."""
        # Content Security Policy
        response.headers["Content-Security-Policy"] = app.config.get("CSP_POLICY", "")

        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"

        # Enable XSS protection
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions Policy (restrict browser features)
        response.headers["Permissions-Policy"] = (
            "geolocation=(), microphone=(), camera=(), payment=()"
        )

        # Strict Transport Security (HTTPS only)
        if app.config.get("PREFERRED_URL_SCHEME") == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response


def register_template_context(app: Flask) -> None:
    """
    Register template context processors to make variables available in all templates.

    Args:
        app: Flask application instance
    """

    @app.context_processor
    def inject_site_info() -> dict[str, Any]:
        """Inject site information into all templates."""
        return {
            "site_name": app.config.get("SITE_NAME"),
            "site_phone": app.config.get("SITE_PHONE"),
            "site_email": app.config.get("SITE_EMAIL"),
            "site_address": app.config.get("SITE_ADDRESS"),
            "base_url": app.config.get("BASE_URL"),
            "ga_tracking_id": app.config.get("GA_TRACKING_ID"),
            "recaptcha_enabled": app.config.get("RECAPTCHA_ENABLED"),
            "recaptcha_site_key": app.config.get("RECAPTCHA_SITE_KEY"),
            "current_year": datetime.now().year,
        }


def check_rate_limit(ip_address: str, max_requests: int, window_seconds: int) -> bool:
    """
    Check if an IP address has exceeded the rate limit.

    Note: This is an in-memory implementation suitable for single-worker deployments.
    For production with multiple workers, consider using Redis for shared state.

    Args:
        ip_address: Client IP address
        max_requests: Maximum number of requests allowed in the time window
        window_seconds: Time window in seconds

    Returns:
        True if rate limit is exceeded, False otherwise
    """
    from flask import current_app

    now = datetime.now()
    cutoff = now - timedelta(seconds=window_seconds)

    # Clean up old entries
    rate_limit_storage[ip_address] = [
        timestamp for timestamp in rate_limit_storage[ip_address] if timestamp > cutoff
    ]

    current_count = len(rate_limit_storage[ip_address])

    # Check if limit exceeded
    if current_count >= max_requests:
        current_app.logger.warning(
            f"AI_RATE_LIMIT_EXCEEDED: Client exceeded rate limit "
            f"| ip={ip_address} "
            f"| current_count={current_count} "
            f"| max_allowed={max_requests} "
            f"| window_seconds={window_seconds}"
        )
        return True

    # Add current request
    rate_limit_storage[ip_address].append(now)
    current_app.logger.debug(
        f"AI_RATE_LIMIT_CHECK: Rate limit OK "
        f"| ip={ip_address} "
        f"| current_count={current_count + 1} "
        f"| max_allowed={max_requests}"
    )
    return False
