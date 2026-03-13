from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Type

from pyconnectors.exceptions import ConnectorNotFoundError

_logger = logging.getLogger("pyconnectors.registry")


class ConnectorRegistry:
    """Registry to dynamically keep track of available connectors."""

    _connectors: Dict[str, Type[Any]] = {}

    @classmethod
    def register(cls, name: str, connector_cls: Type[Any]) -> None:
        """
        Register a connector class by name.

        Validates that *connector_cls* is a subclass of ``BaseConnector``
        and logs a warning when overwriting an existing registration.
        """
        from pyconnectors.base import BaseConnector

        if not issubclass(connector_cls, BaseConnector):
            raise TypeError(f"{connector_cls!r} must be a subclass of BaseConnector")

        if name in cls._connectors:
            _logger.warning(
                "Connector '%s' already registered — overwriting with %s",
                name,
                connector_cls.__name__,
            )

        cls._connectors[name] = connector_cls
        _logger.debug("Registered connector: %s → %s", name, connector_cls.__name__)

    @classmethod
    def get(cls, name: str) -> Type[Any]:
        """Get a connector class by name."""
        if name not in cls._connectors:
            raise ConnectorNotFoundError(
                f"Connector '{name}' not found in registry. " f"Available: {cls.list_names()}"
            )
        return cls._connectors[name]

    @classmethod
    def is_registered(cls, name: str) -> bool:
        """Check whether a connector name is registered."""
        return name in cls._connectors

    @classmethod
    def list_connectors(cls) -> Dict[str, Type[Any]]:
        """Return a copy of the full registry."""
        return cls._connectors.copy()

    @classmethod
    def list_names(cls) -> List[str]:
        """Return sorted list of registered connector names."""
        return sorted(cls._connectors.keys())

    @classmethod
    def clear(cls) -> None:
        """Clear the registry (useful for tests)."""
        cls._connectors.clear()


def connector(name: str) -> Callable[[Type[Any]], Type[Any]]:
    """Decorator to register a connector in the registry."""

    def wrapper(cls: Type[Any]) -> Type[Any]:
        ConnectorRegistry.register(name, cls)
        return cls

    return wrapper
