"""
Structured logging system for connectors.

Provides an in-memory ring-buffer logger that can optionally flush to a
JSONL file or forward entries to a custom callback (database, webhook, etc.).
Zero external dependencies.
"""

from __future__ import annotations

import json
import logging
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_py_logger = logging.getLogger("pyconnectors")


class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ActionType(str, Enum):
    TEST = "test"
    EXECUTE = "execute"
    SEND = "send"
    FETCH = "fetch"
    AUTH = "auth"
    OTHER = "other"


@dataclass
class LogEntry:
    """A single connector log entry."""

    connector_name: str
    connector_type: str
    action: ActionType = ActionType.EXECUTE
    level: LogLevel = LogLevel.INFO
    message: str = ""
    success: bool = True
    duration_ms: int = 0
    request_data: Dict[str, Any] = field(default_factory=dict)
    response_data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        data["action"] = self.action.value
        data["level"] = self.level.value
        return data

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), default=str)


class ConnectorLogger:
    """
    Logger for connector operations.

    Stores entries in an in-memory ring-buffer and optionally writes
    to a JSONL file and/or forwards to a callback.
    """

    def __init__(
        self,
        log_file: Optional[str | Path] = None,
        on_log: Optional[Callable[[LogEntry], None]] = None,
        max_entries: int = 1000,
    ) -> None:
        self._entries: List[LogEntry] = []
        self._log_file = Path(log_file) if log_file else None
        self._on_log = on_log
        self._max_entries = max_entries

    # ── Core ───────────────────────────────────────────────────────────

    def log(self, entry: LogEntry) -> None:
        """Record a log entry."""
        # In-memory ring buffer
        self._entries.append(entry)
        if len(self._entries) > self._max_entries:
            self._entries = self._entries[-self._max_entries :]

        # Python logging bridge
        log_fn = getattr(_py_logger, entry.level.value, _py_logger.info)
        log_fn(
            "[%s] %s — %s (%dms)",
            entry.connector_name,
            entry.action.value,
            entry.message,
            entry.duration_ms,
        )

        # JSONL file
        if self._log_file:
            try:
                with open(self._log_file, "a") as f:
                    f.write(entry.to_json() + "\n")
            except OSError:
                _py_logger.warning("Failed to write log to %s", self._log_file)

        # Callback
        if self._on_log:
            try:
                self._on_log(entry)
            except Exception:
                _py_logger.warning("Log callback failed", exc_info=True)

    # ── Shortcut helpers ───────────────────────────────────────────────

    def log_test(
        self,
        connector_name: str,
        connector_type: str,
        success: bool,
        message: str,
        duration_ms: int = 0,
    ) -> LogEntry:
        entry = LogEntry(
            connector_name=connector_name,
            connector_type=connector_type,
            action=ActionType.TEST,
            level=LogLevel.INFO if success else LogLevel.ERROR,
            message=message,
            success=success,
            duration_ms=duration_ms,
        )
        self.log(entry)
        return entry

    def log_execution(
        self,
        connector_name: str,
        connector_type: str,
        success: bool,
        message: str = "",
        duration_ms: int = 0,
        request_data: Optional[Dict[str, Any]] = None,
        response_data: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
    ) -> LogEntry:
        entry = LogEntry(
            connector_name=connector_name,
            connector_type=connector_type,
            action=ActionType.EXECUTE,
            level=LogLevel.INFO if success else LogLevel.ERROR,
            message=message,
            success=success,
            duration_ms=duration_ms,
            request_data=request_data or {},
            response_data=response_data or {},
            error=error,
        )
        self.log(entry)
        return entry

    # ── Query ──────────────────────────────────────────────────────────

    @property
    def entries(self) -> List[LogEntry]:
        return list(self._entries)

    def filter(
        self,
        connector_name: Optional[str] = None,
        action: Optional[ActionType] = None,
        success: Optional[bool] = None,
        level: Optional[LogLevel] = None,
    ) -> List[LogEntry]:
        """Filter in-memory log entries."""
        result = self._entries
        if connector_name is not None:
            result = [e for e in result if e.connector_name == connector_name]
        if action is not None:
            result = [e for e in result if e.action == action]
        if success is not None:
            result = [e for e in result if e.success == success]
        if level is not None:
            result = [e for e in result if e.level == level]
        return result

    def clear(self) -> None:
        """Clear all in-memory entries."""
        self._entries.clear()
