import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"

IST = ZoneInfo("Asia/Kolkata")


def show_time(timestamp_ms):
    if timestamp_ms is None:
        return "None"

    dt = datetime.fromtimestamp(
        timestamp_ms / 1000,
        tz=IST
    )

    return dt.strftime("%Y-%m-%d %I:%M:%S %p IST")


connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()


# -------------------------------------------------
# Trade collection
# -------------------------------------------------

cursor.execute("""
    SELECT
        COUNT(*),
        MIN(trade_time),
        MAX(trade_time)
    FROM crypto_trades
""")

trade_count, trade_min, trade_max = cursor.fetchone()


# -------------------------------------------------
# Order-book collection
# -------------------------------------------------

cursor.execute("""
    SELECT
        COUNT(*),
        MIN(timestamp),
        MAX(timestamp)
    FROM order_book_snapshots
""")

orderbook_count, orderbook_min, orderbook_max = cursor.fetchone()


print()
print("=" * 60)
print(" COLLECTION INSPECTION")
print("=" * 60)

print()
print("TRADES")
print("-" * 60)
print(f"Rows:       {trade_count}")
print(f"First:      {show_time(trade_min)}")
print(f"Last:       {show_time(trade_max)}")

print()
print("ORDER BOOK")
print("-" * 60)
print(f"Snapshots:  {orderbook_count}")
print(f"First:      {show_time(orderbook_min)}")
print(f"Last:       {show_time(orderbook_max)}")


# -------------------------------------------------
# Check whether the two periods overlap
# -------------------------------------------------

if (
    trade_min is not None
    and trade_max is not None
    and orderbook_min is not None
    and orderbook_max is not None
):

    overlap_start = max(trade_min, orderbook_min)
    overlap_end = min(trade_max, orderbook_max)

    print()
    print("OVERLAP")
    print("-" * 60)

    if overlap_start <= overlap_end:
        print("YES — the datasets overlap.")
        print(f"Overlap starts: {show_time(overlap_start)}")
        print(f"Overlap ends:   {show_time(overlap_end)}")
    else:
        print("NO — the datasets still do NOT overlap.")


print()
print("=" * 60)

connection.close()