# Redis Setup Guide

This directory contains everything you need to set up Redis with RediSearch support for the redis_orm package.

## Quick Start

### Option 1: Docker Compose (Easiest)

```bash
cd redis_setup/configs
docker-compose up -d
```

This will start Redis with RediSearch on port 6379.

### Option 2: Using Provided Binary (Linux)

```bash
# Copy binary and module to appropriate locations
sudo cp redis_setup/binaries/redis-server-8.2.2 /usr/local/bin/redis-server
sudo cp redis_setup/binaries/redisearch_8.2.2.so /opt/redis-serve/lib/

# Copy and configure redis.conf
cp redis_setup/configs/redis.conf.template /etc/redis/redis.conf

# Set environment variables (optional)
export REDIS_PASSWORD="your_password"
export REDIS_PORT="6379"
export REDIS_DATA_DIR="/var/lib/redis"

# Start Redis
redis-server /etc/redis/redis.conf
```

### Option 3: systemd Service (Production)

Example systemd service files are provided in `configs/`:
- `custom_redis.service` - Example billing service
- `custom_redis.service` - Example customer service

Copy and modify as needed:

```bash
sudo cp redis_setup/configs/your_service.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable your_service
sudo systemctl start your_service
```

## Verification

After starting Redis, verify the setup:

```bash
# Using the verification script
python redis_setup/scripts/verify_setup.py

# With custom connection
python redis_setup/scripts/verify_setup.py --host localhost --port 6379 --password yourpass
```

Expected output:
```
✅ Redis connection successful!
✅ RediSearch module is loaded!
   Version: 8.2.2
```

## Configuration Files

### `redis.conf.template`
Template configuration file with environment variable support:
- `REDIS_PASSWORD` - Redis password (default: your_secure_password)
- `REDIS_PORT` - Port number (default: 6379)
- `REDIS_DATA_DIR` - Data directory (default: /var/lib/redis)
- `REDIS_DB_NAME` - RDB filename (default: redis_orm.rdb)
- `REDIS_MAX_MEMORY` - Max memory (default: 2gb)

### Example Service Configs
- `custom_redis.conf` - Billing service Redis config
- `custom_redis.conf` - Customer service Redis config

## Binaries Included

- **redis-server-8.2.2** - Redis server binary (Linux x86_64)
- **redisearch_8.2.2.so** - RediSearch module (version 8.2.2)

> **Note**: macOS and Windows binaries will be added in future releases.

## Troubleshooting

### RediSearch module not loading
```bash
# Check if module path is correct in redis.conf
loadmodule /opt/redis-serve/lib/redisearch_8.2.2.so

# Verify module file exists
ls -la /opt/redis-serve/lib/redisearch_8.2.2.so

# Check Redis logs for module load errors
tail -f /var/log/redis/redis.log
```

### Connection refused
```bash
# Check if Redis is running
ps aux | grep redis-server

# Check port binding
netstat -tlnp | grep 6379

# Test connection
redis-cli -h localhost -p 6379 -a yourpassword ping
```

### Permission denied
```bash
# Ensure binary is executable
chmod +x /usr/local/bin/redis-server

# Ensure data directory has correct permissions
sudo chown redis:redis /var/lib/redis
sudo chmod 755 /var/lib/redis
```

## Using with redis_orm

After Redis is set up, connect in your Python code:

```python
import redis
from redisearch_orm import RedisORM, Field

# Configure Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    password='yourpassword',
    decode_responses=True
)

# Use in your models
class User(RedisORM):
    username: str = Field(index=True)
    email: str = Field(index=True)
    
    class Meta:
        database = redis_client
```

## Additional Resources

- [Redis Documentation](https://redis.io/documentation)
- [RediSearch Documentation](https://redis.io/docs/stack/search/)
- [Package Documentation](../docs/)

## Support

For issues related to Redis setup, please check the main repository issues or documentation.
