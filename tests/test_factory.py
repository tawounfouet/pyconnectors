import pytest
from typing import Any, Tuple

from pyconnectors.base import BaseConnector
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
from pyconnectors.exceptions import ConnectorConfigurationError, ConnectorInactiveError
from pyconnectors.logger import ConnectorLogger
from pyconnectors.registry import ConnectorRegistry
from pyconnectors.result import ConnectorResult


class FactoryTestConnector(BaseConnector):
    def execute(self, **kwargs: Any) -> Any:
        return self.config.params.get("value")

    def test_connection(self) -> Tuple[bool, str]:
        return True, "Factory connector OK"


@pytest.fixture(autouse=True)
def register_test_connector():
    ConnectorRegistry.register("factory.test", FactoryTestConnector)
    yield


# ── Class-level API (backward compat) ────────────────────────────────


def test_factory_create_with_dict():
    conn = ConnectorFactory.create("factory.test", config_dict={"value": 42})
    assert conn.execute() == 42
    assert isinstance(conn.config, ConnectorConfig)


def test_factory_create_with_config():
    config = ConnectorConfig(params={"value": 100})
    conn = ConnectorFactory.create("factory.test", config=config)
    assert conn.execute() == 100
    assert conn.config is config


def test_factory_create_without_config():
    conn = ConnectorFactory.create("factory.test")
    assert conn.execute() is None


def test_factory_create_with_invalid_config_cls():
    class BrokenConfig:
        @classmethod
        def from_dict(cls, data):
            raise ValueError("Broken")

    with pytest.raises(ConnectorConfigurationError):
        ConnectorFactory.create("factory.test", config_cls=BrokenConfig)


# ── Instance-level API ────────────────────────────────────────────────


def test_factory_execute():
    logger = ConnectorLogger()
    factory = ConnectorFactory(connector_logger=logger, auto_load_builtins=False)

    config = ConnectorConfig(name="ExecTest", params={"value": 77})
    result = factory.execute("factory.test", config)

    assert isinstance(result, ConnectorResult)
    assert result.success is True
    assert result.data == 77
    assert len(logger.entries) == 1
    assert logger.entries[0].success is True


def test_factory_test_connector():
    logger = ConnectorLogger()
    factory = ConnectorFactory(connector_logger=logger, auto_load_builtins=False)

    config = ConnectorConfig(name="TestConn")
    ok, msg = factory.test_connector("factory.test", config)

    assert ok is True
    assert "Factory connector OK" in msg
    assert len(logger.entries) == 1


def test_factory_inactive_connector():
    factory = ConnectorFactory(auto_load_builtins=False)
    config = ConnectorConfig(name="Inactive", is_active=False)
    config.params["connector_type"] = "factory.test"

    with pytest.raises(ConnectorInactiveError):
        factory.get_connector(config)


def test_factory_list_types():
    ConnectorRegistry.register("factory.test", FactoryTestConnector)
    names = ConnectorFactory.list_types()
    assert "factory.test" in names
