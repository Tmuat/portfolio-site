"""
Tests for rate limiting functionality (in-memory and Redis).

Tests both the InMemoryRateLimiter and RedisRateLimiter implementations
to ensure proper rate limiting across different backends.
"""

from datetime import datetime, timedelta
from unittest.mock import MagicMock, Mock, patch

import pytest
from flask import Flask

from app import InMemoryRateLimiter, RedisRateLimiter, check_rate_limit, rate_limit_storage


class TestInMemoryRateLimiter:
    """Test in-memory rate limiter implementation."""

    def test_allows_requests_under_limit(self, app: Flask):
        """Test that requests under the limit are allowed."""
        limiter = InMemoryRateLimiter()

        with app.app_context():
            # Make 3 requests (limit is 5)
            for _ in range(3):
                result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
                assert result is False  # Should not be rate limited

    def test_blocks_requests_over_limit(self, app: Flask):
        """Test that requests over the limit are blocked."""
        limiter = InMemoryRateLimiter()

        with app.app_context():
            # Make 5 requests (at the limit)
            for _ in range(5):
                limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # 6th request should be blocked
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            assert result is True  # Should be rate limited

    def test_different_ips_tracked_separately(self, app: Flask):
        """Test that different IPs are tracked independently."""
        limiter = InMemoryRateLimiter()

        with app.app_context():
            # Max out first IP
            for _ in range(5):
                limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # Second IP should still be allowed
            result = limiter.check_rate_limit("192.168.1.2", 5, 3600)
            assert result is False  # Different IP, should not be limited

    def test_cleans_up_old_entries(self, app: Flask):
        """Test that old entries outside the window are cleaned up."""
        limiter = InMemoryRateLimiter()

        with app.app_context():
            # Add old entries to storage
            old_time = datetime.now() - timedelta(seconds=7200)  # 2 hours ago
            rate_limit_storage["192.168.1.1"] = [old_time] * 5

            # New request should be allowed (old entries cleaned up)
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            assert result is False  # Old entries should be removed

            # Storage should only have 1 entry (the new request)
            assert len(rate_limit_storage["192.168.1.1"]) == 1


class TestRedisRateLimiter:
    """Test Redis-based rate limiter implementation."""

    def test_redis_allows_requests_under_limit(self, app: Flask):
        """Test Redis limiter allows requests under the limit."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 3]  # 3 current requests

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            assert result is False  # Under limit

    def test_redis_blocks_requests_over_limit(self, app: Flask):
        """Test Redis limiter blocks requests over the limit."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 5]  # At limit

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            assert result is True  # Should be rate limited

    def test_redis_uses_correct_key_prefix(self, app: Flask):
        """Test Redis uses the configured key prefix."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 3]

        limiter = RedisRateLimiter(mock_redis, "testapp")

        with app.app_context():
            limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # Check that zadd was called with correct key
            calls = mock_redis.zadd.call_args_list
            assert len(calls) > 0
            key_used = calls[0][0][0]
            assert key_used.startswith("testapp:rate_limit:")

    def test_redis_sets_ttl(self, app: Flask):
        """Test Redis sets TTL for automatic cleanup."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 3]

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # Check that expire was called with 2x the window
            mock_redis.expire.assert_called()
            calls = mock_redis.expire.call_args_list
            assert len(calls) > 0
            ttl_used = calls[0][0][1]
            assert ttl_used == 7200  # 2x window (3600 * 2)

    def test_redis_pipeline_operations(self, app: Flask):
        """Test Redis uses pipeline for atomic operations."""
        mock_redis = Mock()
        mock_pipeline = Mock()
        mock_redis.pipeline.return_value = mock_pipeline
        mock_pipeline.execute.return_value = [None, 3]

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # Verify pipeline was created and used
            mock_redis.pipeline.assert_called_once()
            mock_pipeline.zremrangebyscore.assert_called_once()
            mock_pipeline.zcard.assert_called_once()
            mock_pipeline.execute.assert_called_once()

    def test_redis_fallback_on_error(self, app: Flask):
        """Test Redis falls back to in-memory on connection error."""
        mock_redis = Mock()
        mock_redis.pipeline.side_effect = Exception("Redis connection failed")

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            # Should not raise exception, should fall back
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            # Should use fallback (in-memory)
            assert result is False  # First request should be allowed

    def test_redis_key_structure(self, app: Flask):
        """Test Redis keys follow the correct naming convention."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 1]

        limiter = RedisRateLimiter(mock_redis, "myapp")

        with app.app_context():
            limiter.check_rate_limit("10.0.0.1", 10, 60)

            # Check key structure: {prefix}:rate_limit:{ip}
            calls = mock_redis.zadd.call_args_list
            if calls:
                key = calls[0][0][0]
                assert key == "myapp:rate_limit:10.0.0.1"


class TestCheckRateLimitFunction:
    """Test the global check_rate_limit function."""

    def test_check_rate_limit_uses_configured_limiter(self, app: Flask, reset_rate_limit):
        """Test check_rate_limit uses the configured rate limiter."""
        with app.app_context():
            # Should use in-memory limiter by default in tests
            result = check_rate_limit("192.168.1.1", 5, 3600)
            assert result is False

    def test_check_rate_limit_enforces_limit(self, app: Flask, reset_rate_limit):
        """Test check_rate_limit properly enforces limits."""
        with app.app_context():
            # Make 5 requests
            for _ in range(5):
                check_rate_limit("192.168.1.1", 5, 3600)

            # 6th should be blocked
            result = check_rate_limit("192.168.1.1", 5, 3600)
            assert result is True


class TestRedisInitialization:
    """Test Redis initialization in create_app."""

    def test_redis_backend_can_be_created(self):
        """Test RedisRateLimiter can be instantiated with a Redis client."""
        # Mock Redis client
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 1]

        # Create RedisRateLimiter directly
        limiter = RedisRateLimiter(mock_redis, "test_prefix")

        # Verify it's the right type
        assert isinstance(limiter, RedisRateLimiter)

        # Verify it works
        from app import create_app
        app = create_app("testing")

        with app.app_context():
            result = limiter.check_rate_limit("192.168.1.1", 5, 3600)
            assert result is False  # Under limit

    def test_redis_disabled_uses_in_memory(self):
        """Test in-memory limiter is used when Redis disabled."""
        from app import create_app, rate_limiter

        app = create_app("testing")

        with app.app_context():
            # Should be using InMemoryRateLimiter
            assert isinstance(rate_limiter, InMemoryRateLimiter)


class TestSharedRedisIsolation:
    """Test that Redis keys are properly isolated for shared instances."""

    def test_different_prefixes_create_different_keys(self, app: Flask):
        """Test different apps use different key prefixes."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 1]

        limiter1 = RedisRateLimiter(mock_redis, "app1")
        limiter2 = RedisRateLimiter(mock_redis, "app2")

        with app.app_context():
            limiter1.check_rate_limit("192.168.1.1", 5, 3600)
            limiter2.check_rate_limit("192.168.1.1", 5, 3600)

            # Both should use different keys
            calls = mock_redis.zadd.call_args_list
            assert len(calls) >= 2
            key1 = calls[0][0][0]
            key2 = calls[1][0][0]

            assert key1.startswith("app1:")
            assert key2.startswith("app2:")
            assert key1 != key2  # Different prefixes = different keys

    def test_ttl_prevents_memory_buildup(self, app: Flask):
        """Test that TTL is always set to prevent memory leaks in shared Redis."""
        mock_redis = Mock()
        mock_redis.pipeline.return_value.execute.return_value = [None, 1]

        limiter = RedisRateLimiter(mock_redis, "portfolio")

        with app.app_context():
            limiter.check_rate_limit("192.168.1.1", 5, 3600)

            # Verify expire is called (TTL is set)
            mock_redis.expire.assert_called()
            # TTL should be 2x window for safety
            ttl = mock_redis.expire.call_args[0][1]
            assert ttl == 7200  # 2 * 3600
