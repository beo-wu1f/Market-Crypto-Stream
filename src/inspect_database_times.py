import sqlite3


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"


connection = sqlite3.connect(DATABASE_PATH)

print("=== DATABASE TIMESTAMP INSPECTION ===")

trade_stats = connection.execute(
    """
    SELECT
        MIN(trade_time),
        MAX(trade_time),
        COUNT(*)
    FROM crypto_trades
    """
).fetchone()

orderbook_stats = connection.execute(
    """
    SELECT
        MIN(timestamp),
        MAX(timestamp),
        COUNT(*)
    FROM order_book_snapshots
    """
).fetchone()

print("\nTRADES")
print(f"First timestamp: {trade_stats[0]}")
print(f"Last timestamp:  {trade_stats[1]}")
print(f"Rows:            {trade_stats[2]:,}")

print("\nORDER BOOK")
print(f"First timestamp: {orderbook_stats[0]}")
print(f"Last timestamp:  {orderbook_stats[1]}")
print(f"Rows:            {orderbook_stats[2]:,}")

print("\n=== SAMPLE TRADE TIMES ===")

rows = connection.execute(
    """
    SELECT trade_time
    FROM crypto_trades
    ORDER BY trade_time
    LIMIT 5
    """
).fetchall()

for row in rows:
    print(row[0])

print("\n=== SAMPLE ORDER-BOOK TIMES ===")

rows = connection.execute(
    """
    SELECT timestamp
    FROM order_book_snapshots
    ORDER BY timestamp
    LIMIT 5
    """
).fetchall()

for row in rows:
    print(row[0])

connection.close()