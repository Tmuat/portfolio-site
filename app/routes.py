"""
Route handlers for Flask Portfolio Template.

Defines all URL routes and their corresponding view functions.
"""

import random

import requests
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app import check_rate_limit, content
from app.email import send_contact_email
from app.forms import ContactForm
from app.reviews import get_cached_reviews

# Create blueprint
bp = Blueprint("main", __name__)


def get_portfolio_context(form, recaptcha_enabled=False, recaptcha_site_key=""):
    """
    Get common template context for portfolio pages.

    Returns a dictionary with portfolio content data and form/review data.

    Args:
        form: ContactForm instance
        recaptcha_enabled: Whether reCAPTCHA is enabled
        recaptcha_site_key: reCAPTCHA site key

    Returns:
        Dictionary with template context variables
    """
    reviews_data = get_cached_reviews()

    return {
        "form": form,
        # Portfolio content
        "personal_info": content.PERSONAL_INFO,
        "services": content.SERVICES,
        "skills": content.SKILLS,
        "projects": content.get_featured_projects(),
        "sections": content.SECTIONS,
        "cta_buttons": content.CTA_BUTTONS,
        "social_links": content.get_social_links_active(),
        # Reviews
        "reviews": get_filtered_random_reviews(reviews_data),
        "average_rating": reviews_data.get("rating", 0),
        "review_count": reviews_data.get("user_ratings_total", 0),
        # reCAPTCHA
        "recaptcha_enabled": recaptcha_enabled,
        "recaptcha_site_key": recaptcha_site_key,
    }


def get_filtered_random_reviews(reviews_data: dict, count: int = 3) -> list:
    """
    Filter reviews to 4+ stars and return random selection.

    Args:
        reviews_data: Dictionary containing reviews list from get_cached_reviews()
        count: Number of reviews to return (default: 3)

    Returns:
        List of randomly selected reviews with 4+ star ratings
    """
    all_reviews = reviews_data.get("reviews", [])

    # Filter to only 4 and 5 star reviews
    filtered_reviews = [review for review in all_reviews if review.get("rating", 0) >= 4]

    # If we have fewer reviews than requested, return all filtered reviews
    if len(filtered_reviews) <= count:
        return filtered_reviews

    # Randomly select the requested number of reviews
    return random.sample(filtered_reviews, count)


def verify_recaptcha(token: str, remote_ip: str) -> tuple[bool, float, str]:
    """
    Verify reCAPTCHA v3 token with Google's API.

    Args:
        token: The reCAPTCHA token from the frontend
        remote_ip: The user's IP address

    Returns:
        Tuple of (success: bool, score: float, action: str)
        - success: True if verification passed
        - score: reCAPTCHA score (0.0-1.0, higher is more human-like)
        - action: The action name from the token
    """
    secret_key = current_app.config.get("RECAPTCHA_SECRET_KEY")

    if not secret_key:
        current_app.logger.error("AI_RECAPTCHA_CONFIG_ERROR: RECAPTCHA_SECRET_KEY not configured")
        return False, 0.0, ""

    try:
        # Call Google's reCAPTCHA verification API
        response = requests.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret_key, "response": token, "remoteip": remote_ip},
            timeout=5,
        )

        result = response.json()

        success = result.get("success", False)
        score = result.get("score", 0.0)
        action = result.get("action", "")
        error_codes = result.get("error-codes", [])

        current_app.logger.info(
            f"AI_RECAPTCHA_VERIFY: reCAPTCHA verification completed "
            f"| success={success} "
            f"| score={score} "
            f"| action={action} "
            f"| remote_ip={remote_ip}"
        )

        if error_codes:
            current_app.logger.warning(
                f"AI_RECAPTCHA_ERROR: reCAPTCHA returned error codes "
                f"| error_codes={error_codes} "
                f"| remote_ip={remote_ip}"
            )

        return success, score, action

    except requests.exceptions.RequestException as e:
        current_app.logger.error(
            f"AI_RECAPTCHA_REQUEST_ERROR: Failed to verify reCAPTCHA "
            f"| error={str(e)} "
            f"| remote_ip={remote_ip}",
            exc_info=True,
        )
        # On API failure, allow submission (fail open to prevent blocking legitimate users)
        # Return "submit" action to bypass action validation
        return True, 0.5, "submit"

    except Exception as e:
        current_app.logger.error(
            f"AI_RECAPTCHA_UNEXPECTED_ERROR: Unexpected error during reCAPTCHA verification "
            f"| error_type={type(e).__name__} "
            f"| error={str(e)} "
            f"| remote_ip={remote_ip}",
            exc_info=True,
        )
        # On unexpected error, allow submission (fail open)
        # Return "submit" action to bypass action validation
        return True, 0.5, "submit"


@bp.route("/", methods=["GET", "POST"])
def index() -> str:
    """
    Homepage route handler.

    Displays the main homepage with contact form.
    Handles GET requests to display the form and POST requests to submit it.
    Supports HTMX for AJAX form submission without page reload.

    Returns:
        Rendered homepage template or partial form HTML for HTMX requests
    """
    form = ContactForm()
    is_htmx = request.headers.get('HX-Request') == 'true'

    if form.validate_on_submit():
        # Get client IP address for rate limiting
        client_ip = request.remote_addr or "unknown"

        current_app.logger.info(
            f"AI_FORM_SUBMIT_ATTEMPT: Contact form submission started "
            f"| client_ip={client_ip} "
            f"| is_htmx={is_htmx} "
            f"| form_valid=True"
        )

        # Verify reCAPTCHA if enabled
        if current_app.config.get("RECAPTCHA_ENABLED"):
            recaptcha_token = request.form.get("recaptcha_token", "")

            if not recaptcha_token:
                flash(
                    "Security verification failed. Please try again.",
                    "error",
                )
                current_app.logger.warning(
                    f"AI_RECAPTCHA_MISSING: reCAPTCHA token not provided | client_ip={client_ip}"
                )
                # Return appropriate response based on request type
                if is_htmx:
                    return render_template("components/contact_form.html",
                                         form=form,
                                         recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                                         recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"))
                else:
                    context = get_portfolio_context(
                        form=form,
                        recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                        recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"),
                    )
                    return render_template("index.html", **context)

            success, score, action = verify_recaptcha(recaptcha_token, client_ip)

            # Expected action name from frontend
            expected_action = "submit"

            # reCAPTCHA v3 score threshold (0.5 is typical, 0.0 = bot, 1.0 = human)
            min_score = 0.5

            # Verify action matches to prevent token replay attacks
            if not success or score < min_score or action != expected_action:
                flash(
                    "Security verification failed. If you're human, please try again or contact us by phone.",
                    "error",
                )
                current_app.logger.warning(
                    f"AI_RECAPTCHA_FAILED: reCAPTCHA verification failed "
                    f"| client_ip={client_ip} "
                    f"| success={success} "
                    f"| score={score} "
                    f"| threshold={min_score} "
                    f"| action={action} "
                    f"| expected_action={expected_action}"
                )
                # Return appropriate response based on request type
                if is_htmx:
                    return render_template("components/contact_form.html",
                                         form=form,
                                         recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                                         recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"))
                else:
                    context = get_portfolio_context(
                        form=form,
                        recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                        recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"),
                    )
                    return render_template("index.html", **context)

            current_app.logger.info(
                f"AI_RECAPTCHA_SUCCESS: reCAPTCHA verification passed "
                f"| client_ip={client_ip} "
                f"| score={score} "
                f"| action={action}"
            )

        # Check rate limit
        rate_limit_max = current_app.config.get("RATE_LIMIT_MAX", 5)
        rate_limit_window = current_app.config.get("RATE_LIMIT_WINDOW", 3600)

        if check_rate_limit(client_ip, rate_limit_max, rate_limit_window):
            flash(
                "You have submitted too many requests. Please try again later.",
                "error",
            )
            current_app.logger.warning(
                f"AI_FORM_REJECTED: Rate limit triggered "
                f"| client_ip={client_ip} "
                f"| reason=rate_limit_exceeded"
            )
            # Return appropriate response based on request type
            if is_htmx:
                return render_template("components/contact_form.html",
                                     form=form,
                                     recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                                     recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"))
            else:
                context = get_portfolio_context(
                    form=form,
                    recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                    recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"),
                )
                return render_template("index.html", **context)

        # Prepare form data
        form_data = {
            "name": f"{form.first_name.data} {form.last_name.data}",
            "email": form.email.data,
            "phone": form.phone.data,
            "message": form.message.data,
        }

        # Send email
        try:
            send_contact_email(form_data)
            flash(
                "Thank you for your enquiry! We'll get back to you as soon as possible.",
                "success",
            )
            current_app.logger.info(
                f"AI_FORM_SUCCESS: Contact form submitted and email sent successfully "
                f"| customer_email={form_data['email']} "
                f"| customer_name={form_data['name']} "
                f"| client_ip={client_ip}"
            )

            # Return appropriate response based on request type
            if is_htmx:
                # For HTMX, re-render form with success message (form will be cleared)
                form = ContactForm(formdata=None)  # Create fresh form to clear data
                return render_template("components/contact_form.html",
                                     form=form,
                                     recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                                     recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"))
            else:
                # For normal requests, redirect to prevent form resubmission
                return redirect(url_for("main.index"))

        except ValueError as e:
            # Configuration error - add to form errors instead of flash
            form.errors.setdefault("_general", []).append(
                "Sorry, there was a problem with our email configuration. "
                "Please try calling us instead."
            )
            current_app.logger.error(
                f"AI_EMAIL_CONFIG_ERROR: Email configuration problem "
                f"| error={str(e)} "
                f"| customer_email={form_data['email']} "
                f"| action_required=check_environment_variables"
            )

        except Exception as e:
            # Email sending error - add to form errors instead of flash
            form.errors.setdefault("_general", []).append(
                "Sorry, there was a problem sending your message. "
                "Please try again or call us directly."
            )
            current_app.logger.error(
                f"AI_EMAIL_SEND_ERROR: Failed to send email "
                f"| error_type={type(e).__name__} "
                f"| error_message={str(e)} "
                f"| customer_email={form_data['email']}",
                exc_info=True,
            )

    # Log form validation errors (errors are displayed in template, not as flash messages)
    if form.errors:
        current_app.logger.warning(
            f"AI_FORM_VALIDATION_FAILED: Form contains validation errors "
            f"| errors={dict(form.errors)} "
            f"| client_ip={request.remote_addr}"
        )

    # Return appropriate response based on request type
    if is_htmx:
        # Return partial HTML for HTMX
        return render_template("components/contact_form.html",
                             form=form,
                             recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
                             recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"))
    else:
        # Render full homepage with portfolio content
        context = get_portfolio_context(
            form=form,
            recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED"),
            recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY"),
        )
        return render_template("index.html", **context)


@bp.route("/health")
def health() -> dict[str, str]:
    """
    Health check endpoint for monitoring and deployment.

    Returns:
        JSON response with status "healthy"
    """
    return {"status": "healthy"}


@bp.route("/robots.txt")
def robots_txt() -> tuple[str, int, dict[str, str]]:
    """
    Serve robots.txt file for search engine crawlers.

    Returns:
        robots.txt content with correct content type
    """
    robots_content = """User-agent: *
Allow: /

Sitemap: {base_url}/sitemap.xml
""".format(base_url=current_app.config.get("BASE_URL"))

    return robots_content, 200, {"Content-Type": "text/plain; charset=utf-8"}


@bp.route("/sitemap.xml")
def sitemap_xml() -> tuple[str, int, dict[str, str]]:
    """
    Serve sitemap.xml file for search engines.

    Returns:
        sitemap.xml content with correct content type
    """
    from datetime import datetime

    sitemap_content = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{base_url}/</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
""".format(
        base_url=current_app.config.get("BASE_URL"),
        lastmod=datetime.now().strftime("%Y-%m-%d"),
    )

    return sitemap_content, 200, {"Content-Type": "application/xml; charset=utf-8"}
