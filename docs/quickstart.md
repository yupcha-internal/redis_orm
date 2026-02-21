# Quick Start Guide

Get up and running with redis_orm in 5 minutes!

## Step 1: Install Redis with RediSearch

### Option A: Docker (Easiest)

```bash
cd redis_setup/configs
docker-compose up -d
```

### Option B: Verify Existing Redis

```bash
python redis_setup/scripts/verify_setup.py
```

Expected output:
```
✅ Redis connection successful!
✅ RediSearch module is loaded!
```

## Step 2: Install redis_orm

```bash
uv pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

## Step 3: Create Your First Model

Create a file `app.py`:

```python
import redis
from redisearch_orm import RedisORM, Field, Migrator

# Connect to Redis
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

# Define a User model
class User(RedisORM):
    username: str = Field(index=True, default="")
    email: str = Field(index=True, default="")
    age: int = Field(default=0)
    
    class Meta:
        database = redis_client

# Run migrations (creates indexes)
Migrator().run()

# Create a user
user = User(username="alice", email="alice@example.com", age=28)
user.pk = "user:1"
user.save()
print(f"✅ Created: {user}")

# Retrieve the user
retrieved_user = User.get("user:1")
print(f"✅ Retrieved: {retrieved_user}")

# Query by username
users = User.find(username="alice").all()
print(f"✅ Found {len(users)} user(s) with username 'alice'")

# Update
retrieved_user.update(age=29)
print(f"✅ Updated age to {retrieved_user.age}")

# Delete
retrieved_user.delete()
print("✅ Deleted user")
```

## Step 4: Run It

```bash
python app.py
```

Expected output:
```
✅ Created: User(username=alice, email=alice@example.com, age=28)
✅ Retrieved: User(username=alice, email=alice@example.com, age=28)
✅ Found 1 user(s) with username 'alice'
✅ Updated age to 29
✅ Deleted user
```

## What's Next?

### Learn Advanced Queries

```python
# Range queries
adults = User.find(User.age >= 18).all()

# Combined conditions
active_adults = User.find(
    (User.age >= 18) & (User.active == True)
).all()

# OR conditions
admins_or_mods = User.find(
    (User.role == "admin") | (User.role == "moderator")
).all()

# Limit results
top_10 = User.find(active=True).limit(10).all()
```

### Use TTL for Sessions

```python
class Session(RedisORM):
    token: str = Field(default="")
    user_id: str = Field(default="")
    
    class Meta:
        database = redis_client

# Create session with 1-hour expiration
session = Session(token="abc123", user_id="user:1")
session.pk = "session:xyz"
session.save()
session.expire(3600)  # 1 hour in seconds

# Check TTL
remaining = session.ttl()
print(f"Session expires in {remaining} seconds")
```

### Multiple Redis Instances

```python
# Separate Redis for different services
cache_redis = redis.Redis(host='localhost', port=6379)
session_redis = redis.Redis(host='localhost', port=6380)

class CacheEntry(RedisORM):
    value: str = Field(default="")
    class Meta:
        database = cache_redis

class UserSession(RedisORM):
    token: str = Field(default="")
    class Meta:
        database = session_redis
```

## Common Patterns

### Pagination

```python
page = 1
page_size = 20
offset = (page - 1) * page_size

# Note: RediSearch uses LIMIT with offset and count
results = User.find(active=True).limit(page_size).all()
```

### Counting Results

```python
query = User.find(age >= 18)
query.all()  # Execute query
total = query.count()
print(f"Found {total} adults")
```

### Batch Operations

```python
# Get all users
all_users = User.all()

# Count total
total = User.count()

# Get multiple specific users
users = User.getMany(["user:1", "user:2", "user:3"])
```

## Best Practices

1. **Always run Migrator** after defining models:
   ```python
   Migrator().run()
   ```

2. **Index only what you query**:
   ```python
   # Index fields you'll search
   username: str = Field(index=True)
   
   # Don't index if not searching
   bio: str = Field(index=False)
   ```

3. **Use connection pooling** in production:
   ```python
   pool = redis.ConnectionPool(host='localhost', port=6379, max_connections=10)
   redis_client = redis.Redis(connection_pool=pool, decode_responses=True)
   ```

4. **Handle missing data gracefully**:
   ```python
    user = User.get("user:999")
   if user:
       print(user.username)
   else:
       print("User not found")
   ```

## Troubleshooting

**Issue**: `RediSearch module not loaded`
- **Fix**: See [Redis Setup Guide](../redis_setup/README.md)

**Issue**: `ModuleNotFoundError: No module named 'redisearch_orm'`
- **Fix**: Re-install the package

**Issue**: Queries return empty results
- **Fix**: Make sure fields are indexed and Migrator was run

## More Examples

Check out [examples/](../examples/) for more:
- [basic_usage.py](../examples/basic_usage.py)
- [advanced_queries.py](../examples/advanced_queries.py)
- [ttl_operations.py](../examples/ttl_operations.py)

## Further Reading

- [API Reference](api_reference.md) - Complete API documentation
- [Migration Guide](migration_guide.md) - Migrating from local redis_orm folder
- [Redis Setup](../redis_setup/README.md) - Detailed Redis configuration
