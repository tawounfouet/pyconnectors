import json
import os
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from pyconnectors.exceptions import ConnectorConfigurationError


# ── Enums ──────────────────────────────────────────────────────────────────


class AuthMethod(str, Enum):
    """Supported authentication methods."""

    NONE = "none"
    API_KEY = "api_key"
    BEARER = "bearer"
    BASIC = "basic"
    OAUTH2 = "oauth2"
    CUSTOM = "custom"


class ConnectorStatus(str, Enum):
    """Connector lifecycle status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"


# ── ConnectorConfig ────────────────────────────────────────────────────────


@dataclass
class ConnectorConfig:
    """
    Base configuration for all connectors.

    Supports both a flat ``params`` dict for simple use-cases and explicit
    ``secrets`` / ``auth_method`` fields for structured configurations.
    """

    # Identity
    name: str = ""
    # Extra parameters dynamically loaded
    params: Dict[str, Any] = field(default_factory=dict)
    # Secrets separated from params (never serialized by default)
    secrets: Dict[str, Any] = field(default_factory=dict)
    # Authentication
    auth_method: AuthMethod = AuthMethod.NONE

    # Lifecycle
    status: ConnectorStatus = ConnectorStatus.ACTIVE
    is_active: bool = True
    tags: List[str] = field(default_factory=list)

    # Metadata
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = None
    usage_count: int = 0

    # ── Merged config ──────────────────────────────────────────────────

    def get_merged_config(self) -> Dict[str, Any]:
        """Return ``params`` merged with ``secrets``."""
        merged = dict(self.params)
        merged.update(self.secrets)
        return merged

    # ── Lifecycle helpers ──────────────────────────────────────────────

    def increment_usage(self) -> None:
        self.usage_count += 1
        self.updated_at = datetime.now(timezone.utc)

    def mark_active(self) -> None:
        self.status = ConnectorStatus.ACTIVE
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)

    def mark_error(self, message: str = "") -> None:
        self.status = ConnectorStatus.ERROR
        self.updated_at = datetime.now(timezone.utc)

    def mark_inactive(self) -> None:
        self.status = ConnectorStatus.INACTIVE
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)

    # ── Constructors ───────────────────────────────────────────────────

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConnectorConfig":
        """Load configuration from a dictionary."""
        known_fields = {f.name for f in cls.__dataclass_fields__.values() if f.name != "params"}
        params: Dict[str, Any] = {}
        init_kwargs: Dict[str, Any] = {}

        for k, v in data.items():
            if k in known_fields:
                # Coerce auth_method string → enum
                if k == "auth_method" and isinstance(v, str):
                    v = AuthMethod(v)
                elif k == "status" and isinstance(v, str):
                    v = ConnectorStatus(v)
                init_kwargs[k] = v
            else:
                params[k] = v

        # Merge any extra params with explicitly passed ones
        if "params" in init_kwargs:
            existing = init_kwargs["params"]
            if isinstance(existing, dict):
                existing.update(params)
        elif params:
            init_kwargs["params"] = params

        return cls(**init_kwargs)

    @classmethod
    def from_json_file(cls, filepath: str | Path) -> "ConnectorConfig":
        """Load configuration from a JSON file."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise ConnectorConfigurationError(f"Configuration file not found: {filepath}")

        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            return cls.from_dict(data)
        except json.JSONDecodeError as e:
            raise ConnectorConfigurationError(f"Invalid JSON configuration file: {e}")

    @classmethod
    def from_env(cls, prefix: str) -> "ConnectorConfig":
        """
        Load configuration from environment variables with a specific prefix.

        JSON-encoded values are supported for ``params``, ``secrets``, and ``tags``.
        """
        data: Dict[str, Any] = {}
        p = prefix.upper()

        for key, value in os.environ.items():
            if key.startswith(p):
                k = key[len(p) :].lower()
                # Attempt to parse JSON for known dict/list fields
                if k in ("params", "secrets", "tags"):
                    try:
                        data[k] = json.loads(value)
                    except (json.JSONDecodeError, TypeError):
                        data[k] = value
                else:
                    data[k] = value

        return cls.from_dict(data)

    # ── Serialization ──────────────────────────────────────────────────

    def to_dict(self, include_secrets: bool = False) -> Dict[str, Any]:
        """Serialize to a dictionary. Secrets are excluded by default."""
        data = asdict(self)
        if not include_secrets:
            data.pop("secrets", None)
        # Convert enums and datetimes to strings
        for k, v in data.items():
            if isinstance(v, Enum):
                data[k] = v.value
            elif isinstance(v, datetime):
                data[k] = v.isoformat()
        return data

    def to_json(self, path: str | Path, include_secrets: bool = False) -> None:
        """Save configuration to a JSON file."""
        data = self.to_dict(include_secrets=include_secrets)
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def __str__(self) -> str:
        label = self.name or self.id[:8]
        return f"ConnectorConfig({label})"

    def __repr__(self) -> str:
        label = self.name or self.id[:8]
        return f"<ConnectorConfig name={label!r} status={self.status.value}>"
