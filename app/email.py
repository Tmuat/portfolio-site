"""
Email service for Flask Portfolio Template.

Handles sending contact form notifications and customer confirmations.
Implements dual email flow: business notification + customer confirmation.
"""

from datetime import datetime
from typing import Any

from flask import current_app, render_template
from flask_mail import Message

from app import mail


def send_contact_email(form_data: dict[str, Any]) -> bool:
    """
    Send both business notification and customer confirmation emails.

    This function implements a dual email flow:
    1. Business notification to MAIL_RECIPIENT (critical - must succeed)
    2. Customer confirmation to customer email (best-effort)

    Args:
        form_data: Dictionary containing form data with keys:
                  - name: Customer name
                  - email: Customer email
                  - phone: Customer phone number
                  - message: Customer message

    Returns:
        True if business notification sent successfully, False otherwise
        Customer confirmation failure is logged but doesn't fail the operation

    Raises:
        Exception: If email configuration is missing or business email sending fails
    """
    try:
        current_app.logger.info(
            f"AI_EMAIL_START: Preparing to send contact form emails "
            f"| customer_email={form_data['email']} "
            f"| customer_name={form_data['name']}"
        )

        # Validate email configuration
        _validate_email_configuration()

        # Send business notification email (critical - must succeed)
        _send_business_notification(form_data)

        # Send customer confirmation email (best-effort - failure is logged but not critical)
        _send_customer_confirmation(form_data)

        return True

    except ValueError as e:
        # Configuration errors
        current_app.logger.error(
            f"AI_EMAIL_VALUE_ERROR: Configuration validation failed "
            f"| error={str(e)} "
            f"| customer_email={form_data.get('email', 'unknown')}"
        )
        raise

    except Exception as e:
        # Email sending errors
        current_app.logger.error(
            f"AI_EMAIL_SMTP_ERROR: SMTP operation failed "
            f"| error_type={type(e).__name__} "
            f"| error_message={str(e)} "
            f"| customer_email={form_data.get('email', 'unknown')} "
            f"| mail_server={current_app.config.get('MAIL_SERVER')}",
            exc_info=True,
        )
        raise


def _validate_email_configuration() -> None:
    """
    Validate that email configuration is properly set up.

    Raises:
        ValueError: If configuration is invalid
    """
    if not current_app.config.get("MAIL_USERNAME"):
        current_app.logger.error(
            "AI_EMAIL_CONFIG_MISSING: MAIL_USERNAME not set "
            "| action_required=set_environment_variable "
            "| variable=MAIL_USERNAME"
        )
        raise ValueError("Email configuration is incomplete - MAIL_USERNAME not set")

    recipient = current_app.config.get("MAIL_RECIPIENT")
    if not recipient:
        current_app.logger.error(
            "AI_EMAIL_CONFIG_MISSING: MAIL_RECIPIENT not set "
            "| action_required=set_environment_variable "
            "| variable=MAIL_RECIPIENT"
        )
        raise ValueError("Email recipient not configured")


def _send_business_notification(form_data: dict[str, Any]) -> None:
    """
    Send business notification email to MAIL_RECIPIENT.

    Email details:
    - To: MAIL_RECIPIENT (configured in environment)
    - From: MAIL_DEFAULT_SENDER (no-reply alias)
    - Reply-To: Customer email (for easy replies)

    Args:
        form_data: Customer form data

    Raises:
        Exception: If email sending fails
    """
    recipient = current_app.config.get("MAIL_RECIPIENT")
    subject = f"New Enquiry from {form_data['name']}"

    # Render HTML email template
    html_body = render_template(
        "email/contact_notification.html",
        name=form_data["name"],
        email=form_data["email"],
        phone=form_data["phone"],
        message=form_data["message"],
        timestamp=datetime.now().strftime("%d/%m/%Y at %H:%M"),
    )

    # Create plain text fallback
    text_body = f"""
New Contact Form Submission

Received: {datetime.now().strftime("%d/%m/%Y at %H:%M")}

Customer Details:
-----------------
Name: {form_data["name"]}
Email: {form_data["email"]}
Phone: {form_data["phone"]}

Message:
--------
{form_data["message"]}

---
This email was sent from your website contact form.
Reply directly to this email to respond to the customer.
    """.strip()

    # Create message
    msg = Message(
        subject=subject,
        sender=current_app.config.get("MAIL_DEFAULT_SENDER"),
        recipients=[recipient],
        reply_to=form_data["email"],  # Allow direct reply to customer
    )

    msg.body = text_body
    msg.html = html_body

    # Send email
    mail.send(msg)

    current_app.logger.info(
        f"AI_EMAIL_BUSINESS_SUCCESS: Business notification sent successfully "
        f"| recipient={recipient} "
        f"| customer_email={form_data['email']} "
        f"| subject={subject} "
        f"| mail_server={current_app.config.get('MAIL_SERVER')}"
    )


def _send_customer_confirmation(form_data: dict[str, Any]) -> None:
    """
    Send customer confirmation email to acknowledge their enquiry.

    Email details:
    - To: Customer email
    - From: MAIL_DEFAULT_SENDER (no-reply alias)
    - Reply-To: MAIL_RECIPIENT (for customer replies)

    This is a best-effort operation. Failures are logged but don't fail the main flow.

    Args:
        form_data: Customer form data
    """
    try:
        customer_email = form_data["email"]
        customer_name = form_data["name"].split()[0]  # Use first name only
        site_name = current_app.config.get("SITE_NAME", "Our Team")
        subject = f"Thank you for your enquiry - {site_name}"

        # Render HTML email template
        html_body = render_template(
            "email/customer_confirmation.html",
            name=customer_name,
            message=form_data["message"],
            site_name=site_name,
            site_phone=current_app.config.get("SITE_PHONE"),
            site_email=current_app.config.get("SITE_EMAIL"),
            site_address=current_app.config.get("SITE_ADDRESS"),
            base_url=current_app.config.get("BASE_URL"),
        )

        # Create plain text fallback
        text_body = f"""
Hi {customer_name},

Thank you for contacting {site_name}. We have received your enquiry and will get back to you as soon as possible.

EXPECTED RESPONSE TIME:
We aim to respond to all enquiries within 24 hours during business days.

YOUR MESSAGE:
{form_data["message"]}

NEED TO REACH US URGENTLY?
Phone: {current_app.config.get("SITE_PHONE")}
Email: {current_app.config.get("SITE_EMAIL")}
Website: {current_app.config.get("BASE_URL")}

---
This is an automated confirmation email. Please do not reply to this email.
If you need to contact us, please use the phone number or email address above.

{site_name} | {current_app.config.get("SITE_ADDRESS")}
        """.strip()

        # Create message with reply-to set to business email
        msg = Message(
            subject=subject,
            sender=current_app.config.get("MAIL_DEFAULT_SENDER"),
            recipients=[customer_email],
            reply_to=current_app.config.get("MAIL_RECIPIENT"),  # Replies go to business
        )

        msg.body = text_body
        msg.html = html_body

        # Send email
        mail.send(msg)

        current_app.logger.info(
            f"AI_EMAIL_CUSTOMER_SUCCESS: Customer confirmation sent successfully "
            f"| customer_email={customer_email} "
            f"| customer_name={form_data['name']} "
            f"| subject={subject}"
        )

    except Exception as e:
        # Log error but don't fail the operation
        # Business notification is critical, customer confirmation is best-effort
        current_app.logger.warning(
            f"AI_EMAIL_CUSTOMER_FAILED: Customer confirmation failed "
            f"| error_type={type(e).__name__} "
            f"| error_message={str(e)} "
            f"| customer_email={form_data.get('email', 'unknown')} "
            f"| note=business_notification_succeeded_this_is_non_critical",
            exc_info=True,
        )


def validate_email_config() -> tuple[bool, str]:
    """
    Validate that email configuration is properly set up.

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if configuration is valid, False otherwise
        - error_message: Error message if invalid, empty string if valid
    """
    if not current_app.config.get("MAIL_USERNAME"):
        return False, "MAIL_USERNAME not configured"

    if not current_app.config.get("MAIL_PASSWORD"):
        return False, "MAIL_PASSWORD not configured"

    if not current_app.config.get("MAIL_RECIPIENT"):
        return False, "MAIL_RECIPIENT not configured"

    return True, ""


def sanitize_email_content(content: str) -> str:
    """
    Sanitize email content to prevent email injection attacks.

    Args:
        content: Raw content string

    Returns:
        Sanitized content string
    """
    # Remove any newline characters that could be used for header injection
    content = content.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")

    # Remove any suspicious email header patterns (case-insensitive)
    dangerous_patterns = [
        ("Content-Type:", ""),
        ("MIME-Version:", ""),
        ("Content-Transfer-Encoding:", ""),
        ("bcc:", ""),
        ("cc:", ""),
    ]

    for pattern, replacement in dangerous_patterns:
        # Case-insensitive replacement
        import re

        content = re.sub(re.escape(pattern), replacement, content, flags=re.IGNORECASE)

    return content.strip()
