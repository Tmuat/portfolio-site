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

    def test_theme_toggle_container_hidden(self, client):
        """Theme toggle container should be hidden in DOM for MVP."""
        response = client.get("/")
        html = response.data.decode("utf-8")
        # Container exists but has hidden class
        assert "theme-toggle-container" in html
        assert "theme-toggle-wrapper" in html
        assert 'theme-toggle-container fixed top-6 right-6 z-50 hidden' in html

    def test_theme_buttons_exist_but_hidden(self, client):
        """Theme buttons should exist in DOM but be hidden for MVP."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        # Buttons still in DOM (preserved for future restoration)
        assert 'data-theme-toggle="minimal"' in html
        assert 'data-theme-toggle="modern"' in html
        assert 'data-theme-toggle="tech"' in html
        # Container is hidden
        assert 'theme-toggle-container fixed top-6 right-6 z-50 hidden' in html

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


class TestSchemeSwitcherUI:
    """Test color scheme switcher (light/dark mode) UI elements."""

    def test_scheme_switcher_container_present(self, client):
        """Scheme toggle container should be present on homepage."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"scheme-toggle-container" in response.data
        assert b"scheme-toggle-btn" in response.data

    def test_scheme_toggle_button_has_data_attribute(self, client):
        """Scheme toggle button should have data-scheme-toggle attribute."""
        response = client.get("/")
        html = response.data.decode("utf-8")
        assert 'data-scheme-toggle="toggle"' in html

    def test_scheme_toggle_has_sun_and_moon_icons(self, client):
        """Scheme toggle should have both sun and moon icons."""
        response = client.get("/")
        html = response.data.decode("utf-8")
        assert "fa-sun" in html
        assert "fa-moon" in html

    def test_scheme_toggle_has_aria_label(self, client):
        """Scheme toggle button should have proper ARIA label."""
        response = client.get("/")
        html = response.data.decode("utf-8")
        assert 'aria-label="Toggle Light/Dark Mode"' in html

    def test_scheme_toggle_positioned_top_left(self, client):
        """Scheme toggle should be positioned in top-left corner."""
        response = client.get("/")
        html = response.data.decode("utf-8")
        # Check for positioning classes in scheme toggle container
        assert 'class="scheme-toggle-container fixed top-6 left-6' in html


class TestSchemeSwitcherJavaScript:
    """Test scheme switcher JavaScript content."""

    def test_js_defines_scheme_constants(self, client):
        """JavaScript should define scheme-related constants."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "SCHEME_STORAGE_KEY" in js_content
        assert "VALID_SCHEMES" in js_content
        assert "DEFAULT_SCHEME" in js_content

    def test_js_has_correct_scheme_names(self, client):
        """JavaScript should define light and dark schemes."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert '"light"' in js_content
        assert '"dark"' in js_content

    def test_js_has_scheme_functions(self, client):
        """JavaScript should have scheme management functions."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "setScheme" in js_content
        assert "getScheme" in js_content
        assert "toggleScheme" in js_content

    def test_js_has_system_preference_detection(self, client):
        """JavaScript should detect system color scheme preference."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "prefers-color-scheme" in js_content
        assert "detectSystemScheme" in js_content

    def test_js_applies_scheme_classes(self, client):
        """JavaScript should apply scheme classes to body."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        assert "applySchemeClass" in js_content
        assert "SCHEME_CLASS_PREFIX" in js_content

    def test_js_uses_separate_storage_key_for_scheme(self, client):
        """JavaScript should use separate localStorage key for scheme."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        # Should have both portfolio-theme and portfolio-scheme
        assert 'STORAGE_KEY = "portfolio-theme"' in js_content
        assert 'SCHEME_STORAGE_KEY = "portfolio-scheme"' in js_content

    def test_js_exposes_scheme_api(self, client):
        """JavaScript should expose scheme methods in public API."""
        response = client.get("/static/js/theme-switcher.js")
        js_content = response.data.decode("utf-8")

        # Check public API return statement includes scheme methods
        assert "setScheme," in js_content or "setScheme:" in js_content
        assert "getScheme," in js_content or "getScheme:" in js_content
        assert "toggleScheme," in js_content or "toggleScheme:" in js_content


class TestSchemeSwitcherCSS:
    """Test scheme switcher CSS styles."""

    def test_scheme_css_in_input_file(self, client):
        """input.css should contain scheme switcher styles."""
        response = client.get("/static/css/input.css")
        css_content = response.data.decode("utf-8")

        assert "COLOR SCHEME SWITCHER" in css_content
        assert "scheme-toggle" in css_content

    def test_dark_mode_css_in_minimal_theme(self, client):
        """theme-minimal.css should contain dark mode styles."""
        response = client.get("/static/css/theme-minimal.css")
        css_content = response.data.decode("utf-8")

        assert "DARK MODE SCHEME" in css_content
        assert ".theme-minimal.dark" in css_content


class TestSchemeSwitcherIntegration:
    """Integration tests for scheme switcher with theme switcher."""

    def test_both_switchers_present_on_page(self, client):
        """Both theme and scheme switchers should be present."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        assert "theme-toggle-container" in html
        assert "scheme-toggle-container" in html

    def test_theme_switcher_in_top_right_hidden(self, client):
        """Theme switcher should be in top-right corner but hidden for MVP."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        assert 'class="theme-toggle-container fixed top-6 right-6 z-50 hidden"' in html

    def test_scheme_toggle_remains_visible(self, client):
        """Color scheme toggle (light/dark) should remain visible for MVP."""
        response = client.get("/")
        html = response.data.decode("utf-8")

        # Scheme toggle should be present WITHOUT hidden class
        assert "scheme-toggle-container" in html
        assert 'class="scheme-toggle-container fixed top-6 left-6 z-50"' in html
        assert 'data-scheme-toggle="toggle"' in html

    def test_scheme_switcher_only_visible_on_minimal(self, client):
        """Scheme switcher should only be visible on minimal theme."""
        response = client.get("/static/css/input.css")
        css_content = response.data.decode("utf-8")

        # Should hide scheme toggle on modern and tech themes
        assert ".theme-modern .scheme-toggle-container" in css_content
        assert ".theme-tech .scheme-toggle-container" in css_content
        assert "hidden" in css_content
