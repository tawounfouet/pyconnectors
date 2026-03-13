"""
Centralized authentication utilities.

Provides a pure-function helper to generate HTTP auth headers
from a connector's merged configuration.
"""

import base64
from typing import Any, Dict

from pyconnectors.config import AuthMethod


def build_auth_headers(
    auth_method: str | AuthMethod,
    config: Dict[str, Any],
) -> Dict[str, str]:
    """
    Build HTTP authentication headers from a merged config dict.

    Args:
        auth_method: The authentication strategy to apply.
        config: Merged configuration (params + secrets).

    Returns:
        A dict of HTTP headers to inject into requests.

    Examples:
        >>> build_auth_headers("bearer", {"bearer_token": "abc123"})
        {'Authorization': 'Bearer abc123'}

        >>> build_auth_headers("api_key", {"api_key": "k", "api_key_header": "X-Token"})
        {'X-Token': 'k'}
    """
    auth = AuthMethod(auth_method) if isinstance(auth_method, str) else auth_method
    headers: Dict[str, str] = {}

    if auth == AuthMethod.API_KEY:
        api_key = config.get("api_key", "")
        header_name = config.get("api_key_header", "X-API-Key")
        if api_key:
            headers[header_name] = api_key

    elif auth == AuthMethod.BEARER:
        token = config.get("bearer_token") or config.get("access_token", "")
        if token:
            headers["Authorization"] = f"Bearer {token}"

    elif auth == AuthMethod.BASIC:
        username = config.get("username", "")
        password = config.get("password", "")
        if username:
            encoded = base64.b64encode(f"{username}:{password}".encode()).decode()
            headers["Authorization"] = f"Basic {encoded}"

    elif auth == AuthMethod.OAUTH2:
        token = config.get("access_token", "")
        if token:
            headers["Authorization"] = f"Bearer {token}"

    return headers
