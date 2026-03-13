"""PyConnectors: A universal framework for accessing external services."""

from pyconnectors.auth import build_auth_headers
from pyconnectors.base import BaseConnector
from pyconnectors.config import AuthMethod, ConnectorConfig, ConnectorStatus
from pyconnectors.exceptions import (
    ConnectorAuthError,
    ConnectorConfigurationError,
    ConnectorConnectionError,
    ConnectorExecutionError,
    ConnectorInactiveError,
    ConnectorNotFoundError,
    ConnectorTimeoutError,
    PyConnectorsError,
)
from pyconnectors.factory import ConnectorFactory
from pyconnectors.logger import ActionType, ConnectorLogger, LogEntry, LogLevel
from pyconnectors.registry import ConnectorRegistry, connector
from pyconnectors.result import ConnectorResult

__version__ = "0.2.0"

__all__ = [
    # Core
    "BaseConnector",
    "ConnectorConfig",
    "ConnectorFactory",
    "ConnectorRegistry",
    "ConnectorResult",
    # Decorators
    "connector",
    # Auth
    "build_auth_headers",
    "AuthMethod",
    # Config enums
    "ConnectorStatus",
    # Logger
    "ConnectorLogger",
    "LogEntry",
    "LogLevel",
    "ActionType",
    # Exceptions
    "PyConnectorsError",
    "ConnectorNotFoundError",
    "ConnectorConfigurationError",
    "ConnectorExecutionError",
    "ConnectorInactiveError",
    "ConnectorConnectionError",
    "ConnectorAuthError",
    "ConnectorTimeoutError",
]
