# Flask Portfolio Template

A production-ready Flask template for building portfolio websites and small business sites. Extracted from a real production site with all the bells and whistles included.

## Features

✨ **Production-Ready Architecture**
- Flask application factory pattern
- Environment-specific configurations (development, testing, production)
- Blueprint-based routing
- Comprehensive error handling

🔒 **Security Built-In**
- CSRF protection (Flask-WTF)
- Security headers (CSP, HSTS, X-Frame-Options, etc.)
- Rate limiting (IP-based, configurable)
- Google reCAPTCHA v3 integration (optional)
- Input validation and sanitization

📧 **Dual Email Flow**
- Business notification emails (critical - must succeed)
- Customer confirmation emails (best-effort)
- HTML and plain text versions
- Supports multiple SMTP providers (Zoho, Gmail, SendGrid, etc.)

🎨 **Modern Frontend**
- Tailwind CSS (standalone CLI - no npm required!)
- Responsive design
- Font Awesome icons
- SEO-optimized meta tags
- Open Graph social sharing

⭐ **Mock Reviews System**
- Demonstrates Flask-Caching patterns
- Easy to replace with real API (Google Places, Yelp, etc.)
- Or remove entirely if not needed

🧪 **Complete Test Suite**
- pytest with 80%+ coverage
- Test fixtures for forms, routes, email
- Mock configurations

🛠️ **Developer Tools**
- Ruff for linting and formatting
- Pre-commit hooks for code quality
- AI-optimized structured logging
- Hot reload in development

🚀 **Deployment Ready**
- Render.com configuration included
- Gunicorn WSGI server
- Health check endpoint
- Environment variable management

## Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd flask-portfolio-template

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Generate a secret key
python -c "import secrets; print(secrets.token_hex(32))"

# Edit .env with your settings
# At minimum, set: SITE_NAME, SITE_PHONE, SITE_EMAIL, SECRET_KEY
```

### 3. Run Development Server

```bash
python app.py
```

Visit http://localhost:8000

## Customization

See **[CUSTOMIZATION.md](CUSTOMIZATION.md)** for a complete step-by-step checklist.

**Quick customization:**

1. **Site Info** (`.env`): Update SITE_NAME, SITE_PHONE, SITE_EMAIL, SITE_ADDRESS
2. **Colors** (`app/static/css/input.css`): Customize primary/secondary color palettes
3. **Content** (`app/templates/index.html`): Replace TODO placeholders with your content
4. **Images** (`app/static/images/`): Add favicon, logo, og-image.jpg

## Development Commands

```bash
# Run development server
python app.py

# Run tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html

# Lint code
ruff check .

# Format code
ruff format .

# Regenerate Tailwind CSS (after changing colors)
./tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify

# Run pre-commit hooks manually
pre-commit run --all-files
```

## Email Configuration

This template uses Zoho EU SMTP by default. You can use any SMTP provider.

### Zoho Setup (Recommended)

1. Create Zoho account at https://www.zoho.eu/mail/
2. Enable 2FA in Account Settings
3. Generate App Password:
   - Go to https://accounts.zoho.eu/home#security/application-specific-passwords
   - Select "Mail" as application type
   - Copy the generated password
4. Update `.env`:
   ```
   MAIL_USERNAME=your-email@yoursite.com
   MAIL_PASSWORD=your-app-password-here
   MAIL_DEFAULT_SENDER=no-reply@yoursite.com
   MAIL_RECIPIENT=contact@yoursite.com
   ```

### Gmail Setup

1. Enable 2FA on your Google account
2. Generate App Password at https://myaccount.google.com/apppasswords
3. Update `.env`:
   ```
   MAIL_SERVER=smtp.gmail.com
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-app-password-here
   ```

## Optional Features

### Enable reCAPTCHA v3

1. Get keys at https://www.google.com/recaptcha/admin (select v3)
2. Update `.env`:
   ```
   RECAPTCHA_ENABLED=True
   RECAPTCHA_SITE_KEY=your-site-key
   RECAPTCHA_SECRET_KEY=your-secret-key
   ```

### Enable Google Analytics

Update `.env`:
```
GA_TRACKING_ID=G-XXXXXXXXXX
```

### Reviews System

The template includes a mock reviews system. To integrate real reviews:

**Option 1: Remove Reviews**
- Delete `app/reviews.py`
- Remove reviews section from `app/templates/index.html`
- Remove import from `app/routes.py`

**Option 2: Use Real API**
- Edit `app/reviews.py`
- Replace MOCK_REVIEWS with your API integration
- See comments in file for guidance

## Deployment

### Deploy to Render.com

1. Push code to GitHub
2. Create account at https://render.com
3. Create new Web Service
4. Connect your repository
5. Render will detect `render.yaml` automatically
6. Set environment variables in Render dashboard
7. Deploy!

### Environment Variables (Production)

Set these in Render dashboard:
- `SECRET_KEY` (auto-generated)
- `MAIL_USERNAME`
- `MAIL_PASSWORD`
- `MAIL_DEFAULT_SENDER`
- `MAIL_RECIPIENT`
- `SITE_PHONE`
- `SITE_NAME` (if different from render.yaml)
- `BASE_URL` (your production domain)

## Project Structure

```
flask-portfolio-template/
├── app/
│   ├── __init__.py          # App factory, extensions, security
│   ├── forms.py              # WTForms form classes
│   ├── email.py              # Email service (dual flow)
│   ├── routes.py             # Blueprint with all routes
│   ├── reviews.py            # Mock reviews system
│   ├── logging_config.py     # AI-optimized logging
│   ├── static/
│   │   ├── css/              # Tailwind CSS
│   │   └── images/           # Images and assets
│   └── templates/
│       ├── base.html         # Base template with SEO
│       ├── index.html        # Homepage
│       ├── errors/           # Error pages (404, 500)
│       └── email/            # Email templates
├── tests/                    # Pytest test suite
├── config.py                 # Environment configurations
├── requirements.txt          # Production dependencies
├── requirements-dev.txt      # Dev dependencies
├── .env.example              # Environment template
├── render.yaml               # Deployment config
├── wsgi.py                   # Production entry point
└── app.py                    # Development entry point
```

## Troubleshooting

### Email not sending

- Verify MAIL_USERNAME and MAIL_PASSWORD are set correctly
- Use App Password, not regular password
- Check SMTP server and port (Zoho: smtp.zoho.eu:587)
- Check Flask logs for detailed error messages

### CSRF errors

- Ensure forms include `{{ form.hidden_tag() }}`
- Check that SECRET_KEY is set and consistent
- CSRF is disabled in testing environment

### Rate limiting issues

- In-memory storage resets on app restart
- Not shared across multiple Gunicorn workers
- For production scale, consider Redis-based solution

## License

This template is provided as-is for use in your own projects. Customize and deploy as needed!

## Credits

This template was extracted from a production Flask website. All business-specific code has been replaced with generic placeholders.
