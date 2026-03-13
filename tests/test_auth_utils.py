# filepath: /Users/awf/Projects/software-engineering/python-packages/pyconnectors/pyconnectors/tests/test_auth.py
import base64

from pyconnectors.auth import build_auth_headers
from pyconnectors.config import AuthMethod


def test_bearer_auth():
    headers = build_auth_headers("bearer", {"bearer_token": "tok123"})
    assert headers == {"Authorization": "Bearer tok123"}


def test_bearer_auth_with_access_token():
    headers = build_auth_headers(AuthMethod.BEARER, {"access_token": "acc456"})
    assert headers == {"Authorization": "Bearer acc456"}


def test_bearer_auth_prefers_bearer_token():
    headers = build_auth_headers("bearer", {"bearer_token": "bt", "access_token": "at"})
    assert headers == {"Authorization": "Bearer bt"}


def test_api_key_default_header():
    headers = build_auth_headers("api_key", {"api_key": "mykey"})
    assert headers == {"X-API-Key": "mykey"}


def test_api_key_custom_header():
    headers = build_auth_headers("api_key", {"api_key": "k", "api_key_header": "X-Token"})
    assert headers == {"X-Token": "k"}


def test_basic_auth():
    headers = build_auth_headers("basic", {"username": "user", "password": "pass"})
    expected = base64.b64encode(b"user:pass").decode()
    assert headers == {"Authorization": f"Basic {expected}"}


def test_basic_auth_no_username():
    headers = build_auth_headers("basic", {"password": "pass"})
    assert headers == {}


def test_oauth2_auth():
    headers = build_auth_headers("oauth2", {"access_token": "oat"})
    assert headers == {"Authorization": "Bearer oat"}


def test_none_auth():
    headers = build_auth_headers("none", {"api_key": "k"})
    assert headers == {}


def test_custom_auth_returns_empty():
    headers = build_auth_headers("custom", {"anything": "x"})
    assert headers == {}


def test_auth_method_enum_accepted():
    headers = build_auth_headers(AuthMethod.BEARER, {"bearer_token": "t"})
    assert "Authorization" in headers
