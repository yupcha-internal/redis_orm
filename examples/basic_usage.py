"""
Basic usage example for redis_orm package.
Demonstrates CRUD operations with the ORM.
"""
import redis
from redisearch_orm import RedisORM, Field, Migrator


# Configure Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)


# Define a model
class User(RedisORM):
    username: str = Field(index=True, default="")
    email: str = Field(index=True, default="")
    age: int = Field(index=False, default=0)
    active: bool = Field(default=True)
    
class Meta:
        database = redis_client


# Run migrations to create indexes
Migrator().run()


# Create
def create_user():
    user = User(username="john_doe", email="john@example.com", age=30)
    user.pk = "user:1"
    user.save()
    print(f"✅ Created: {user}")


# Read
def get_user():
    user = User.get("user:1")
    if user:
        print(f"✅ Retrieved: {user}")
    else:
        print("❌ User not found")
    return user


# Update
def update_user():
    user = User.get("user:1")
    if user:
        user.update(email="john.doe@example.com", age=31)
        print(f"✅ Updated: {user}")


# Delete
def delete_user():
    user = User.get("user:1")
    if user:
        user.delete()
        print("✅ Deleted user:1")


# List all users
def list_all_users():
    users = User.all()
    print(f"✅ Found {len(users)} users:")
    for user in users:
        print(f"   - {user}")


# Count users
def count_users():
    count = User.count()
    print(f"✅ Total users: {count}")


if __name__ == "__main__":
    print("=== Redis ORM Basic Usage ===\n")
    
    create_user()
    get_user()
    update_user()
    list_all_users()
    count_users()
    
    # Cleanup
    # delete_user()
    
    print("\n=== Demo Complete ===")
