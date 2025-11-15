# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2024-11-15

### Added

- **Initial Python Release**: Complete rewrite from TypeScript
- **Minimal Dependencies**: Only `requests` and `click` required
- **Data Provider Abstraction**: Clean interface for custom signal sources
- **Binance Futures Integration**: Full API support with testnet
- **Capital Management**: Proportional and fixed-amount allocation modes
- **Risk Management**: Directional price tolerance, position limits, leverage controls
- **Order History**: JSON-based persistence with deduplication
- **Follow Service**: Detects 6 types of position changes
- **Telegram Notifications**: Rich HTML formatting for alerts
- **CLI Interface**: 5 commands (agents, follow, status, profit, telegram-test)
- **Type Hints**: Full type annotations throughout
- **Basic Tests**: Unit tests for core functionality
- **Documentation**: Comprehensive README and guides

### Changed

- **Language**: TypeScript → Python 3.8+
- **Code Size**: ~16,700 lines → ~2,500 lines (85% reduction)
- **Dependencies**: 20+ packages → 2 packages
- **Startup Time**: ~2s → ~0.5s
- **Memory Usage**: ~50MB → ~30MB

### Features from TypeScript Version

All core features preserved:
- ✅ Data provider abstraction pattern
- ✅ Binance Futures API integration
- ✅ Capital allocation modes
- ✅ Risk management system
- ✅ Order history persistence
- ✅ Copy trading logic
- ✅ Telegram notifications
- ✅ Testnet support

### Philosophy

Focused on:
- Minimal dependencies
- Educational code quality
- Simplicity and readability
- Hackability and extensibility

## [1.x.x] - TypeScript Version

See [original TypeScript repository](https://github.com/lampts/chatDSN) for TypeScript version history.

---

## Version Guidelines

- **Major (X.0.0)**: Breaking changes, major rewrites
- **Minor (x.X.0)**: New features, backward compatible
- **Patch (x.x.X)**: Bug fixes, minor improvements

## Migration Notes

### From TypeScript to Python

Your existing `.env` file works with the Python version without changes. Order history format is compatible. See [Migration Guide](docs/migration.md) for details.
