# Quickstart

Get up and running with PyConnectors in five minutes.

---

## Installation

```bash
# Recommended — with uv (avoids PEP 668 restrictions on macOS/Linux)
uv pip install pyconnectors

# Or with pip (inside a virtual environment)
pip install pyconnectors

# Development install (editable)
uv pip install -e "."
```

Install optional extras for specific connector families:

```bash
uv pip install "pyconnectors[postgresql]"   # PostgreSQL
uv pip install "pyconnectors[s3]"           # Amazon S3 (boto3)
uv pip install "pyconnectors[auth]"         # JWT (PyJWT)
uv pip install "pyconnectors[email]"        # Resend transactional email
```

---

## Your First Connector

```python
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.http.rest  # noqa — triggers registration

# 1. Configure
config = ConnectorConfig(params={"timeout": 10})

# 2. Create via Factory
http = ConnectorFactory.create("http.rest", config=config)

# 3. Execute — never raises, always returns ConnectorResult
result = http.safe_execute("GET", "https://jsonplaceholder.typicode.com/todos/1")

if result.success:
    print(f"✅  {result.data['body']}  ({result.duration:.2f}s)")
else:
    print(f"❌  {result.error}")
```

---

## Loading Configuration

### From a JSON file

```python
config = ConnectorConfig.from_json_file("config.json")
```

```json
{
  "timeout": 30,
  "retries": 3,
  "base_url": "https://api.example.com",
  "api_key": "your_key"
}
```

### From environment variables

```bash
export MYAPP_API_KEY=secret
export MYAPP_TIMEOUT=30
```

```python
config = ConnectorConfig.from_env("MYAPP_")
# → params = {"api_key": "secret", "timeout": "30"}
```

---

## Lifecycle Hooks

```python
def on_done(connector, result, *args, **kwargs):
    print(f"Finished in {result.duration:.3f}s — success={result.success}")

http.add_hook("post_execute", on_done)
http.add_hook("on_error",     lambda c, r, *a, **kw: print("Error:", r.error))
```

| Hook | Fires |
|------|-------|
| `pre_execute` | Before each call |
| `post_execute` | After every successful call |
| `on_error` | When `execute()` raises |

---

## Using the CLI

```bash
# List all registered connectors
con list

# Inspect a specific connector
con inspect http.rest

# Run from a JSON config
con run config.json
```

See the [CLI guide](cli.md) for full reference.

---

## Next Steps

- 📖 **[Examples guide](examples.md)** — runnable scripts for every connector family (HTTP, database, email, S3, OAuth2, …)
- 🏗️ **[Architecture](architecture.md)** — class hierarchy, registry, result model
- 🖥️ **[CLI reference](cli.md)** — all commands and shell shortcuts
- 🤝 **[Contributing](contributing.md)** — how to add a new connector
