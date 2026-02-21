# Migration Guide

This guide helps you migrate existing projects from the local `redis_orm/` folder to the `redis_orm` package.

## Overview

**Before**: Copy `redis_orm/` folder into each project
**After**: Install `redis_orm` package via pip/UV

**Benefits**:
- ✅ Centralized updates
- ✅ Version control
- ✅ Easier dependency management
- ✅ No folder duplication

## Pre-Migration Checklist

- [ ] Backup your project (`git checkout -b backup-before-orm-migration`)
- [ ] Ensure tests exist for Redis ORM functionality
- [ ] Document current Redis configuration
- [ ] Verify Redis with RediSearch is running
- [ ] Have access to the package repository

## Migration Steps

### Step 1: Install the Package (Test Environment First!)

```bash
# In your project's virtual environment
uv pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### Step 2: Update Imports (CRITICAL: Read Carefully!)

**IMPORTANT**: The package name is `redis_orm` but the Python module name is `redisearch_orm`.

**Old code** (using local folder):
```python
from redis_orm import RedisORM, Field, Migrator
```

**New code** (using package):
```python
from redisearch_orm import RedisORM, Field, Migrator
```

**❌ INCORRECT - DO NOT USE:**
```python
# ❌ Wrong! No base_model module in public API
from redisearch_orm.base_model import RedisORM

# ❌ Wrong! No fields module in public API
from redisearch_orm.fields import Field

# ❌ Wrong! Import everything from main module
from redisearch_orm.model import RedisORM
```

**✅ CORRECT - Always use:**
```python
# ✅ Correct! Import from main module only
from redisearch_orm import RedisORM, Field, Migrator
```

#### Automated Import Update

Use `sed` to update all files:

```bash
# Dry run (preview changes)
find . -name "*.py" -type f -exec grep -l "from redis_orm import" {} \;

# Apply changes (macOS)
find . -name "*.py" -type f -exec sed -i '' 's/from redis_orm import/from redisearch_orm import/g' {} \;

# Apply changes (Linux)
find . -name "*.py" -type f -exec sed -i 's/from redis_orm import/from redisearch_orm import/g' {} \;

# Fix any incorrect submodule imports
find . -name "*.py" -type f -exec sed -i '' 's/from redisearch_orm\.base_model import/from redisearch_orm import/g' {} \;
find . -name "*.py" -type f -exec sed -i '' 's/from redisearch_orm\.fields import/from redisearch_orm import/g' {} \;
find . -name "*.py" -type f -exec sed -i '' 's/from redisearch_orm\.model import/from redisearch_orm import/g' {} \;
```

### Step 3: Verify Imports Work

Before removing the local folder, test imports:

```bash
python -c "from redisearch_orm import RedisORM, Field, Migrator; print('✅ Package import works!')"
```

### Step 4: Run Tests

```bash
# Your project's test suite
pytest tests/

# Or your test command
python -m unittest discover
```

### Step 5: Remove Local Folder

Once tests pass:

```bash
# Double-check what will be deleted
ls -la redis_orm/

# Remove the local folder
rm -rf redis_orm/

# Or move to backup (safer)
mv redis_orm redis_orm.backup
```

### Step 6: Update Dependencies

**requirements.txt**:
```txt
# Add this line
redis_orm @ git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1

# Remove any reference to local redis_orm if present
```

**pyproject.toml** (if using UV):
```toml
[tool.uv.dependencies]
redis_orm = { git = "https://github.com/yupcha-internal/redis_orm.git", tag = "v1.0.1" }
```

### Step 7: Reinstall All Dependencies

```bash
# Clear and reinstall
pip install -r requirements.txt

# Or with UV
uv pip install -r requirements.txt
```

### Step 8: Final Verification

Run the validation script:

```python
#!/usr/bin/env python3
"""validate_migration.py - Verify migration success"""
import sys

def validate():
    try:
        from redisearch_orm import RedisORM, Field, Migrator
        import redisearch_orm
        
        # Check module path
        module_path = redisearch_orm.__file__
        
        if 'site-packages' in module_path or '.venv' in module_path:
            print(f"✅ Using package from: {module_path}")
        else:
            print(f"⚠️  Using local version: {module_path}")
            return False
        
        # Check version
        if hasattr(redisearch_orm, '__version__'):
            print(f"✅ Package version: {redisearch_orm.__version__}")
        
        # Test basic functionality
        class TestModel(RedisORM):
            name: str = Field(default="test")
        
        print("✅ RedisORM class works")
        print("✅ Field class works")
        print("✅ Migrator available")
        print("\n🎉 Migration successful!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = validate()
    sys.exit(0 if success else 1)
```

Run it:
```bash
python validate_migration.py
```

### Step 9: Commit Changes

```bash
git add requirements.txt  # or pyproject.toml
git add .  # Include updated imports
git commit -m "chore: migrate to redis_orm package v1.0.1"
git push
```

### Step 10: Deploy

Test in staging environment before production!

## Rollback Plan

If something goes wrong:

### Option 1: Restore Local Folder

```bash
# If you created a backup
mv redis_orm.backup redis_orm

# Restore original imports
find . -name "*.py" -type f -exec sed -i 's/from redisearch_orm import/from redis_orm import/g' {} \;
```

### Option 2: Use Git

```bash
# Restore from backup branch
git checkout backup-before-orm-migration

# Or reset specific files
git checkout HEAD -- redis_orm/
```

## Troubleshooting

### Issue: "No module named 'redisearch_orm'"

**Cause**: Package not installed properly

**Solution**:
```bash
pip uninstall redis_orm
pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### Issue: Still importing from local folder

**Cause**: Python prefers local modules over site-packages

**Solution**:
```bash
# Confirm local folder is deleted
ls -la | grep redis_orm

# Should return nothing or only .backup folder
```

### Issue: Tests failing after migration

**Cause**: Import paths or dependencies might be incorrect

**Solution**:
1. Check all import statements updated
2. Verify Redis is running
3. Check Redis connection configuration

### Issue: Different behavior after migration

**Cause**: Package version might differ from local version

**Solution**:
1. Check package version: `python -c "import redisearch_orm; print(redisearch_orm.__version__)"`
2. Verify you're using the correct Git tag
3. Review CHANGELOG for differences

## Multiple Projects Migration

If migrating multiple projects:

1. **Pilot Project**: Start with one low-risk project
2. **Document Issues**: Note any problems encountered
3. **Create Runbook**: Document solutions for common issues
4. **Iterate**: Apply learnings to remaining projects
5. **Coordinate**: Schedule migrations to avoid conflicts

## CI/CD Updates

### GitHub Actions

```yaml
# Before
- name: Copy Redis ORM
  run: cp -r /shared/redis_orm ./

# After
- name: Install dependencies
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  run: |
    pip install -r requirements.txt
```

### Docker

Update Dockerfile:

```dockerfile
# Remove COPY for local redis_orm folder
# Dependencies will be installed from requirements.txt

RUN pip install -r requirements.txt
```

## Post-Migration

### Benefits You'll See

1. **Easier Updates**: `pip install --upgrade redis_orm@v1.1.0`
2. **Version Locking**: Consistent across all projects
3. **Smaller Repos**: No more duplicated code
4. **Better Testing**: Centralized test suite

### Keeping Up-to-Date

```bash
# Check current version
pip show redis_orm

# Update to latest
pip install --upgrade git+https://github.com/yupcha-internal/redis_orm.git@v1.1.0

# Update requirements.txt
redis_orm @ git+https://github.com/yupcha-internal/redis_orm.git@v1.1.0
```

## Support

- Check [examples/](../examples/) for reference implementations
- Review [API docs](api_reference.md) for usage details  
- Open an issue on GitHub for migration problems

## Summary

The migration process is straightforward:
1. Install package ✅
2. Update imports (`redis_orm` → `redisearch_orm`) ✅
3. Remove local folder ✅
4. Update requirements ✅
5. Test thoroughly ✅

**Total time**: ~15-30 minutes per project

Good luck with your migration! 🚀
