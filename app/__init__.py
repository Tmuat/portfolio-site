"""
Flask application factory for Portfolio Template.

This module creates and configures the Flask application using the
application factory pattern for better testability and flexibility.
"""

import os
import uuid
from abc import ABC, abstractmethod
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

# Simple in-memory rate limiting storage (fallback)
# Format: {ip_address: [(timestamp, timestamp, ...)]}
rate_limit_storage: dict[str, list[datetime]] = defaultdict(list)

# Redis client (optional, initialized on app creation if enabled)
redis_client = None


class RateLimiterBackend(ABC):
    """Abstract base class for rate limiter storage backends."""

    @abstractmethod
    def check_rate_limit(
        self, ip_address: str, max_requests: int, window_seconds: int
    ) -> bool:
        """
        Check if an IP has exceeded the rate limit.

        Args:
            ip_address: Client IP address
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds

        Returns:
            True if rate limit exceeded, False otherwise
        """
        pass


class RedisRateLimiter(RateLimiterBackend):
    """Redis-based rate limiter using sorted sets for sliding window."""

    def __init__(self, redis_client, key_prefix: str):
        """
        Initialize Redis rate limiter.

        Args:
            redis_client: Redis client instance
            key_prefix: Prefix for Redis keys (e.g., 'portfolio')
        """
        self.redis = redis_client
        self.key_prefix = key_prefix

    def check_rate_limit(
        self, ip_address: str, max_requests: int, window_seconds: int
    ) -> bool:
        """
        Check rate limit using Redis sorted set.

        Uses sorted set with timestamps as scores for efficient
        sliding window rate limiting.
        """
        from flask import current_app

        # Generate Redis key with app-specific prefix
        key = f"{self.key_prefix}:rate_limit:{ip_address}"

        try:
            now = datetime.now().timestamp()
            cutoff = now - window_seconds

            # Pipeline for atomic operations
            pipe = self.redis.pipeline()

            # Remove old entries outside the window
            pipe.zremrangebyscore(key, "-inf", cutoff)

            # Count current requests in window
            pipe.zcard(key)

            # Execute pipeline
            results = pipe.execute()
            current_count = results[1]

            # Check if limit exceeded
            if current_count >= max_requests:
                current_app.logger.warning(
                    f"AI_RATE_LIMIT_EXCEEDED: Client exceeded rate limit (Redis) "
                    f"| ip={ip_address} "
                    f"| current_count={current_count} "
                    f"| max_allowed={max_requests} "
                    f"| window_seconds={window_seconds}"
                )
                return True

            # Add current request with unique ID to prevent score collisions
            request_id = str(uuid.uuid4())
            self.redis.zadd(key, {request_id: now})

            # Set TTL to auto-cleanup (2x window for safety)
            self.redis.expire(key, window_seconds * 2)

            current_app.logger.debug(
                f"AI_RATE_LIMIT_CHECK: Rate limit OK (Redis) "
                f"| ip={ip_address} "
                f"| current_count={current_count + 1} "
                f"| max_allowed={max_requests}"
            )
            return False

        except Exception as e:
            current_app.logger.error(
                f"AI_REDIS_ERROR: Redis rate limit check failed "
                f"| error={str(e)} "
                f"| ip={ip_address} "
                f"| fallback=in_memory",
                exc_info=True,
            )
            # Fall back to in-memory on Redis error
            return self._fallback_check(ip_address, max_requests, window_seconds)

    def _fallback_check(
        self, ip_address: str, max_requests: int, window_seconds: int
    ) -> bool:
        """Fallback to in-memory rate limiting on Redis failure."""
        from flask import current_app

        now = datetime.now()
        cutoff = now - timedelta(seconds=window_seconds)

        # Clean up old entries
        rate_limit_storage[ip_address] = [
            timestamp
            for timestamp in rate_limit_storage[ip_address]
            if timestamp > cutoff
        ]

        current_count = len(rate_limit_storage[ip_address])

        if current_count >= max_requests:
            current_app.logger.warning(
                f"AI_RATE_LIMIT_EXCEEDED: Client exceeded rate limit (fallback) "
                f"| ip={ip_address} "
                f"| current_count={current_count} "
                f"| max_allowed={max_requests}"
            )
            return True

        rate_limit_storage[ip_address].append(now)
        return False


class InMemoryRateLimiter(RateLimiterBackend):
    """In-memory rate limiter (fallback or development mode)."""

    def check_rate_limit(
        self, ip_address: str, max_requests: int, window_seconds: int
    ) -> bool:
        """
        Check rate limit using in-memory storage.

        Note: This is NOT shared across workers and resets on app restart.
        For production with multiple workers, use Redis.
        """
        from flask import current_app

        now = datetime.now()
        cutoff = now - timedelta(seconds=window_seconds)

        # Clean up old entries
        rate_limit_storage[ip_address] = [
            timestamp
            for timestamp in rate_limit_storage[ip_address]
            if timestamp > cutoff
        ]

        current_count = len(rate_limit_storage[ip_address])

        # Check if limit exceeded
        if current_count >= max_requests:
            current_app.logger.warning(
                f"AI_RATE_LIMIT_EXCEEDED: Client exceeded rate limit (in-memory) "
                f"| ip={ip_address} "
                f"| current_count={current_count} "
                f"| max_allowed={max_requests} "
                f"| window_seconds={window_seconds}"
            )
            return True

        # Add current request
        rate_limit_storage[ip_address].append(now)
        current_app.logger.debug(
            f"AI_RATE_LIMIT_CHECK: Rate limit OK (in-memory) "
            f"| ip={ip_address} "
            f"| current_count={current_count + 1} "
            f"| max_allowed={max_requests}"
        )
        return False


# Global rate limiter instance (initialized in create_app)
rate_limiter: RateLimiterBackend | None = None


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

    # Initialize rate limiter (Redis or in-memory fallback)
    global rate_limiter, redis_client

    if app.config.get("REDIS_RATE_LIMIT_ENABLED"):
        redis_url = app.config.get("REDIS_URL")
        redis_key_prefix = app.config.get("REDIS_KEY_PREFIX", "portfolio")

        if redis_url:
            try:
                import redis

                redis_client = redis.from_url(
                    redis_url,
                    decode_responses=True,
                    socket_timeout=5,
                    socket_connect_timeout=5,
                )
                # Test connection
                redis_client.ping()

                rate_limiter = RedisRateLimiter(redis_client, redis_key_prefix)
                app.logger.info(
                    f"AI_REDIS_CONNECTED: Redis rate limiter initialized "
                    f"| url={redis_url} "
                    f"| key_prefix={redis_key_prefix}"
                )
            except Exception as e:
                app.logger.warning(
                    f"AI_REDIS_CONNECTION_FAILED: Could not connect to Redis "
                    f"| error={str(e)} "
                    f"| fallback=in_memory",
                    exc_info=True,
                )
                rate_limiter = InMemoryRateLimiter()
        else:
            app.logger.warning(
                "AI_REDIS_NOT_CONFIGURED: REDIS_URL not set, using in-memory rate limiting"
            )
            rate_limiter = InMemoryRateLimiter()
    else:
        rate_limiter = InMemoryRateLimiter()
        app.logger.info("AI_RATE_LIMITER: Using in-memory rate limiting (development mode)")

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
            "reviews_enabled": app.config.get("REVIEWS_ENABLED"),
            "current_year": datetime.now().year,
        }


def check_rate_limit(ip_address: str, max_requests: int, window_seconds: int) -> bool:
    """
    Check if an IP address has exceeded the rate limit.

    Uses the configured rate limiter backend (Redis or in-memory).
    - Redis: Distributed rate limiting shared across workers (production)
    - In-memory: Single-process rate limiting (development/fallback)

    Args:
        ip_address: Client IP address
        max_requests: Maximum number of requests allowed in the time window
        window_seconds: Time window in seconds

    Returns:
        True if rate limit is exceeded, False otherwise
    """
    global rate_limiter

    if rate_limiter is None:
        # Fallback if rate limiter not initialized (shouldn't happen)
        rate_limiter = InMemoryRateLimiter()

    return rate_limiter.check_rate_limit(ip_address, max_requests, window_seconds)
