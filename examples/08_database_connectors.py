import os
import tempfile
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory

import pyconnectors.connectors.database.sqlite  # noqa


def demo_in_memory():
    """In-memory SQLite — fast, zero setup, disappears when the connector is closed."""
    print("=" * 50)
    print("1. In-memory SQLite database")
    print("=" * 50)

    config = ConnectorConfig(params={"database": ":memory:"})
    sqlite = ConnectorFactory.create("database.sqlite", config=config)

    sqlite.safe_execute("""
        CREATE TABLE users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    sqlite.safe_execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Alice", "alice@example.com"))
    sqlite.safe_execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Bob",   "bob@example.com"))

    result = sqlite.safe_execute("SELECT * FROM users")
    if result.success:
        print("Users in memory DB:")
        for row in result.data:
            print(f"  [{row['id']}] {row['name']} — {row['email']}")
    else:
        print("Error:", result.error)

    sqlite.close()
    print("Connection closed — data is gone.\n")


def demo_persistent(db_path: str):
    """Persistent SQLite — data survives across connector instances and program restarts."""
    print("=" * 50)
    print(f"2. Persistent SQLite database → {db_path}")
    print("=" * 50)

    config = ConnectorConfig(params={"database": db_path})

    # --- First session: create schema and insert data ---
    print("\n[Session 1] Creating table and inserting data...")
    session1 = ConnectorFactory.create("database.sqlite", config=config)

    session1.safe_execute("""
        CREATE TABLE IF NOT EXISTS products (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    # INSERT OR IGNORE so the example is safe to re-run
    session1.safe_execute(
        "INSERT OR IGNORE INTO products (id, name, price) VALUES (1, ?, ?)", ("Widget A", 9.99)
    )
    session1.safe_execute(
        "INSERT OR IGNORE INTO products (id, name, price) VALUES (2, ?, ?)", ("Widget B", 19.49)
    )
    session1.safe_execute(
        "INSERT OR IGNORE INTO products (id, name, price) VALUES (3, ?, ?)", ("Widget C", 4.75)
    )

    result = session1.safe_execute("SELECT COUNT(*) AS total FROM products")
    print(f"  Rows after insert: {result.data[0]['total']}")
    session1.close()
    print("  Session 1 closed.")

    # --- Second session: read the data written by session 1 ---
    print("\n[Session 2] Opening same file, reading persisted data...")
    session2 = ConnectorFactory.create("database.sqlite", config=config)

    result = session2.safe_execute("SELECT * FROM products ORDER BY price DESC")
    if result.success:
        print("  Products (sorted by price):")
        for row in result.data:
            print(f"    [{row['id']}] {row['name']:10s} — ${row['price']:.2f}")
    else:
        print("  Error:", result.error)

    # --- Update and verify ---
    session2.safe_execute("UPDATE products SET price = ? WHERE name = ?", (7.99, "Widget C"))
    updated = session2.safe_execute("SELECT price FROM products WHERE name = ?", ("Widget C",))
    print(f"\n  Widget C price after update: ${updated.data[0]['price']:.2f}")

    session2.close()
    print(f"\nDatabase file kept at: {db_path}")
    print(f"File size: {os.path.getsize(db_path):,} bytes")


def main():
    demo_in_memory()

    # Use a temp directory so the file is easy to find but doesn't clutter the project
    # db_path = os.path.join(tempfile.gettempdir(), "pyconnectors_demo.db")
    # db_path = os.path.join("", "pyconnectors_demo.db")
    
     # Create the DB file next to this script
    db_path = os.path.join(os.path.dirname(__file__), "pyconnectors_demo.db")

    demo_persistent(db_path)


if __name__ == "__main__":
    main()
