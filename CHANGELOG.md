# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] — 2026-03-13

### Added
- **`auth.py`**: Centralized `build_auth_headers()` helper supporting API Key, Bearer, Basic, and OAuth2.
- **`logger.py`**: Structured `ConnectorLogger` with `LogEntry` dataclass, in-memory ring-buffer, JSONL file output, and callback support. Includes `LogLevel` and `ActionType` enums, `filter()` and `clear()` methods.
- **`ConnectorConfig`**: `secrets` field (separated from `params`, excluded from serialization by default), `auth_method` (enum), `name`, `id` (UUID), `status`/`is_active` lifecycle, `tags`, `created_at`/`updated_at`, `usage_count`. New methods: `get_merged_config()`, `increment_usage()`, `mark_active()`, `mark_error()`, `mark_inactive()`, `to_dict()`, `to_json()`, `from_env()` with JSON-encoded secrets/params support.
- **`BaseConnector`**: `test_connection()` (with default implementation), `get_auth_headers()`, `get_merged_config()`, `name`/`is_active` properties. Accepts `dict` in `__init__`.
- **`ConnectorRegistry`**: `issubclass(BaseConnector)` validation on register, duplicate overwrite warning, `is_registered()`, `list_names()`.
- **`ConnectorFactory`**: Instance-level API with injectable `ConnectorLogger` — `get_connector()`, `execute()`, `test_connector()`, `list_types()`, `is_registered()`. Auto-loads built-in connector modules. Class-level `create()` kept for backward compatibility.
- **Exceptions**: `ConnectorInactiveError`, `ConnectorConnectionError`, `ConnectorAuthError`, `ConnectorTimeoutError` — all with mixed builtin inheritance (e.g., `ConnectorTimeoutError(PyConnectorsError, TimeoutError)`).
- **`ConnectorResult.to_dict()`**: Serialization method.
- **Tests**: `test_auth_utils.py`, `test_logger.py`, `test_exceptions.py` — 56 total tests (up from 34).

### Changed
- `ConnectorNotFoundError` now inherits from `KeyError`.
- `ConnectorConfigurationError` now inherits from `ValueError`.
- `ConnectorExecutionError` now inherits from `RuntimeError`.
- Bumped version to `0.2.0`.

## [0.1.0]

### Added
- Initial core architecture (0-dependency).
- Framework components: BaseConnector, ConnectorConfig, ConnectorFactory, ConnectorRegistry, ConnectorResult, exceptions.
- Hooks for pre_execute, post_execute, on_error.
- Connectors: HTTP (REST), Database (PostgreSQL), Email (SMTP), Messaging (placeholder), Storage (S3), Social (Slack).
- Typer/Rich CLI interface (`list`, `inspect`, `run`, `test`).
- Contrib modules for Django and FastAPI.
- Unit testing with pytest and mocking.
- Source distribution layout (`src/pyconnectors`).
- Complete `pyproject.toml` with Ruff, Black, Mypy, and Pytest configuration.
