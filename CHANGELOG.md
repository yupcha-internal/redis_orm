# Changelog

All notable changes to redis_orm will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-02-03

### Changed
- Relaxed `redis` dependency constraint to support versions >= 7.0.1.
- Updated repository URLs to `yupcha-internal` organization.

### Dependencies
- redis>=4.0.0

## [1.0.0] - 2026-01-06

### Added
- Initial package release
- Core ORM functionality with RedisORM class
- Field types: str, int, float, bool, dict with Optional support
- Query builder with comparison operators (==, !=, <, <=, >, >=)
- Logical operators (AND with &, OR with |)
- Automatic RediSearch index management via Migrator
- TTL operations (expire, remove_ttl, ttl)
- Batch operations (getMany, all, count)
- Custom Redis connection via Meta class
- Comprehensive documentation and examples
- Redis setup binaries and configuration templates
- Git-based installation support
- UV package manager compatibility

### Dependencies
- redis>=4.0.0,<7.0.0

## [Unreleased]

### Planned
- Connection pooling for better performance
- Async/await support
- Enhanced error messages with suggestions
- Type hints improvements
- Performance optimizations for large datasets
- macOS and Windows Redis binaries
