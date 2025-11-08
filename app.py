"""
Development server entry point for Joe Adams Gutters website.

This module provides a simple way to run the Flask application
in development mode using Flask's built-in development server.

Usage:
    python app.py

Note:
    Do NOT use this in production. Use wsgi.py with Gunicorn instead.
"""

import os

from app import create_app

# Create Flask application instance
app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    # Run development server
    # Access at http://localhost:8000
    app.run(
        host="0.0.0.0",  # Allow external connections
        port=8000,
        debug=True,  # Enable debug mode for development
    )
