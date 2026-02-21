#!/usr/bin/env python3
"""
Redis + RediSearch setup verification script.
Run this to ensure your Redis instance is properly configured.
"""
import sys

try:
    import redis
except ImportError:
    print("❌ Redis Python client not installed!")
    print("   Install it with: pip install redis")
    sys.exit(1)


def verify_redis_setup(host='localhost', port=6379, password=None):
    """Verify Redis connection and RediSearch module."""
    try:
        # Connect to Redis
        client = redis.Redis(
            host=host,
            port=port,
            password=password,
            decode_responses=True
        )
        
        # Test connection
        client.ping()
        print("✅ Redis connection successful!")
        
        # Check RediSearch module
        modules = client.execute_command('MODULE LIST')
        redisearch_loaded = any(
            'search' in str(module).lower() 
            for module in modules
        )
        
        if redisearch_loaded:
            print("✅ RediSearch module is loaded!")
            
            # Get RediSearch version
            for module in modules:
                if isinstance(module, list) and 'search' in str(module[1]).lower():
                    version = module[3] if len(module) > 3 else 'unknown'
                    print(f"   Version: {version}")
            
            return True
        else:
            print("❌ RediSearch module is NOT loaded!")
            print("   Please ensure redis.conf has:")
            print("   loadmodule /path/to/redisearch.so")
            return False
            
    except redis.ConnectionError as e:
        print(f"❌ Cannot connect to Redis at {host}:{port}")
        print(f"   Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify Redis + RediSearch setup')
    parser.add_argument('--host', default='localhost', help='Redis host')
    parser.add_argument('--port', type=int, default=6379, help='Redis port')
    parser.add_argument('--password', help='Redis password')
    
    args = parser.parse_args()
    
    success = verify_redis_setup(args.host, args.port, args.password)
    sys.exit(0 if success else 1)
