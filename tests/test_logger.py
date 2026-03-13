import json

import pytest

from pyconnectors.logger import (
    ActionType,
    ConnectorLogger,
    LogEntry,
    LogLevel,
)


# ── LogEntry ──────────────────────────────────────────────────────────


def test_log_entry_defaults():
    entry = LogEntry(connector_name="api", connector_type="http")
    assert entry.success is True
    assert entry.action == ActionType.EXECUTE
    assert entry.level == LogLevel.INFO
    assert entry.id  # uuid generated


def test_log_entry_to_dict():
    entry = LogEntry(
        connector_name="api",
        connector_type="http",
        action=ActionType.TEST,
        level=LogLevel.ERROR,
        message="fail",
        success=False,
        duration_ms=42,
        error="timeout",
    )
    d = entry.to_dict()
    assert d["connector_name"] == "api"
    assert d["action"] == "test"
    assert d["level"] == "error"
    assert d["error"] == "timeout"
    assert isinstance(d["timestamp"], str)  # ISO format


def test_log_entry_to_json():
    entry = LogEntry(connector_name="x", connector_type="y")
    s = entry.to_json()
    data = json.loads(s)
    assert data["connector_name"] == "x"


# ── ConnectorLogger ──────────────────────────────────────────────────


def test_logger_in_memory():
    logger = ConnectorLogger()
    entry = LogEntry(connector_name="a", connector_type="http")
    logger.log(entry)

    assert len(logger.entries) == 1
    assert logger.entries[0] is entry


def test_logger_ring_buffer():
    logger = ConnectorLogger(max_entries=3)
    for i in range(5):
        logger.log(LogEntry(connector_name=str(i), connector_type="http"))

    assert len(logger.entries) == 3
    assert logger.entries[0].connector_name == "2"


def test_logger_file_output(tmp_path):
    log_file = tmp_path / "log.jsonl"
    logger = ConnectorLogger(log_file=log_file)

    logger.log(LogEntry(connector_name="f", connector_type="http", message="hello"))

    lines = log_file.read_text().strip().split("\n")
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["connector_name"] == "f"
    assert data["message"] == "hello"


def test_logger_callback():
    received = []
    logger = ConnectorLogger(on_log=lambda e: received.append(e))

    entry = LogEntry(connector_name="cb", connector_type="http")
    logger.log(entry)

    assert len(received) == 1
    assert received[0] is entry


def test_log_test_shortcut():
    logger = ConnectorLogger()
    entry = logger.log_test(
        connector_name="db",
        connector_type="postgresql",
        success=True,
        message="Connected",
        duration_ms=10,
    )
    assert entry.action == ActionType.TEST
    assert entry.level == LogLevel.INFO
    assert entry.success is True
    assert len(logger.entries) == 1


def test_log_execution_shortcut():
    logger = ConnectorLogger()
    entry = logger.log_execution(
        connector_name="api",
        connector_type="http",
        success=False,
        message="Timeout",
        duration_ms=5000,
        error="Timeout",
    )
    assert entry.action == ActionType.EXECUTE
    assert entry.level == LogLevel.ERROR
    assert entry.error == "Timeout"


def test_filter():
    logger = ConnectorLogger()
    logger.log_test("a", "http", True, "ok")
    logger.log_execution("a", "http", True, "ok")
    logger.log_test("b", "http", False, "fail")

    assert len(logger.filter(connector_name="a")) == 2
    assert len(logger.filter(action=ActionType.TEST)) == 2
    assert len(logger.filter(success=False)) == 1
    assert len(logger.filter(level=LogLevel.ERROR)) == 1


def test_clear():
    logger = ConnectorLogger()
    logger.log(LogEntry(connector_name="x", connector_type="y"))
    assert len(logger.entries) == 1
    logger.clear()
    assert len(logger.entries) == 0


def test_callback_error_does_not_propagate():
    """A broken callback should not crash the logger."""

    def bad_callback(entry):
        raise RuntimeError("boom")

    logger = ConnectorLogger(on_log=bad_callback)
    # Should not raise
    logger.log(LogEntry(connector_name="safe", connector_type="http"))
    assert len(logger.entries) == 1
