"""
TTL operations example for redis_orm package.
Demonstrates expiration and TTL management.
"""
import redis
import time
from redisearch_orm import RedisORM, Field


# Configure Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)


# Define a model for sessions
class Session(RedisORM):
    user_id: str = Field(default="")
    token: str = Field(default="")
    created_at: str = Field(default="")
    
    class Meta:
        database = redis_client


def create_session_with_ttl():
    """Create a session that expires in 10 seconds."""
    print("=== Creating Session with 10-second TTL ===")
    session = Session(
        user_id="user_123",
        token="abc123xyz",
        created_at=str(time.time())
    )
    session.pk = "session:1"
    session.save()
    
    # Set expiration (10 seconds)
    session.expire(10)
    print(f"✅ Created session with 10-second expiration")
    print(f"   TTL: {session.ttl()} seconds")
    return session


def check_ttl():
    """Check remaining TTL on session."""
    print("\n=== Checking TTL ===")
    ttl = Session.get_ttl("session:1")
    if ttl > 0:
        print(f"⏰ Session expires in {ttl} seconds")
    elif ttl == -1:
        print("♾️  Session has no expiration")
    elif ttl == -2:
        print("❌ Session does not exist")


def remove_ttl():
    """Remove TTL from session (make it persistent)."""
    print("\n=== Removing TTL (Making Persistent) ===")
    session = Session.get("session:1")
    if session:
        session.remove_ttl()
        print(f"✅ Removed TTL")
        print(f"   New TTL: {session.ttl()} (-1 means no expiration)")


def wait_for_expiration():
    """Wait and watch session expire."""
    print("\n=== Watching Session Expiration ===")
    for i in range(12):
        session = Session.get("session:1")
        if session:
            ttl = session.ttl()
            print(f"  [{i}s] Session exists, TTL: {ttl}s")
        else:
            print(f"  [{i}s] 💀 Session expired!")
            break
        time.sleep(1)


def demo_persistent_session():
    """Create a session without expiration."""
    print("\n=== Creating Persistent Session ===")
    session = Session(
        user_id="user_456",
        token="xyz789abc",
        created_at=str(time.time())
    )
    session.pk = "session:2"
    session.save()
    
    print(f"✅ Created persistent session")
    print(f"   TTL: {session.ttl()} (-1 means no expiration)")


if __name__ == "__main__":
    print("=== Redis ORM TTL Operations ===\n")
    
    # Demo 1: Session with TTL and expiration
    print("DEMO 1: Session with automatic expiration")
    print("-" * 50)
    create_session_with_ttl()
    check_ttl()
    time.sleep(3)
    check_ttl()
    wait_for_expiration()
    
    # Demo 2: Making session persistent
    print("\n\nDEMO 2: Removing TTL to make session persistent")
    print("-" * 50)
    create_session_with_ttl()
    time.sleep(2)
    remove_ttl()
    check_ttl()
    
    # Demo 3: Persistent session from start
    print("\n\nDEMO 3: Creating persistent session")
    print("-" * 50)
    demo_persistent_session()
    
    print("\n=== Demo Complete ===")
