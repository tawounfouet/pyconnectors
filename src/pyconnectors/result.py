from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Optional


@dataclass
class ConnectorResult:
    """Standardized result structure for connector execution."""

    success: bool
    data: Any = None
    error: Optional[str] = None
    duration: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the result to a plain dictionary."""
        return asdict(self)
