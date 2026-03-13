from __future__ import annotations

import importlib
import logging
import time
from typing import Any, Dict, List, Optional, Tuple, Type, cast

from pyconnectors.base import BaseConnector
from pyconnectors.config import ConnectorConfig
from pyconnectors.exceptions import (
    ConnectorConfigurationError,
    ConnectorInactiveError,
    ConnectorNotFoundError,
)
from pyconnectors.logger import ConnectorLogger
from pyconnectors.registry import ConnectorRegistry
from pyconnectors.result import ConnectorResult

_logger = logging.getLogger("pyconnectors.factory")

# ── Auto-loading built-in connectors ───────────────────────────────────

_builtins_loaded = False

_BUILTIN_MODULES = [
    "pyconnectors.connectors.http",
    "pyconnectors.connectors.database",
    "pyconnectors.connectors.email",
    "pyconnectors.connectors.storage",
    "pyconnectors.connectors.social",
    "pyconnectors.connectors.payment",
    "pyconnectors.connectors.auth",
    "pyconnectors.connectors.fitness",
    "pyconnectors.connectors.messaging",
]


def _ensure_builtins_loaded() -> None:
    """Import all built-in connector modules so ``@connector`` decorators fire."""
    global _builtins_loaded
    if _builtins_loaded:
        return
    _builtins_loaded = True

    for mod_name in _BUILTIN_MODULES:
        try:
            importlib.import_module(mod_name)
        except ImportError:
            _logger.debug(
                "Built-in connector module '%s' not available (optional dependency).",
                mod_name,
            )
        except Exception:
            _logger.exception("Error loading connector module '%s'.", mod_name)


# ── Factory ────────────────────────────────────────────────────────────


class ConnectorFactory:
    """
    Factory for creating, executing, and testing connectors.

    Can be used as a **class** (``ConnectorFactory.create(…)``) for simple
    cases, or as an **instance** (``factory = ConnectorFactory(logger=…)``)
    when you need logging and convenience shortcuts.
    """

    def __init__(
        self,
        connector_logger: Optional[ConnectorLogger] = None,
        auto_load_builtins: bool = True,
    ) -> None:
        self.connector_logger = connector_logger or ConnectorLogger()
        if auto_load_builtins:
            _ensure_builtins_loaded()

    # ── Class-level (stateless) API — kept for backward compatibility ──

    @classmethod
    def create(
        cls,
        name: str,
        config: Optional[ConnectorConfig] = None,
        config_dict: Optional[Dict[str, Any]] = None,
        config_cls: Optional[Type[ConnectorConfig]] = None,
    ) -> BaseConnector:
        """
        Create a connector by name from the registry and inject its
        configuration.  This is the original lightweight class-method API.
        """
        _ensure_builtins_loaded()
        connector_cls = cast(Type[BaseConnector], ConnectorRegistry.get(name))

        if config is None:
            if config_dict is None:
                config_dict = {}
            if config_cls is None:
                config_cls = ConnectorConfig
            try:
                config = config_cls.from_dict(config_dict)
            except Exception as e:
                raise ConnectorConfigurationError(f"Failed to load connector config: {e}")

        return connector_cls(config)

    # ── Instance-level (stateful) API ──────────────────────────────────

    def get_connector(self, config: ConnectorConfig | Dict[str, Any]) -> BaseConnector:
        """
        Instantiate a connector from a config.

        Raises:
            ConnectorInactiveError: If the connector is marked inactive.
            ConnectorNotFoundError: If the type is not registered.
        """
        if isinstance(config, dict):
            config = ConnectorConfig.from_dict(config)

        if not config.is_active:
            raise ConnectorInactiveError(f"Connector '{config.name}' is inactive")

        # Use the first dotted segment or fall back to the raw name
        connector_name = config.params.get("connector_type") or config.name
        connector_cls = cast(Type[BaseConnector], ConnectorRegistry.get(connector_name))
        return connector_cls(config)

    def execute(
        self, name: str, config: ConnectorConfig | Dict[str, Any], **kwargs: Any
    ) -> ConnectorResult:
        """
        Shortcut: instantiate → safe_execute → log → return result.
        """
        if isinstance(config, dict):
            config = ConnectorConfig.from_dict(config)

        conn = self.create(name, config=config)
        start = time.perf_counter()
        result = conn.safe_execute(**kwargs)
        elapsed_ms = int((time.perf_counter() - start) * 1000)

        self.connector_logger.log_execution(
            connector_name=config.name or name,
            connector_type=name,
            success=result.success,
            message=result.error or "OK",
            duration_ms=elapsed_ms,
            request_data=kwargs,
            response_data=result.data if isinstance(result.data, dict) else {},
            error=result.error,
        )

        config.increment_usage()
        return result

    def test_connector(
        self, name: str, config: ConnectorConfig | Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Test a connector's connectivity.

        Returns:
            ``(success, message)``
        """
        if isinstance(config, dict):
            config = ConnectorConfig.from_dict(config)

        conn = self.create(name, config=config)

        start = time.perf_counter()
        try:
            success, message = conn.test_connection()
        except Exception as e:
            success, message = False, f"Exception: {e}"
        elapsed_ms = int((time.perf_counter() - start) * 1000)

        self.connector_logger.log_test(
            connector_name=config.name or name,
            connector_type=name,
            success=success,
            message=message,
            duration_ms=elapsed_ms,
        )

        if success:
            config.mark_active()
        else:
            config.mark_error(message)

        return success, message

    # ── Helpers ─────────────────────────────────────────────────────────

    @staticmethod
    def list_types() -> List[str]:
        """List all registered connector names."""
        _ensure_builtins_loaded()
        return ConnectorRegistry.list_names()

    @staticmethod
    def is_registered(name: str) -> bool:
        _ensure_builtins_loaded()
        return ConnectorRegistry.is_registered(name)
