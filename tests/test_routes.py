"""
Tests for route handlers and views.

Tests homepage, form submission, error handling, and utility routes.
"""

from flask.testing import FlaskClient


class TestHomepageRoute:
    """Test homepage GET and POST requests."""

    def test_homepage_loads(self, client: FlaskClient):
        """Test homepage loads successfully."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"Joe Adams Gutters" in response.data
        assert b"Professional Gutter Cleaning" in response.data

    def test_homepage_contains_form(self, client: FlaskClient):
        """Test homepage contains contact form."""
        response = client.get("/")
        assert b"<form" in response.data
        assert b'name="first_name"' in response.data
        assert b'name="last_name"' in response.data
        assert b'name="email"' in response.data
        assert b'name="phone"' in response.data
        assert b'name="message"' in response.data

    def test_homepage_contains_services(self, client: FlaskClient):
        """Test homepage displays services."""
        response = client.get("/")
        assert b"Gutter Cleaning" in response.data
        assert b"Gutter Repair" in response.data
        assert b"Gutter Installation" in response.data


class TestFormSubmission:
    """Test contact form submission."""

    def test_form_submission_with_valid_data(self, client: FlaskClient, valid_form_data, mock_mail):
        """Test successful form submission with valid data."""
        response = client.post("/", data=valid_form_data, follow_redirects=True)
        assert response.status_code == 200
        assert b"Thank you for your enquiry" in response.data

    def test_form_submission_with_invalid_data(self, client: FlaskClient, invalid_form_data):
        """Test form submission fails with invalid data."""
        response = client.post("/", data=invalid_form_data)
        assert response.status_code == 200
        # Should stay on the same page with errors
        assert b"<form" in response.data

    def test_form_submission_missing_fields(self, client: FlaskClient):
        """Test form submission fails with missing required fields."""
        data = {}
        response = client.post("/", data=data)
        assert response.status_code == 200
        # Form should show validation errors
        assert b"<form" in response.data


class TestRateLimiting:
    """Test rate limiting functionality."""

    def test_rate_limiting_blocks_excessive_requests(
        self, client: FlaskClient, valid_form_data, mock_mail
    ):
        """Test rate limiting blocks after maximum requests."""
        # Submit form multiple times (more than rate limit)
        for _ in range(6):  # Rate limit is 5
            response = client.post("/", data=valid_form_data, follow_redirects=True)

        # Last request should show rate limit error
        assert response.status_code == 200
        assert b"too many requests" in response.data or b"try again later" in response.data


class TestSecurityHeaders:
    """Test security headers are present."""

    def test_security_headers_present(self, client: FlaskClient):
        """Test that security headers are set on responses."""
        response = client.get("/")
        headers = response.headers

        # Check for key security headers
        assert "Content-Security-Policy" in headers
        assert "X-Content-Type-Options" in headers
        assert headers["X-Content-Type-Options"] == "nosniff"
        assert "X-Frame-Options" in headers
        assert headers["X-Frame-Options"] == "DENY"
        assert "X-XSS-Protection" in headers

    def test_csp_header_configured(self, client: FlaskClient):
        """Test Content Security Policy header is properly configured."""
        response = client.get("/")
        csp = response.headers.get("Content-Security-Policy")
        assert csp is not None
        assert "default-src" in csp


class TestHealthCheck:
    """Test health check endpoint."""

    def test_health_endpoint(self, client: FlaskClient):
        """Test health check returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json == {"status": "healthy"}


class TestRobotsTxt:
    """Test robots.txt route."""

    def test_robots_txt(self, client: FlaskClient):
        """Test robots.txt is served correctly."""
        response = client.get("/robots.txt")
        assert response.status_code == 200
        assert response.content_type == "text/plain; charset=utf-8"
        assert b"User-agent:" in response.data
        assert b"Sitemap:" in response.data


class TestSitemapXml:
    """Test sitemap.xml route."""

    def test_sitemap_xml(self, client: FlaskClient):
        """Test sitemap.xml is served correctly."""
        response = client.get("/sitemap.xml")
        assert response.status_code == 200
        assert response.content_type == "application/xml; charset=utf-8"
        assert b"<?xml version" in response.data
        assert b"<urlset" in response.data
        assert b"<url>" in response.data


class TestErrorHandlers:
    """Test error handler pages."""

    def test_404_error_handler(self, client: FlaskClient):
        """Test 404 error page is displayed."""
        response = client.get("/nonexistent-page")
        assert response.status_code == 404
        assert b"404" in response.data or b"Page Not Found" in response.data

    def test_404_page_has_navigation(self, client: FlaskClient):
        """Test 404 page includes navigation back to homepage."""
        response = client.get("/nonexistent-page")
        assert b"Homepage" in response.data or b"Go to" in response.data


class TestTemplateContext:
    """Test template context variables."""

    def test_site_info_in_context(self, client: FlaskClient):
        """Test business information is available in templates."""
        response = client.get("/")
        assert b"Joe Adams" in response.data
        assert b"Fareham" in response.data

    def test_current_year_in_footer(self, client: FlaskClient):
        """Test current year is displayed in footer."""
        from datetime import datetime

        response = client.get("/")
        current_year = str(datetime.now().year)
        assert current_year.encode() in response.data
