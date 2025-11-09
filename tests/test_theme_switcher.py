"""
Tests for theme switcher functionality.

Tests verify that:
- Theme switcher JavaScript is loaded
- Theme toggle UI is present on pages
- Toggle buttons have correct data attributes
- Base template includes theme styles
"""



class TestThemeSwitcherUI:
    """Test theme switcher UI elements in templates."""

    def test_theme_switcher_js_loaded(self, client):
        """Theme switcher JavaScript should be loaded in base template."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"theme-switcher.js" in response.data

    def test_theme_toggle_container_present(self, client):
        """Theme toggle container should be present on homepage."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"theme-toggle-container" in response.data
        assert b"theme-toggle-wrapper" in response.data

    def test_all_three_theme_buttons_present(self, client):
        """All three theme toggle buttons should be present."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        # Check for all three theme buttons
        assert 'data-theme-toggle="minimal"' in html
        assert 'data-theme-toggle="modern"' in html
        assert 'data-theme-toggle="tech"' in html

    def test_theme_buttons_have_labels(self, client):
        """Theme buttons should have descriptive labels."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        assert "Minimal" in html
        assert "Modern" in html
        assert "Tech" in html

    def test_theme_buttons_have_icons(self, client):
        """Theme buttons should have Font Awesome icons."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        # Check for icon classes
        assert "fa-feather-pointed" in html  # Minimal icon
        assert "fa-wand-magic-sparkles" in html  # Modern icon
        assert "fa-terminal" in html  # Tech icon

    def test_theme_buttons_have_aria_labels(self, client):
        """Theme buttons should have proper ARIA labels for accessibility."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        assert 'aria-label="Minimal Theme"' in html
        assert 'aria-label="Modern Theme"' in html
        assert 'aria-label="Tech Theme"' in html

    def test_theme_toggle_has_role_group(self, client):
        """Theme toggle wrapper should have role=group for accessibility."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        assert 'role="group"' in html
        assert 'aria-label="Theme Switcher"' in html


class TestThemeSwitcherCSS:
    """Test that theme CSS is compiled and loaded."""

    def test_tailwind_css_loaded(self, client):
        """Tailwind CSS with custom theme styles should be loaded."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"tailwind.css" in response.data

    def test_theme_css_file_exists(self, client):
        """Compiled tailwind.css file should exist and be accessible."""
        response = client.get("/static/css/tailwind.css")
        assert response.status_code == 200
        assert len(response.data) > 0  # File is not empty

    def test_theme_js_file_exists(self, client):
        """Theme switcher JavaScript file should exist and be accessible."""
        response = client.get("/static/js/theme-switcher.js")
        assert response.status_code == 200
        assert b"ThemeSwitcher" in response.data
        assert b"setTheme" in response.data
        assert b"getTheme" in response.data


class TestThemeSwitcherJavaScript:
    """Test theme switcher JavaScript content."""

    def test_js_defines_theme_switcher_object(self, client):
        """JavaScript should define ThemeSwitcher object."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "ThemeSwitcher" in js_content
        assert "const VALID_THEMES" in js_content

    def test_js_has_correct_theme_names(self, client):
        """JavaScript should define all three valid themes."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert '"minimal"' in js_content
        assert '"modern"' in js_content
        assert '"tech"' in js_content

    def test_js_uses_local_storage(self, client):
        """JavaScript should use localStorage for persistence."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "localStorage" in js_content
        assert "STORAGE_KEY" in js_content

    def test_js_has_init_function(self, client):
        """JavaScript should have init function."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "function init()" in js_content
        assert "ThemeSwitcher.init()" in js_content

    def test_js_auto_initializes_on_dom_ready(self, client):
        """JavaScript should auto-initialize on DOMContentLoaded."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "DOMContentLoaded" in js_content


class TestThemeSwitcherIntegration:
    """Integration tests for theme switcher."""

    def test_health_endpoint_still_works(self, client):
        """Health endpoint should still work with theme switcher."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json["status"] == "healthy"

    def test_homepage_renders_with_theme_switcher(self, client):
        """Homepage should render successfully with theme switcher."""
        response = client.get("/")
        assert response.status_code == 200
        # Should have both theme switcher and existing content
        assert b"theme-toggle" in response.data
        assert b"<form" in response.data  # Contact form still present
