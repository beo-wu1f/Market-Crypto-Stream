import sqlite3


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"

connection = sqlite3.connect(DATABASE_PATH)

print("=== ORDER BOOK SNAPSHOT RANGES ===")

rows = connection.execute(
    """
    SELECT
        MIN(snapshot_id),
        MAX(snapshot_id),
        MIN(timestamp),
        MAX(timestamp),
        COUNT(*)
    FROM order_book_snapshots
    """
).fetchone()

print("\nALL SNAPSHOTS")
print(f"Snapshot IDs: {rows[0]} -> {rows[1]}")
print(f"Time:         {rows[2]} -> {rows[3]}")
print(f"Rows:         {rows[4]:,}")

print("\n=== LAST 20 SNAPSHOTS ===")

rows = connection.execute(
    """
    SELECT
        snapshot_id,
        timestamp,
        last_update_id
    FROM order_book_snapshots
    ORDER BY snapshot_id DESC
    LIMIT 20
    """
).fetchall()

for row in rows:
    print(row)

print("\n=== SNAPSHOT ID 180–210 ===")

rows = connection.execute(
    """
    SELECT
        snapshot_id,
        timestamp,
        last_update_id
    FROM order_book_snapshots
    WHERE snapshot_id BETWEEN 180 AND 210
    ORDER BY snapshot_id
    """
).fetchall()

for row in rows:
    print(row)

connection.close()