#!/usr/bin/env python
"""
Example 14 — Real Cloud Databases
==================================
Connects to four live databases (PostgreSQL, MySQL, MongoDB, Redis) using
credentials stored in a .env file at the project root.

Prerequisites
-------------
    pip install pyconnectors[postgresql,mysql,mongodb,redis]
    pip install python-dotenv

    Copy .env.example → .env and fill in your connection URLs.

Run
---
    cd /path/to/pyconnectors
    python examples/14_real_databases.py
"""
import os
import sys

# ---------------------------------------------------------------------------
# Load .env from the project root (parent of the examples/ directory)
# ---------------------------------------------------------------------------
try:
    from dotenv import load_dotenv
except ImportError:
    print("python-dotenv is required. Install with: pip install python-dotenv")
    sys.exit(1)

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_PROJECT_ROOT, ".env"))

# ---------------------------------------------------------------------------
# pyconnectors imports
# ---------------------------------------------------------------------------
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory

import pyconnectors.connectors.database.postgresql  # noqa
import pyconnectors.connectors.database.mysql       # noqa
import pyconnectors.connectors.database.mongodb     # noqa
import pyconnectors.connectors.database.redis       # noqa


# ============================================================================
# Helpers
# ============================================================================

def _section(title: str) -> None:
    width = 60
    print()
    print("=" * width)
    print(f"  {title}")
    print("=" * width)


def _ok(label: str, value: object = None) -> None:
    suffix = f" → {value}" if value is not None else ""
    print(f"  ✓ {label}{suffix}")


def _err(label: str, exc: Exception) -> None:
    print(f"  ✗ {label}: {type(exc).__name__}: {exc}")


# ============================================================================
# 1. PostgreSQL
# ============================================================================

def demo_postgresql() -> None:
    _section("1. PostgreSQL  (psycopg)")

    url = os.getenv("POSTGRES_URL")
    if not url:
        print("  POSTGRES_URL not set — skipping.")
        return

    config = ConnectorConfig(params={"url": url})
    pg = ConnectorFactory.create("database.postgresql", config=config)

    try:
        # Server version
        result = pg.safe_execute("SELECT version()")
        if result.success and result.data:
            _ok("Connected", result.data[0][0][:60])
        else:
            _err("SELECT version()", result.error)
            return

        # DDL — create a throw-away table
        pg.safe_execute("""
            CREATE TABLE IF NOT EXISTS pyconnectors_demo (
                id      SERIAL PRIMARY KEY,
                label   TEXT NOT NULL,
                value   NUMERIC(10, 2),
                created TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        _ok("Table created/verified: pyconnectors_demo")

        # INSERT
        pg.safe_execute(
            "INSERT INTO pyconnectors_demo (label, value) VALUES (%s, %s)",
            ("hello_from_pyconnectors", 3.14),
        )
        _ok("Row inserted")

        # SELECT
        rows = pg.safe_execute(
            "SELECT id, label, value, created FROM pyconnectors_demo ORDER BY id DESC LIMIT 5"
        )
        if rows.success:
            _ok(f"Latest rows ({len(rows.data)} returned)")
            for row in rows.data:
                print(f"      id={row[0]}  label={row[1]}  value={row[2]}")

        # Cleanup
        pg.safe_execute("DROP TABLE pyconnectors_demo")
        _ok("Table dropped (clean up)")

    except Exception as exc:
        _err("Unexpected error", exc)


# ============================================================================
# 2. MySQL
# ============================================================================

def demo_mysql() -> None:
    _section("2. MySQL  (pymysql)")

    url = os.getenv("MYSQL_URL")
    if not url:
        print("  MYSQL_URL not set — skipping.")
        return

    config = ConnectorConfig(params={"url": url})
    mysql = ConnectorFactory.create("database.mysql", config=config)

    try:
        # Server version
        result = mysql.safe_execute("SELECT VERSION()")
        if result.success and result.data:
            _ok("Connected", list(result.data[0].values())[0])
        else:
            _err("SELECT VERSION()", result.error)
            return

        # DDL
        mysql.safe_execute("""
            CREATE TABLE IF NOT EXISTS pyconnectors_demo (
                id      INT AUTO_INCREMENT PRIMARY KEY,
                label   VARCHAR(120) NOT NULL,
                value   DECIMAL(10, 2),
                created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        _ok("Table created/verified: pyconnectors_demo")

        # INSERT
        mysql.safe_execute(
            "INSERT INTO pyconnectors_demo (label, value) VALUES (%s, %s)",
            ("hello_from_pyconnectors", 2.718),
        )
        _ok("Row inserted")

        # SELECT
        rows = mysql.safe_execute(
            "SELECT id, label, value, created FROM pyconnectors_demo ORDER BY id DESC LIMIT 5"
        )
        if rows.success:
            _ok(f"Latest rows ({len(rows.data)} returned)")
            for row in rows.data:
                print(f"      id={row['id']}  label={row['label']}  value={row['value']}")

        # Cleanup
        mysql.safe_execute("DROP TABLE pyconnectors_demo")
        _ok("Table dropped (clean up)")

    except Exception as exc:
        _err("Unexpected error", exc)


# ============================================================================
# 3. MongoDB
# ============================================================================

def demo_mongodb() -> None:
    _section("3. MongoDB  (pymongo)")

    url = os.getenv("MONGODB_URL")
    database = os.getenv("MONGODB_DATABASE", "default")
    if not url:
        print("  MONGODB_URL not set — skipping.")
        return

    config = ConnectorConfig(params={"url": url, "database": database})
    mongo = ConnectorFactory.create("database.mongodb", config=config)

    collection = "pyconnectors_demo"

    try:
        # Insert a document
        insert_result = mongo.safe_execute(
            collection,
            "insert_one",
            data={"label": "hello_from_pyconnectors", "value": 1.618},
        )
        if insert_result.success:
            _ok("Document inserted", insert_result.data.get("inserted_id"))
        else:
            _err("insert_one", insert_result.error)
            return

        # Find documents
        find_result = mongo.safe_execute(collection, "find", query={"label": "hello_from_pyconnectors"})
        if find_result.success:
            _ok(f"Documents found: {len(find_result.data)}")
            for doc in find_result.data[:3]:
                print(f"      _id={doc.get('_id')}  label={doc.get('label')}  value={doc.get('value')}")

        # Drop collection for clean state
        import pymongo
        client = pymongo.MongoClient(url)
        client[database][collection].drop()
        client.close()
        _ok("Collection dropped (clean up)")

    except Exception as exc:
        _err("Unexpected error", exc)


# ============================================================================
# 4. Redis
# ============================================================================

def demo_redis() -> None:
    _section("4. Redis  (redis-py)")

    url = os.getenv("REDIS_URL")
    if not url:
        print("  REDIS_URL not set — skipping.")
        return

    config = ConnectorConfig(params={"url": url})
    r = ConnectorFactory.create("database.redis", config=config)

    try:
        # PING via set/get round-trip
        key = "pyconnectors:demo:greeting"

        set_result = r.safe_execute("set", key=key, value="hello_from_pyconnectors")
        if set_result.success:
            _ok("SET", f"{key} = hello_from_pyconnectors")
        else:
            _err("SET", set_result.error)
            return

        get_result = r.safe_execute("get", key=key)
        if get_result.success:
            _ok("GET", get_result.data)
        else:
            _err("GET", get_result.error)

        # Counter pattern
        import redis as redis_lib
        client = redis_lib.from_url(url)
        client.set("pyconnectors:demo:counter", 0)
        for _ in range(5):
            client.incr("pyconnectors:demo:counter")
        counter = int(client.get("pyconnectors:demo:counter"))
        _ok("INCR x5", f"counter = {counter}")

        # Cleanup
        client.delete(key, "pyconnectors:demo:counter")
        client.close()
        _ok("Keys deleted (clean up)")

    except Exception as exc:
        _err("Unexpected error", exc)


# ============================================================================
# Entry point
# ============================================================================

def main() -> None:
    print()
    print("PyConnectors — Example 14: Real Cloud Databases")
    print("Credentials loaded from: .env")

    demo_postgresql()
    demo_mysql()
    demo_mongodb()
    demo_redis()

    print()
    print("Done.")


if __name__ == "__main__":
    main()
