# redis_orm

> High-performance Redis ORM with RediSearch support for complex queries and automatic indexing.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🚀 **Fast and Lightweight** - Minimal overhead, direct Redis operations
- 🔍 **Full-Text Search** - Powered by RediSearch module
- 📊 **Complex Queries** - Support for AND/OR operators, comparisons, ranges
- 🔄 **Automatic Indexing** - Dynamic index management via Migrator
- ⏱️ **TTL Support** - Built-in expiration and persistence control
- 🎯 **Type Hints** - Full IDE autocomplete support
- 📦 **Zero Dependencies** - Only requires `redis` package
- 🔌 **Flexible Connections** - Per-model Redis configuration

## Quick Start

### Installation

```bash
# Using pip
pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1

# Using UV (recommended)
uv add git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1

# For development (editable mode)
git clone https://github.com/yupcha-internal/redis_orm.git
cd redis_orm
uv pip install -e .
```

### Basic Usage

```python
import redis
from redisearch_orm import RedisORM, Field, Migrator

# Configure Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

# Define your model
class User(RedisORM):
    username: str = Field(index=True, default="")
    email: str = Field(index=True, default="")
    age: int = Field(default=0)
    active: bool = Field(default=True)
    
    class Meta:
        database = redis_client

# Run migrations to create indexes
Migrator().run()

# Create
user = User(username="john_doe", email="john@example.com", age=30)
user.pk = "user:1"
user.save()

# Read
user = User.get("user:1")
print(user.username)  # "john_doe"

# Query (uses RediSearch)
users = User.find(username="john_doe").all()

# Update
user.update(age=31)

# Delete
user.delete()
```

## Advanced Features

### Complex Queries

```python
# AND queries
results = User.find(
    (User.age >= 18) & (User.active == True)
).all()

# OR queries
results = User.find(
    (User.username == "john") | (User.username == "jane")
).all()

# Range queries
results = User.find(
    (User.age >= 25) & (User.age <= 35)
).all()

# Limit results
results = User.find(active=True).limit(10).all()

# Get first result
user = User.find(username="john").first()

# Count results
query = User.find(active=True)
query.all()
count = query.count()
```

### TTL Operations

```python
# Set expiration (in seconds)
user.expire(3600)  # Expires in 1 hour

# Check TTL
ttl = user.ttl()  # Returns remaining seconds

# Remove expiration (make persistent)
user.remove_ttl()

# Get TTL for any key
ttl = User.get_ttl("user:1")
```

### Batch Operations

```python
# Get all records
all_users = User.all()

# Count all records
total = User.count()

# Get multiple records efficiently
users = User.getMany(["user:1", "user:2", "user:3"])
```

### Custom Redis Connections

```python
# Different Redis instance per model
billing_redis = redis.Redis(host='redis-billing', port=6379)
analytics_redis = redis.Redis(host='redis-analytics', port=6380)

class BillingData(RedisORM):
    amount: float = Field(index=True)
    
    class Meta:
        database = billing_redis

class AnalyticsEvent(RedisORM):
    event_type: str = Field(index=True)
    
    class Meta:
        database = analytics_redis
```

## Field Types

| Python Type | Redis Storage | Searchable |
|-------------|---------------|------------|
| `str` | String | Yes (TEXT) |
| `int` | String | Yes (NUMERIC) |
| `float` | String | Yes (NUMERIC) |
| `bool` | String (0/1) | Yes |
| `dict` | JSON String | No |
| `Optional[T]` | Same as T | Yes |

## Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `==` | Equals | `User.age == 30` |
| `!=` | Not equals | `User.age != 30` |
| `<` | Less than | `User.age < 30` |
| `<=` | Less than or equal | `User.age <= 30` |
| `>` | Greater than | `User.age > 30` |
| `>=` | Greater than or equal | `User.age >= 30` |
| `&` | Logical AND | `(User.age > 18) & (User.active == True)` |
| `|` | Logical OR | `(User.type == "admin") | (User.type == "moderator")` |

## Documentation

- [Installation Guide](docs/installation.md) - Detailed installation instructions
- [Quick Start](docs/quickstart.md) - Getting started guide
- [API Reference](docs/api_reference.md) - Complete API documentation
- [Migration Guide](docs/migration_guide.md) - Migrating existing projects
- [Redis Setup](redis_setup/README.md) - Redis + RediSearch configuration

## Redis Setup

This package requires Redis with the RediSearch module. See [redis_setup/README.md](redis_setup/README.md) for:

- Docker Compose setup (easiest)
- Binary installation (Linux)
- systemd service configuration
- Verification scripts

Quick start with Docker:

```bash
cd redis_setup/configs
docker-compose up -d
```

Verify setup:

```bash
python redis_setup/scripts/verify_setup.py
```

## Examples

Check out the [examples/](examples/) directory for more:

- [basic_usage.py](examples/basic_usage.py) - CRUD operations
- [advanced_queries.py](examples/advanced_queries.py) - Complex queries
- [ttl_operations.py](examples/ttl_operations.py) - Expiration management

## Requirements

- Python 3.8+
- Redis 4.0+ with RediSearch module
- `redis` Python package (>=4.0.0)

## Installation Options

### From Git (Current)

```bash
# Latest version
pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1

# Specific tag
pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1

# In requirements.txt
redis_orm @ git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### From PyPI (Future)

```bash
# Once published
pip install redis_orm

# With UV
uv pip install redis_orm
```

## Migration from Local `redis_orm` Folder

If you're currently using the ORM as a copied folder:

1. Install the package:
   ```bash
   pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
   ```

2. Update your imports:
   ```python
   # Old (local folder)
   from redis_orm import RedisORM, Field, Migrator
   
   # New (package)
   from redisearch_orm import RedisORM, Field, Migrator
   ```

3. Remove the local `redis_orm/` folder:
   ```bash
   rm -rf redis_orm/
   ```

4. Update `requirements.txt`:
   ```
   redis_orm @ git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
   ```

5. Test your application!

See [docs/migration_guide.md](docs/migration_guide.md) for detailed instructions.

## Contributing

This is currently a private internal package. For changes:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues or questions:
- Check the [documentation](docs/)
- Review [examples](examples/)
- Open an issue on GitHub

## License

MIT License - see [LICENSE](LICENSE) for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history and updates.
