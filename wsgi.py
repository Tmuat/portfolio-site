"""
WSGI entry point for Joe Adams Gutters website.

This module is used by Gunicorn (or other WSGI servers) to run
the Flask application in production environments.

Usage with Gunicorn:
    gunicorn wsgi:app

Usage with Gunicorn (with workers):
    gunicorn --bind 0.0.0.0:10000 --workers 2 --threads 2 wsgi:app
"""

import os

from app import create_app

# Create Flask application instance for production
app = create_app(os.environ.get("FLASK_ENV", "production"))

if __name__ == "__main__":
    # This allows the wsgi module to be run directly for testing
    # In production, Gunicorn will import the app object directly
    app.run()
