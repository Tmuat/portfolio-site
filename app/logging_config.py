"""
AI-Optimized logging configuration for Joe Adams Gutters website.

Provides structured, detailed logging that's easy for AI to parse and debug.
Logs include context, timestamps, and clear action descriptions.
"""

import logging
import sys
from datetime import datetime
from typing import Any

from flask import Flask, has_request_context, request


class AIFriendlyFormatter(logging.Formatter):
    """
    Custom formatter that creates AI-readable log messages with full context.

    Format: [TIMESTAMP] [LEVEL] [MODULE:FUNCTION] ACTION | context_key=value | details
    """

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with AI-friendly structure."""
        # Add request context if available
        if has_request_context():
            record.request_id = getattr(request, "request_id", "no-request-id")
            record.client_ip = request.remote_addr or "unknown"
            record.method = request.method
            record.path = request.path
            record.user_agent = request.headers.get("User-Agent", "unknown")[:50]
        else:
            record.request_id = "no-request"
            record.client_ip = "N/A"
            record.method = "N/A"
            record.path = "N/A"
            record.user_agent = "N/A"

        # Format timestamp in readable format
        record.timestamp = datetime.fromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S.%f")[
            :-3
        ]

        # Build structured message
        message = (
            f"[{record.timestamp}] "
            f"[{record.levelname:8}] "
            f"[{record.module}:{record.funcName}] "
            f"{record.getMessage()}"
        )

        # Add request context if available
        if has_request_context():
            message += (
                f" | request_id={record.request_id} "
                f"| client_ip={record.client_ip} "
                f"| method={record.method} "
                f"| path={record.path}"
            )

        # Add exception info if present
        if record.exc_info:
            message += f"\n{self.formatException(record.exc_info)}"

        return message


def setup_logging(app: Flask) -> None:
    """
    Configure AI-friendly logging for the Flask application.

    Args:
        app: Flask application instance
    """
    # Create formatter
    formatter = AIFriendlyFormatter()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    # Set log level based on debug mode
    if app.debug:
        log_level = logging.DEBUG
        app.logger.info("AI_DEBUG_MODE: Enabled - verbose logging active")
    else:
        log_level = logging.INFO
        app.logger.info("AI_DEBUG_MODE: Disabled - production logging active")

    # Configure app logger
    app.logger.setLevel(log_level)
    app.logger.addHandler(console_handler)

    # Suppress Flask's default logger to avoid duplicate logs
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    # Log startup information
    app.logger.info(
        f"AI_STARTUP: Flask app initialized "
        f"| config={app.config.get('ENV')} "
        f"| debug={app.debug} "
        f"| testing={app.testing}"
    )


def log_request_start(app: Flask) -> None:
    """
    Log the start of each request with full context.

    Args:
        app: Flask application instance
    """

    @app.before_request
    def log_request():
        """Log incoming request details."""
        # Generate unique request ID
        import uuid

        request.request_id = str(uuid.uuid4())[:8]

        app.logger.info(
            f"AI_REQUEST_START: Incoming request "
            f"| request_id={request.request_id} "
            f"| method={request.method} "
            f"| path={request.path} "
            f"| client_ip={request.remote_addr} "
            f"| user_agent={request.headers.get('User-Agent', 'unknown')[:100]}"
        )


def log_request_end(app: Flask) -> None:
    """
    Log the end of each request with response details.

    Args:
        app: Flask application instance
    """

    @app.after_request
    def log_response(response: Any) -> Any:
        """Log response details."""
        request_id = getattr(request, "request_id", "unknown")

        app.logger.info(
            f"AI_REQUEST_END: Request completed "
            f"| request_id={request_id} "
            f"| status={response.status_code} "
            f"| content_type={response.content_type}"
        )

        return response


def log_exceptions(app: Flask) -> None:
    """
    Log all unhandled exceptions with full context.

    Args:
        app: Flask application instance
    """

    @app.errorhandler(Exception)
    def log_exception(error: Exception) -> Any:
        """Log unhandled exceptions."""
        request_id = getattr(request, "request_id", "unknown")

        app.logger.error(
            f"AI_EXCEPTION: Unhandled exception occurred "
            f"| request_id={request_id} "
            f"| error_type={type(error).__name__} "
            f"| error_message={str(error)} "
            f"| path={request.path} "
            f"| method={request.method}",
            exc_info=True,
        )

        # Re-raise to let Flask handle it normally
        raise
