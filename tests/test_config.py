import json
import pytest

from pyconnectors.config import AuthMethod, ConnectorConfig, ConnectorStatus
from pyconnectors.exceptions import ConnectorConfigurationError


def test_config_from_dict():
    data = {"host": "localhost", "port": 5432}
    config = ConnectorConfig.from_dict(data)
    assert config.params["host"] == "localhost"
    assert config.params["port"] == 5432


def test_config_from_dict_with_name_and_secrets():
    data = {
        "name": "My API",
        "auth_method": "bearer",
        "secrets": {"bearer_token": "tok123"},
        "base_url": "https://api.example.com",
    }
    config = ConnectorConfig.from_dict(data)
    assert config.name == "My API"
    assert config.auth_method == AuthMethod.BEARER
    assert config.secrets == {"bearer_token": "tok123"}
    assert config.params["base_url"] == "https://api.example.com"


def test_config_from_json_file(tmp_path):
    data = {"name": "File API", "api_key": "secret123"}
    filepath = tmp_path / "config.json"
    with open(filepath, "w") as f:
        json.dump(data, f)

    config = ConnectorConfig.from_json_file(str(filepath))
    assert config.name == "File API"
    assert config.params["api_key"] == "secret123"


def test_config_from_json_file_not_found():
    with pytest.raises(ConnectorConfigurationError):
        ConnectorConfig.from_json_file("non_existent.json")


def test_config_from_env(monkeypatch):
    monkeypatch.setenv("PYCONN_DB_HOST", "db.local")
    monkeypatch.setenv("PYCONN_DB_PORT", "5432")

    config = ConnectorConfig.from_env("PYCONN_")
    assert config.params["db_host"] == "db.local"
    assert config.params["db_port"] == "5432"


def test_config_from_env_with_json_secrets(monkeypatch):
    monkeypatch.setenv("MYAPI_NAME", "EnvAPI")
    monkeypatch.setenv("MYAPI_SECRETS", '{"bearer_token": "xxx"}')
    monkeypatch.setenv("MYAPI_AUTH_METHOD", "bearer")

    config = ConnectorConfig.from_env("MYAPI_")
    assert config.name == "EnvAPI"
    assert config.secrets == {"bearer_token": "xxx"}
    assert config.auth_method == AuthMethod.BEARER


def test_config_lifecycle():
    config = ConnectorConfig(name="test")
    assert config.is_active is True
    assert config.status == ConnectorStatus.ACTIVE

    config.mark_inactive()
    assert config.is_active is False
    assert config.status == ConnectorStatus.INACTIVE

    config.mark_active()
    assert config.is_active is True

    config.mark_error("oops")
    assert config.status == ConnectorStatus.ERROR

    config.increment_usage()
    assert config.usage_count == 1
    assert config.updated_at is not None


def test_config_to_dict_excludes_secrets():
    config = ConnectorConfig(name="s", secrets={"key": "val"})
    d = config.to_dict()
    assert "secrets" not in d
    d_full = config.to_dict(include_secrets=True)
    assert d_full["secrets"] == {"key": "val"}


def test_config_get_merged():
    config = ConnectorConfig(
        params={"base_url": "http://x"},
        secrets={"token": "abc"},
    )
    merged = config.get_merged_config()
    assert merged == {"base_url": "http://x", "token": "abc"}


def test_config_to_json(tmp_path):
    config = ConnectorConfig(name="json_test", params={"a": 1})
    path = tmp_path / "out.json"
    config.to_json(path)
    with open(path) as f:
        data = json.load(f)
    assert data["name"] == "json_test"
    assert "secrets" not in data
