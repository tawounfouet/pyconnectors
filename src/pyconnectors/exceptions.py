class PyConnectorsError(Exception):
    """Base exception for all PyConnectors errors."""

    pass


class ConnectorNotFoundError(PyConnectorsError, KeyError):
    """Raised when a connector is not found in the registry."""

    pass


class ConnectorConfigurationError(PyConnectorsError, ValueError):
    """Raised when there is an issue with connector configuration."""

    pass


class ConnectorExecutionError(PyConnectorsError, RuntimeError):
    """Raised when a connector fails to execute."""

    pass


class ConnectorInactiveError(PyConnectorsError, ValueError):
    """Raised when attempting to use an inactive connector."""

    pass


class ConnectorConnectionError(PyConnectorsError, ConnectionError):
    """Raised when a connection to an external service fails."""

    pass


class ConnectorAuthError(PyConnectorsError):
    """Raised when authentication fails."""

    pass


class ConnectorTimeoutError(PyConnectorsError, TimeoutError):
    """Raised when a connection or execution times out."""

    pass
