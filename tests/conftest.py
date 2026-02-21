"""
Pytest configuration and fixtures for redis_orm tests.
"""
import pytest
import redis
from fakeredis import FakeRedis, FakeStrictRedis


@pytest.fixture
def redis_client():
    """Provide a fake Redis client for testing."""
    return FakeStrictRedis(decode_responses=True)


@pytest.fixture
def redis_orm_class(redis_client):
    """Provide a RedisORM class with mocked Redis connection."""
    from redisearch_orm import RedisORM
    
    class TestORM(RedisORM):
        db = redis_client
    
    return TestORM


@pytest.fixture(autouse=True)
def clear_redis(redis_client):
    """Clear Redis before each test."""
    redis_client.flushall()
    yield
    redis_client.flushall()
