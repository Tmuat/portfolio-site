"""
Tests for configuration management.

Tests environment-specific configuration loading and settings.
"""

from config import DevelopmentConfig, ProductionConfig, TestingConfig, get_config


class TestConfigClasses:
    """Test configuration class attributes and inheritance."""

    def test_development_config(self):
        """Test development configuration settings."""
        config = DevelopmentConfig()
        assert config.DEBUG is True
        assert config.TESTING is False
        assert config.WTF_CSRF_ENABLED is True

    def test_testing_config(self):
        """Test testing configuration settings."""
        config = TestingConfig()
        assert config.TESTING is True
        assert config.DEBUG is True
        assert config.WTF_CSRF_ENABLED is False  # Disabled for testing
        assert config.MAIL_SUPPRESS_SEND is True  # No emails in tests

    def test_production_config(self):
        """Test production configuration settings."""
        config = ProductionConfig()
        assert config.DEBUG is False
        assert config.TESTING is False
        assert config.SESSION_COOKIE_SECURE is True
        assert config.PREFERRED_URL_SCHEME == "https"


class TestConfigLoading:
    """Test configuration loading from environment."""

    def test_get_config_development(self):
        """Test loading development configuration."""
        config = get_config("development")
        assert config == DevelopmentConfig

    def test_get_config_testing(self):
        """Test loading testing configuration."""
        config = get_config("testing")
        assert config == TestingConfig

    def test_get_config_production(self):
        """Test loading production configuration."""
        config = get_config("production")
        assert config == ProductionConfig

    def test_get_config_default(self):
        """Test loading default configuration."""
        config = get_config("unknown")
        assert config == DevelopmentConfig

    def test_get_config_from_env(self, monkeypatch):
        """Test loading configuration from FLASK_ENV environment variable."""
        monkeypatch.setenv("FLASK_ENV", "production")
        config = get_config()
        assert config == ProductionConfig


class TestConfigAttributes:
    """Test specific configuration attributes."""

    def test_secret_key_set(self):
        """Test that SECRET_KEY is set."""
        config = DevelopmentConfig()
        assert config.SECRET_KEY is not None
        assert len(config.SECRET_KEY) > 0

    def test_mail_settings(self):
        """Test email configuration settings."""
        config = DevelopmentConfig()
        assert config.MAIL_SERVER == "smtp.zoho.eu"
        assert config.MAIL_PORT == 587
        assert config.MAIL_USE_TLS is True

    def test_rate_limiting_defaults(self):
        """Test rate limiting default values."""
        config = DevelopmentConfig()
        assert config.RATE_LIMIT_MAX == 5
        assert config.RATE_LIMIT_WINDOW == 3600

    def test_site_info(self):
        """Test site information settings."""
        config = DevelopmentConfig()
        assert config.SITE_NAME is not None
        assert config.SITE_PHONE is not None
        assert config.SITE_EMAIL is not None

    def test_base_url(self):
        """Test base URL configuration."""
        config = DevelopmentConfig()
        assert config.BASE_URL is not None
        assert len(config.BASE_URL) > 0
        # Can be localhost for development or production domain
        assert "http" in config.BASE_URL

    def test_csp_policy(self):
        """Test Content Security Policy is set."""
        config = DevelopmentConfig()
        assert config.CSP_POLICY is not None
        assert "default-src" in config.CSP_POLICY
