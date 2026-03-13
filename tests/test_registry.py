import pytest
from typing import Any
from pyconnectors.base import BaseConnector
from pyconnectors.registry import ConnectorRegistry, connector
from pyconnectors.exceptions import ConnectorNotFoundError


def test_registry_decorator():
    @connector("test.dummy")
    class DummyConnector(BaseConnector):
        def execute(self) -> Any:
            return "dummy"

    registered = ConnectorRegistry.get("test.dummy")
    assert registered is DummyConnector


def test_registry_not_found():
    with pytest.raises(ConnectorNotFoundError):
        ConnectorRegistry.get("non.existent")


def test_registry_list_and_clear():
    @connector("test.one")
    class One(BaseConnector):
        def execute(self):
            pass

    @connector("test.two")
    class Two(BaseConnector):
        def execute(self):
            pass

    connectors = ConnectorRegistry.list_connectors()
    assert "test.one" in connectors
    assert "test.two" in connectors

    assert ConnectorRegistry.is_registered("test.one") is True
    assert ConnectorRegistry.is_registered("non.existent") is False

    names = ConnectorRegistry.list_names()
    assert isinstance(names, list)
    assert "test.one" in names

    ConnectorRegistry.clear()
    assert len(ConnectorRegistry.list_connectors()) == 0


def test_registry_rejects_non_base_connector():
    class NotAConnector:
        pass

    with pytest.raises(TypeError):
        ConnectorRegistry.register("bad", NotAConnector)


def test_registry_overwrite_warning(caplog):
    @connector("test.overwrite")
    class First(BaseConnector):
        def execute(self):
            pass

    import logging

    with caplog.at_level(logging.WARNING, logger="pyconnectors.registry"):

        @connector("test.overwrite")
        class Second(BaseConnector):
            def execute(self):
                pass

    assert ConnectorRegistry.get("test.overwrite") is Second
    assert any("already registered" in r.message for r in caplog.records)
