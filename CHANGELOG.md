# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.1] — 2026-03-13

### Added
- **`examples/14_real_databases.py`**: End-to-end example connecting to live PostgreSQL, MySQL, MongoDB and Redis instances. Reads credentials from `.env` via `python-dotenv`. Each section performs a full create / read / write / delete cycle then cleans up.
- **`.env.example`**: Complete template for all connector families (database, HTTP, auth, email, storage, social, payment, fitness) using `<SERVICE>_URL` naming convention compatible with Heroku, Railway, Render, Fly.io, etc.
- **`.vscode/settings.json`**: Pins `python.defaultInterpreterPath` to `${workspaceFolder}/.venv/bin/python` so VS Code activates the correct interpreter.

### Changed
- **`database.mysql`**: Added URL parsing via `urllib.parse.urlparse`. Connector now accepts `url`, `database_url`, or `mysql_url` in addition to individual `host`/`port`/`user`/`password`/`database` params.
- **`database.postgresql`**: Already accepted `dsn` / `url` / `database_url` — no change, documented explicitly.
- **`database.mongodb`**: Already accepted `uri` / `url` / `database_url` — no change, documented explicitly.
- **`database.redis`**: Already accepted `url` / `database_url` / `redis_url` — no change, documented explicitly.
- **`docs/connectors/database.md`**: Full rewrite — URL alias table, per-connector configuration reference, `.env` naming convention, link to example 14.
- **`docs/examples.md`**: Added example 14 to the table of contents and added a full documentation section.
- **`README.md`**: Updated example count (13 → 14) in the docs table and project structure block.

### Fixed
- **Shell VIRTUAL_ENV warning**: `uv run` was emitting `VIRTUAL_ENV does not match the project environment path` because VS Code injects a stale `VIRTUAL_ENV` into every terminal it spawns. Fixed by adding `unset VIRTUAL_ENV` to `~/.zshenv` (runs before every shell) and `export UV_PROJECT_ENVIRONMENT=...` to `~/.zshrc`.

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
