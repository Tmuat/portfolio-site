# CLAUDE.md

> **Note**: This file is symlinked to `CLAUDE.md` for backwards compatibility with Claude Code. Both files reference the same content.

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a production-ready Flask portfolio template designed for building portfolio websites and small business sites. It uses the Flask application factory pattern with environment-specific configurations and includes built-in security features, dual email flows, rate limiting, and reCAPTCHA integration.

## Development Commands

### Running the Application

```bash
# Development server (preferred for local development)
python app.py

# Production server (testing production configuration locally)
gunicorn wsgi:app

# Production with multiple workers
gunicorn --bind 0.0.0.0:10000 --workers 2 --threads 2 wsgi:app
```

The development server runs on http://localhost:8000 by default.

### Testing

```bash
# Run all tests
pytest

# Run tests with coverage report
pytest --cov=app --cov-report=html

# Run tests for a specific file
pytest tests/test_routes.py

# Run a specific test function
pytest tests/test_routes.py::test_index_get

# View coverage report
open htmlcov/index.html
```

### Code Quality

```bash
# Lint code with Ruff
ruff check .

# Format code with Ruff
ruff format .

# Run pre-commit hooks manually
pre-commit run --all-files
```

### CSS Build (Tailwind)

```bash
# Regenerate Tailwind CSS after modifying input.css
./tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify
```

## Architecture

### Application Factory Pattern

The app uses Flask's application factory pattern defined in `app/__init__.py`:
- `create_app(config_name)` creates and configures the Flask application
- Supports three environments: `development`, `testing`, `production`
- Configuration classes are in `config.py`
- Extensions (mail, csrf, cache) are initialized globally but only bound to app in factory

### Configuration System

Three configuration classes in `config.py`:
- **DevelopmentConfig**: DEBUG=True, email console output
- **TestingConfig**: CSRF disabled, email suppressed, reCAPTCHA disabled
- **ProductionConfig**: Strict security headers, HTTPS enforcement, logging to stderr

All configuration values are loaded from environment variables with sensible defaults.

### Email Architecture (Dual Flow)

The email system in `app/email.py` implements a **dual email flow**:

1. **Business notification** (critical - must succeed):
   - Sent to `MAIL_RECIPIENT` (configured in .env)
   - From: `MAIL_DEFAULT_SENDER` (no-reply alias)
   - Reply-To: Customer email (enables direct replies)
   - Contains full form submission details

2. **Customer confirmation** (best-effort):
   - Sent to customer's email address
   - From: `MAIL_DEFAULT_SENDER`
   - Reply-To: `MAIL_RECIPIENT` (business email)
   - Acknowledges receipt of their enquiry
   - Failure is logged but doesn't fail the overall operation

**Important**: Business notification failures raise exceptions and block form submission. Customer confirmation failures are logged as warnings but allow the form submission to succeed.

### Rate Limiting

Rate limiting is implemented in `app/__init__.py`:
- Uses in-memory storage (`rate_limit_storage` dictionary)
- Tracks requests per IP address in sliding time window
- Default: 5 requests per hour (configurable via `RATE_LIMIT_MAX`, `RATE_LIMIT_WINDOW`)
- **Limitation**: In-memory storage resets on app restart and is NOT shared across Gunicorn workers
- For production with multiple workers, consider Redis-based rate limiting

### Security Features

Security is implemented through multiple layers:

1. **CSRF Protection** (Flask-WTF):
   - Enabled in development/production, disabled in testing
   - All forms must include `{{ form.hidden_tag() }}`

2. **Security Headers** (in `register_security_headers()`):
   - Content Security Policy (CSP) - configured in config.py
   - X-Content-Type-Options: nosniff
   - X-Frame-Options: DENY
   - X-XSS-Protection
   - Referrer-Policy: strict-origin-when-cross-origin
   - Permissions-Policy (restricts browser features)
   - HSTS (HTTPS only in production)

3. **reCAPTCHA v3** (optional):
   - Invisible, score-based bot detection (0.0-1.0 scale)
   - Verification in `verify_recaptcha()` in `app/routes.py`
   - Minimum score threshold: 0.5
   - Validates action name to prevent token replay attacks
   - Fails open on API errors to avoid blocking legitimate users

4. **Input Validation**:
   - Form validation in `app/forms.py` using WTForms
   - Custom validators for phone numbers and message content
   - Spam pattern detection in message field
   - Email sanitization in `app/email.py` to prevent header injection

### Logging System

AI-optimized structured logging in `app/logging_config.py`:
- Logs use `AI_*` prefixes for easy parsing (e.g., `AI_FORM_SUBMIT_ATTEMPT`, `AI_EMAIL_SUCCESS`)
- Key-value pairs format: `| key=value | key2=value2`
- Hooks for request start/end, exceptions
- Different log levels for different event types
- Logs to stderr in production (captured by hosting platform)

### Caching

Flask-Caching is configured with FileSystemCache:
- Cache directory: `instance/cache/`
- Default timeout: 1 week (604800 seconds)
- Shared across Gunicorn workers (unlike in-memory cache)
- Used for reviews system in `app/reviews.py`

### Blueprint Structure

Single blueprint in `app/routes.py`:
- Blueprint name: `main`
- Routes: `/` (homepage with contact form), `/health`, `/robots.txt`, `/sitemap.xml`
- Error handlers registered in `app/__init__.py`: 403, 404, 500

## Key Files and Their Responsibilities

- `app/__init__.py` - Application factory, extension initialization, security headers, rate limiting, error handlers
- `config.py` - Environment-specific configuration classes
- `app/routes.py` - All route handlers, reCAPTCHA verification, contact form processing
- `app/email.py` - Dual email flow implementation (business + customer emails)
- `app/forms.py` - WTForms form classes with validation
- `app/reviews.py` - Mock reviews system (placeholder for real API integration)
- `app/logging_config.py` - AI-optimized structured logging setup
- `app.py` - Development server entry point
- `wsgi.py` - Production WSGI entry point for Gunicorn
- `tests/conftest.py` - Pytest fixtures (app, client, form data, rate limit reset)

## Common Development Patterns

### Adding a New Route

1. Add route handler to `app/routes.py` in the `bp` blueprint
2. Create template in `app/templates/`
3. Add tests in `tests/test_routes.py`
4. Use structured logging with `AI_*` prefixes

### Adding a New Form

1. Create form class in `app/forms.py` extending `FlaskForm`
2. Add custom validators as needed
3. Handle form submission in route handler
4. Add tests in `tests/test_forms.py`
5. Include `{{ form.hidden_tag() }}` in template for CSRF

### Modifying Email Templates

Email templates are in `app/templates/email/`:
- `contact_notification.html` - Business notification email
- `customer_confirmation.html` - Customer confirmation email
- Both have HTML (rendered) and plain text (fallback) versions
- Plain text is generated in `app/email.py` functions

### Adding Configuration Variables

1. Add to base `Config` class in `config.py` with `os.environ.get()`
2. Add to `.env.example` with documentation
3. Override in specific config classes if needed (Development/Testing/Production)
4. Access via `current_app.config.get("VAR_NAME")`
5. Make available in templates via `register_template_context()` in `app/__init__.py`

## Testing Notes

- Tests use the `testing` configuration (CSRF disabled, email suppressed)
- `conftest.py` provides fixtures for app, client, and mock data
- Rate limit storage is automatically reset before each test (`reset_rate_limit` fixture)
- Mock mail fixture available for email testing
- Use `client.get()` and `client.post()` for route testing
- Form data should include CSRF token in non-testing environments

## Deployment

Configured for Render.com deployment via `render.yaml`:
- Uses Gunicorn WSGI server
- Health check endpoint: `/health`
- Environment variables must be set in Render dashboard
- Automatically detects `render.yaml` configuration
- See README.md for full deployment instructions

## Reviews System

The mock reviews in `app/reviews.py` demonstrate caching patterns:
- `get_cached_reviews()` returns mock data with 1-week cache
- To integrate real reviews: Replace `MOCK_REVIEWS` with API calls (Google Places, Yelp, etc.)
- To remove reviews: Delete `app/reviews.py`, remove from `app/routes.py` and templates
- Reviews are filtered to 4+ stars and randomly selected (3 reviews by default)

## Important Notes

- The in-memory rate limiting does NOT persist across app restarts or worker processes
- Customer confirmation email failures are non-critical and won't block form submissions
- reCAPTCHA v3 fails open on API errors to prevent blocking legitimate users
- All sensitive configuration must be in environment variables, never committed to git
- SECRET_KEY must be set to a secure random value in production
- The app uses Zoho EU SMTP by default but supports any SMTP provider
