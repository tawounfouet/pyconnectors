# Database Connectors

Database connectors enable programmatic interactions with SQL and NoSQL engines. They abstract away driver initialization logic while exposing straightforward `execute` methods.

Every database connector supports being configured from a **URL** (the standard used by Heroku, Railway, Render, Fly.io, Supabase, Neon, etc.) as well as individual parameters. Store URLs in a `.env` file and load them with `python-dotenv`.

---

## Quick comparison

| Connector | Driver | Install extra | URL param key | URL format |
|---|---|---|---|---|
| `database.postgresql` | `psycopg` | `postgresql` | `dsn` / `url` / `database_url` | `postgres://user:pass@host:5432/db` |
| `database.mysql` | `pymysql` | `mysql` | `url` / `database_url` / `mysql_url` | `mysql://user:pass@host:3306/db` |
| `database.mongodb` | `pymongo` | `mongodb` | `uri` / `url` / `database_url` | `mongodb://user:pass@host:27017/` |
| `database.redis` | `redis-py` | `redis` | `url` / `database_url` / `redis_url` | `redis://default:pass@host:6379/0` |
| `database.sqlite` | stdlib `sqlite3` | — | `database` | `:memory:` or file path |

---

## `database.postgresql`

**Requires:** `psycopg` — install with `uv pip install "pyconnectors[postgresql]"`

### Configuration

The connector accepts any of the following keys (first non-empty wins):

| Key | Description |
|---|---|
| `dsn` | Postgres connection string |
| `url` | Alias for `dsn` |
| `database_url` | Generic PaaS alias |

### Usage

```python
import os
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.database.postgresql  # noqa

# From a URL (PaaS / .env style)
config = ConnectorConfig(params={"url": os.environ["POSTGRES_URL"]})
pg = ConnectorFactory.create("database.postgresql", config=config)

# DDL
pg.safe_execute("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL
    )
""")

# DML — positional params use %s
pg.safe_execute("INSERT INTO users (name) VALUES (%s)", ("Alice",))

# Query
result = pg.safe_execute("SELECT id, name FROM users")
if result.success:
    for row in result.data:
        print(row)   # (1, 'Alice')
```

---

## `database.mysql`

**Requires:** `pymysql` + `cryptography` — install with `uv pip install "pyconnectors[mysql]" cryptography`

> The `cryptography` package is required when the MySQL server uses `caching_sha2_password` (MySQL 8 default).

### Configuration

The connector accepts a URL **or** individual parameters:

| Key | Description |
|---|---|
| `url` | MySQL connection URL |
| `database_url` | Generic PaaS alias |
| `mysql_url` | Explicit alias |
| `host` | Default `localhost` |
| `port` | Default `3306` |
| `user` | MySQL username |
| `password` | MySQL password |
| `database` | Database name |

### Usage

```python
import os
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.database.mysql  # noqa

# From a URL
config = ConnectorConfig(params={"url": os.environ["MYSQL_URL"]})
mysql = ConnectorFactory.create("database.mysql", config=config)

# From individual params
config = ConnectorConfig(params={
    "host": os.environ["MYSQL_HOST"],
    "port": int(os.environ["MYSQL_PORT"]),
    "user": os.environ["MYSQL_USER"],
    "password": os.environ["MYSQL_PASSWORD"],
    "database": os.environ["MYSQL_DATABASE"],
})
mysql = ConnectorFactory.create("database.mysql", config=config)

result = mysql.safe_execute("SELECT VERSION()")
print(result.data)
```

---

## `database.mongodb`

**Requires:** `pymongo` — install with `uv pip install "pyconnectors[mongodb]"`

### Configuration

| Key | Description |
|---|---|
| `uri` | MongoDB connection URI |
| `url` | Alias for `uri` |
| `database_url` | Generic PaaS alias |
| `database` | Target database name (**required**) |

### Usage

```python
import os
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.database.mongodb  # noqa

config = ConnectorConfig(params={
    "url": os.environ["MONGODB_URL"],
    "database": os.environ.get("MONGODB_DATABASE", "default"),
})
mongo = ConnectorFactory.create("database.mongodb", config=config)

# insert_one
mongo.safe_execute("users", "insert_one", data={"name": "Alice", "role": "admin"})

# find
result = mongo.safe_execute("users", "find", query={"role": "admin"})
for doc in result.data:
    print(doc)

# find_one
result = mongo.safe_execute("users", "find_one", query={"name": "Alice"})
print(result.data)
```

**Supported actions:** `find`, `find_one`, `insert_one`

---

## `database.redis`

**Requires:** `redis-py` — install with `uv pip install "pyconnectors[redis]"`

### Configuration

The connector accepts a URL **or** individual parameters:

| Key | Description |
|---|---|
| `url` | Redis URL |
| `database_url` | Generic PaaS alias |
| `redis_url` | Explicit alias |
| `host` | Default `localhost` |
| `port` | Default `6379` |
| `db` | Default `0` |

### Usage

```python
import os
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.database.redis  # noqa

config = ConnectorConfig(params={"url": os.environ["REDIS_URL"]})
r = ConnectorFactory.create("database.redis", config=config)

r.safe_execute("set", key="greeting", value="hello")
result = r.safe_execute("get", key="greeting")
print(result.data)   # "hello"

r.safe_execute("delete", key="greeting")
```

**Supported actions:** `set`, `get`, `delete`

---

## `database.sqlite`

**Requires:** nothing — uses the Python stdlib `sqlite3`

The connector keeps a **single persistent connection** open across all `execute()` calls, which means `:memory:` databases survive between calls and file databases stay open efficiently.

### Configuration

| Key | Description |
|---|---|
| `database` | Path to SQLite file, or `:memory:` (default) |

### Usage

```python
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory
import pyconnectors.connectors.database.sqlite  # noqa

# In-memory — fast, zero setup
config = ConnectorConfig(params={"database": ":memory:"})
sqlite = ConnectorFactory.create("database.sqlite", config=config)

sqlite.safe_execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
sqlite.safe_execute("INSERT INTO items (name) VALUES (?)", ("Widget",))

result = sqlite.safe_execute("SELECT * FROM items")
print(result.data)   # [{"id": 1, "name": "Widget"}]

sqlite.close()   # free the connection explicitly

# Persistent file
config = ConnectorFactory.create(
    "database.sqlite",
    config=ConnectorConfig(params={"database": "/tmp/myapp.db"}),
)
```

> Results are returned as **lists of dicts** (column name → value), making them easy to consume without knowing column positions.

---

## Environment variables (`.env`)

Recommended naming convention, compatible with all major PaaS platforms:

```bash
# .env
POSTGRES_URL=postgres://user:pass@host:5432/dbname
MYSQL_URL=mysql://user:pass@host:3306/dbname
MONGODB_URL=mongodb://user:pass@host:27017/?directConnection=true
MONGODB_DATABASE=default
REDIS_URL=redis://default:pass@host:6379/0
SQLITE_DATABASE=./data/app.db
```

Load with `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv()   # reads .env from the current directory
```

---

## Live example

See [`examples/14_real_databases.py`](../../examples/14_real_databases.py) for a complete demo that connects to all four cloud databases (PostgreSQL, MySQL, MongoDB, Redis) using credentials from `.env`.

```bash
uv pip install "pyconnectors[postgresql,mysql,mongodb,redis]" python-dotenv cryptography
uv run python examples/14_real_databases.py
```
