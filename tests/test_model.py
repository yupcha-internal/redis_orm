"""Tests for RedisORM main functionality."""
import pytest
from redisearch_orm import RedisORM, Field from fakeredis import FakeStrictRedis


def test_model_creation(redis_client):
    """Test creating a model instance."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
        age: int = Field(default=0)
    
    user = User(username="john", age=30)
    assert user.username == "john"
    assert user.age == 30


def test_model_save_and_get(redis_client):
    """Test saving and retrieving a model."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
        email: str = Field(default="")
    
    user = User(username="john", email="john@example.com")
    user.pk = "user:1"
    user.save()
    
    retrieved = User.get("user:1")
    assert retrieved is not None
    assert retrieved.username == "john"
    assert retrieved.email == "john@example.com"


def test_model_update(redis_client):
    """Test updating a model."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
        age: int = Field(default=0)
    
    user = User(username="john", age=30)
    user.pk = "user:1"
    user.save()
    
    user.update(age=31)
    
    updated = User.get("user:1")
    assert updated.age == 31


def test_model_delete(redis_client):
    """Test deleting a model."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
    
    user = User(username="john")
    user.pk = "user:1"
    user.save()
    
    user.delete()
    
    retrieved = User.get("user:1")
    assert retrieved is None


def test_model_ttl(redis_client):
    """Test TTL operations."""
    class Session(RedisORM):
        db = redis_client
        token: str = Field(default="")
    
    session = Session(token="abc123")
    session.pk = "session:1"
    session.save()
    
    # Set expiration
    session.expire(3600)
    ttl = session.ttl()
    assert ttl > 0
    assert ttl <= 3600
    
    # Remove TTL
    session.remove_ttl()
    ttl = session.ttl()
    assert ttl == -1  # -1 means no expiration


def test_model_count(redis_client):
    """Test counting models."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
    
    for i in range(5):
        user = User(username=f"user{i}")
        user.pk = f"user:{i}"
        user.save()
    
    count = User.count()
    assert count == 5


def test_model_all(redis_client):
    """Test retrieving all models."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
    
    for i in range(3):
        user = User(username=f"user{i}")
        user.pk = f"user:{i}"
        user.save()
    
    all_users = User.all()
    assert len(all_users) == 3


def test_model_get_many(redis_client):
    """Test batch retrieval."""
    class User(RedisORM):
        db = redis_client
        username: str = Field(default="")
    
    for i in range(5):
        user = User(username=f"user{i}")
        user.pk = f"user:{i}"
        user.save()
    
    users = User.getMany(["User:0", "User:2", "User:4"])
    assert len(users) == 3
