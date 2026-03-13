import pytest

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


def test_base_exception():
    with pytest.raises(PyConnectorsError):
        raise PyConnectorsError("base")


def test_not_found_is_key_error():
    with pytest.raises(KeyError):
        raise ConnectorNotFoundError("missing")


def test_configuration_is_value_error():
    with pytest.raises(ValueError):
        raise ConnectorConfigurationError("bad config")


def test_execution_is_runtime_error():
    with pytest.raises(RuntimeError):
        raise ConnectorExecutionError("exec failed")


def test_inactive_is_value_error():
    with pytest.raises(ValueError):
        raise ConnectorInactiveError("inactive")


def test_connection_is_connection_error():
    with pytest.raises(ConnectionError):
        raise ConnectorConnectionError("refused")


def test_auth_error():
    with pytest.raises(PyConnectorsError):
        raise ConnectorAuthError("bad creds")


def test_timeout_is_timeout_error():
    with pytest.raises(TimeoutError):
        raise ConnectorTimeoutError("timed out")


def test_all_inherit_from_base():
    """Every custom exception should be a PyConnectorsError."""
    for exc_cls in (
        ConnectorNotFoundError,
        ConnectorConfigurationError,
        ConnectorExecutionError,
        ConnectorInactiveError,
        ConnectorConnectionError,
        ConnectorAuthError,
        ConnectorTimeoutError,
    ):
        assert issubclass(exc_cls, PyConnectorsError)
