# Customization Checklist

Use this checklist when creating a new site from this template.

## 1. Environment Variables (.env)

- [ ] Copy `.env.example` to `.env`
- [ ] `SECRET_KEY` - Generate: `python -c 'import secrets; print(secrets.token_hex(32))'`
- [ ] `SITE_NAME` - Your site/business name
- [ ] `SITE_PHONE` - Your contact phone number
- [ ] `SITE_EMAIL` - Your contact email address
- [ ] `SITE_ADDRESS` - Your physical address or location
- [ ] `BASE_URL` - Your production domain (for development: http://localhost:8000)
- [ ] `MAIL_USERNAME` - SMTP email address for sending
- [ ] `MAIL_PASSWORD` - SMTP app password (NOT regular password)
- [ ] `MAIL_DEFAULT_SENDER` - From address (usually no-reply@yoursite.com)
- [ ] `MAIL_RECIPIENT` - Where to receive contact form submissions

## 2. Theme Colors (app/static/css/input.css)

- [ ] Update `--color-primary-*` values (currently blue)
- [ ] Update `--color-secondary-*` values (currently gray)
- [ ] Regenerate Tailwind: `./tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify`
- [ ] Test colors on your site

**Color Palette Tools:**
- [Coolors.co](https://coolors.co/) - Generate color schemes
- [Tailwind Color Generator](https://uicolors.app/create) - Create Tailwind palettes

## 3. Branding & Content

### Images
- [ ] Replace `app/static/favicon.svg` with your logo/icon
- [ ] Generate `app/static/favicon.ico` from SVG (use [Favicon.io](https://favicon.io/))
- [ ] Create Open Graph image at `app/static/images/og-image.jpg` (1200x630px)
- [ ] Add your logo to `app/static/images/logo.png`

### Homepage (app/templates/index.html)
- [ ] Update hero section heading and text
- [ ] Replace "TODO" placeholders with your content
- [ ] Add/remove sections as needed
- [ ] Update navigation links
- [ ] Customize contact form description

### Email Templates
- [ ] Customize `app/templates/email/contact_notification.html`
  - Update footer branding
  - Adjust colors if needed
- [ ] Customize `app/templates/email/customer_confirmation.html`
  - Update "Expected Response Time" text
  - Update footer branding
  - Adjust colors to match your brand

## 4. SEO & Meta Tags (app/templates/base.html)

- [ ] Update page title template
- [ ] Write site description (155 characters max)
- [ ] Add relevant keywords
- [ ] Update Open Graph title and description
- [ ] Update Twitter Card title and description
- [ ] Verify og-image.jpg path is correct
- [ ] Add Google Analytics ID (optional)

## 5. Email Configuration

Choose your email provider and configure:

### Zoho (Recommended - EU compliant)
- [ ] Create account at https://www.zoho.eu/mail/
- [ ] Enable 2FA
- [ ] Generate App Password
- [ ] Update `.env` with Zoho credentials
- [ ] Test email sending

### Gmail
- [ ] Enable 2FA on Google account
- [ ] Generate App Password
- [ ] Update `MAIL_SERVER=smtp.gmail.com` in `.env`
- [ ] Update `.env` with Gmail credentials
- [ ] Test email sending

### Other SMTP Provider
- [ ] Get SMTP server details
- [ ] Update `MAIL_SERVER` and `MAIL_PORT` in `.env`
- [ ] Update credentials in `.env`
- [ ] Test email sending

## 6. Optional Features

### reCAPTCHA v3 (Recommended for production)
- [ ] Get keys at https://www.google.com/recaptcha/admin
- [ ] Select "reCAPTCHA v3" when creating
- [ ] Update `.env`:
  ```
  RECAPTCHA_ENABLED=True
  RECAPTCHA_SITE_KEY=your-site-key
  RECAPTCHA_SECRET_KEY=your-secret-key
  ```
- [ ] Verify reCAPTCHA badge appears on form
- [ ] Test form submission

### Google Analytics
- [ ] Create GA4 property at https://analytics.google.com
- [ ] Copy Measurement ID (starts with G-)
- [ ] Update `GA_TRACKING_ID` in `.env`
- [ ] Verify tracking in GA Real-Time reports

### Reviews System

**Option A: Remove Reviews (if not needed)**
- [ ] Delete `app/reviews.py`
- [ ] Remove reviews section from `app/templates/index.html`
- [ ] Remove `from app.reviews import get_cached_reviews` from `app/routes.py`
- [ ] Remove reviews-related code from index route

**Option B: Keep Mock Reviews**
- [ ] Customize review content in `app/reviews.py` → `MOCK_REVIEWS`
- [ ] Update review count and average rating
- [ ] Adjust displayed reviews count (default: 3)

**Option C: Integrate Real Reviews**
- [ ] Follow instructions in `app/reviews.py`
- [ ] Add API credentials to `config.py`
- [ ] Implement API integration
- [ ] Test review fetching and caching

## 7. Rate Limiting

- [ ] Review default rate limits (5 submissions per hour)
- [ ] Adjust `RATE_LIMIT_MAX` if needed
- [ ] Adjust `RATE_LIMIT_WINDOW` if needed
- [ ] Consider Redis-based rate limiting for production with multiple workers

## 8. Deployment (render.yaml)

- [ ] Update `name` field (your-site-name)
- [ ] Update `BASE_URL` with your production domain
- [ ] Update `SITE_*` values
- [ ] Uncomment and update `domains` section
- [ ] Review Python version
- [ ] Review plan tier (starter is free)
- [ ] Choose appropriate region

## 9. Testing

### Local Testing
- [ ] Run all tests: `pytest`
- [ ] Check test coverage: `pytest --cov=app --cov-report=html`
- [ ] Fix any failing tests
- [ ] Run linting: `ruff check .`
- [ ] Run formatting: `ruff format .`
- [ ] Run pre-commit hooks: `pre-commit run --all-files`

### Manual Testing
- [ ] Test contact form submission
- [ ] Verify business notification email received
- [ ] Verify customer confirmation email received
- [ ] Test with invalid form data
- [ ] Test rate limiting (submit 6 times quickly)
- [ ] Test reCAPTCHA validation (if enabled)
- [ ] Test error pages (404, 500)
- [ ] Test on mobile devices
- [ ] Test in different browsers

### Performance Testing
- [ ] Run PageSpeed Insights: https://pagespeed.web.dev/
- [ ] Optimize images if needed
- [ ] Check page load times

## 10. Production Deployment

- [ ] Push code to GitHub/GitLab
- [ ] Create Render.com account
- [ ] Create new Web Service
- [ ] Connect repository
- [ ] Verify `render.yaml` detected
- [ ] Set environment variables in Render dashboard:
  - [ ] `MAIL_USERNAME`
  - [ ] `MAIL_PASSWORD`
  - [ ] `MAIL_DEFAULT_SENDER`
  - [ ] `MAIL_RECIPIENT`
  - [ ] `SITE_PHONE`
  - [ ] `RECAPTCHA_SITE_KEY` (if using)
  - [ ] `RECAPTCHA_SECRET_KEY` (if using)
  - [ ] `GA_TRACKING_ID` (if using)
- [ ] Deploy!
- [ ] Monitor deployment logs
- [ ] Check health endpoint: `https://yoursite.com/health`
- [ ] Test contact form on production
- [ ] Configure custom domain
- [ ] Update DNS records
- [ ] Verify SSL certificate

## 11. Post-Deployment

- [ ] Test all functionality on production
- [ ] Submit sitemap to Google Search Console
- [ ] Test Open Graph tags: https://developers.facebook.com/tools/debug/
- [ ] Set up monitoring/alerts (Render provides this)
- [ ] Test email deliverability
- [ ] Check DNS records (SPF, DKIM, DMARC) for email domain

## 12. SEO Optimization

- [ ] Create `sitemap.xml` with all pages
- [ ] Submit to Google Search Console
- [ ] Submit to Bing Webmaster Tools
- [ ] Create Google Business Profile (if applicable)
- [ ] Add structured data markup (schema.org)
- [ ] Optimize meta descriptions
- [ ] Add alt text to all images

## 13. Final Checks

- [ ] Remove this CUSTOMIZATION.md file (or keep for reference)
- [ ] Update README.md with your project info
- [ ] Remove TODO comments from code
- [ ] Commit all changes
- [ ] Create git tag for v1.0.0
- [ ] Celebrate! 🎉

---

## Need Help?

- **Flask Docs**: https://flask.palletsprojects.com/
- **Tailwind Docs**: https://tailwindcss.com/docs
- **Render Docs**: https://render.com/docs
- **WTForms Docs**: https://wtforms.readthedocs.io/

## Common Issues

### Emails not sending
1. Check you're using App Password, not regular password
2. Verify SMTP server and port are correct
3. Check Flask logs for error messages
4. Test with a simple test email script first

### CSRF token errors
1. Ensure `{{ form.hidden_tag() }}` is in your form
2. Check SECRET_KEY is set in production
3. Verify cookies are enabled

### Tailwind CSS not updating
1. Make sure you regenerated: `./tailwindcss -i ... -o ...`
2. Hard refresh browser (Cmd+Shift+R / Ctrl+Shift+F5)
3. Check browser console for CSS loading errors

Good luck with your site! 🚀
