from unittest.mock import Mock
import pytest

from src.service import CacheService


def test_cache_hit_returns_cached_value_and_does_not_call_compute():
    redis_mock = Mock(spec=["get", "setex"])
    redis_mock.get.return_value = b"cached-value"

    service = CacheService(redis_client=redis_mock)
    compute_mock = Mock(return_value="computed-value")

    result = service.get_or_compute("test-key", compute_mock)

    assert result == "cached-value"
    compute_mock.assert_not_called()
    redis_mock.get.assert_called_once_with("test-key")
    redis_mock.setex.assert_not_called()


def test_cache_miss_computes_value_and_writes_to_cache():
    redis_mock = Mock(spec=["get", "setex"])
    redis_mock.get.return_value = None

    service = CacheService(redis_client=redis_mock)
    compute_mock = Mock(return_value="computed-value")

    result = service.get_or_compute("key-123", compute_mock)

    assert result == "computed-value"
    compute_mock.assert_called_once_with()
    redis_mock.get.assert_called_once_with("key-123")
    redis_mock.setex.assert_called_once_with(
        "key-123",
        CacheService.DEFAULT_TTL,
        "computed-value",
    )


def test_redis_get_failure_raises_error_and_does_not_call_compute():
    redis_mock = Mock(spec=["get", "setex"])
    redis_mock.get.side_effect = RuntimeError("Redis is down")

    service = CacheService(redis_client=redis_mock)
    compute_mock = Mock()

    with pytest.raises(RuntimeError, match="Redis is down"):
        service.get_or_compute("key", compute_mock)

    compute_mock.assert_not_called()
    redis_mock.get.assert_called_once_with("key")


def test_redis_set_failure_computes_value_but_raises_on_write():
    redis_mock = Mock(spec=["get", "setex"])
    redis_mock.get.return_value = None
    redis_mock.setex.side_effect = RuntimeError("Write failed")

    service = CacheService(redis_client=redis_mock)
    compute_mock = Mock(return_value="computed")

    with pytest.raises(RuntimeError, match="Write failed"):
        service.get_or_compute("key", compute_mock)

    compute_mock.assert_called_once_with()
    redis_mock.get.assert_called_once_with("key")
    redis_mock.setex.assert_called_once_with(
        "key",
        CacheService.DEFAULT_TTL,
        "computed",
    )
