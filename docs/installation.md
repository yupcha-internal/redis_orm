# Installation Guide

## Prerequisites

Before installing redis_orm, ensure you have:

1. **Python 3.8 or higher**
   ```bash
   python --version
   ```

2. **Redis with RediSearch module**
   - See [Redis Setup Guide](../redis_setup/README.md)
   - Or use Docker: `docker-compose up -d` in `redis_setup/configs/`

3. **Git access** (for Git-based installation)

## Installation Methods

###  1. Git-Based Installation (Recommended)

#### Latest Version

```bash
# Using pip
pip install git+https://github.com/yupcha-internal/redis_orm.git

# Using UV (faster)
uv pip install git+https://github.com/yupcha-internal/redis_orm.git
```

#### Specific Version Tag

```bash
pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

#### In requirements.txt

```txt
redis_orm @ git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

#### Private Repository Access

If the repository is private:

```bash
# Using SSH (recommended)
pip install git+ssh://git@github.com/yupcha-internal/redis_orm.git@v1.0.1

# Using HTTPS with token
pip install git+https://${GITHUB_TOKEN}@github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### 2. Local Editable Installation (Development)

For active development on the package itself:

```bash
# Clone the repository
git clone https://github.com/yupcha-internal/redis_orm.git
cd redis_orm

# Install in editable mode
uv pip install -e .

# Or with pip
pip install -e .

# With dev dependencies
uv pip install -e ".[dev]"
```

### 3. PyPI Installation (Future)

Once published to PyPI:

```bash
# Standard installation
pip install redis_orm

# With UV
uv pip install redis_orm

# Specific version
pip install redis_orm==1.0.1

# With optional dependencies
pip install redis_orm[async]
```

## UV Package Manager Setup

UV is a fast Python package manager. To use it:

### Install UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with pip
pip install uv
```

### Create Virtual Environment

```bash
# Create venv with UV
uv venv

# Activate
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate  # Windows
```

### Install Package

```bash
uv pip install git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

## Verification

After installation, verify it works:

```bash
python -c "from redisearch_orm import RedisORM, Field, Migrator; print('✅ Installation successful!')"
```

Check version:

```bash
python -c "import redisearch_orm; print(f'Version: {redisearch_orm.__version__}')"
```

## Troubleshooting

### Import Error

**Error**: `ModuleNotFoundError: No module named 'redisearch_orm'`

**Solution**:
```bash
# Verify installation
pip list | grep redisearch

# Reinstall
pip install --force-reinstall git+https://github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### Git Authentication Failed

**Error**: `fatal: could not read Username`

**Solution**:
```bash
# Use SSH instead
pip install git+ssh://git@github.com/yupcha-internal/redis_orm.git@v1.0.1

# Or set GitHub token
export GITHUB_TOKEN=your_token_here
pip install git+https://${GITHUB_TOKEN}@github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### Redis Module Missing

**Error**: `RediSearch module is NOT loaded!`

**Solution**: See [Redis Setup Guide](../redis_setup/README.md)

## CI/CD Integration

### GitHub Actions

```yaml
- name: Install dependencies
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  run: |
    pip install git+https://${GITHUB_TOKEN}@github.com/yupcha-internal/redis_orm.git@v1.0.1
```

### GitLab CI

```yaml
install_dependencies:
  script:
    - pip install git+https://${CI_JOB_TOKEN}@github.com/yupcha-internal/redis_orm.git@v1.0.1
```

## Uninstallation

```bash
pip uninstall redis_orm
```

## Next Steps

- [Quick Start Guide](quickstart.md)
- [Redis Setup](../redis_setup/README.md)
- [API Reference](api_reference.md)
