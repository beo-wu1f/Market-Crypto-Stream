import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
IST = ZoneInfo("Asia/Kolkata")

queries = {
    "crypto_trades": "trade_time",
    "order_book_snapshots": "timestamp",
}

def show_time(value):
    if value is None:
        return "No timestamp"
    # These database fields are expected to use Unix milliseconds.
    return datetime.fromtimestamp(
        value / 1000, tz=IST
    ).strftime("%Y-%m-%d %I:%M:%S %p IST")

with sqlite3.connect(DB_PATH, timeout=10) as connection:
    for table, column in queries.items():
        result = connection.execute(
            f'SELECT MIN("{column}"), MAX("{column}"), COUNT(*) '
            f'FROM "{table}"'
        ).fetchone()

        earliest, latest, count = result

        print(f"\n{table}")
        print("-" * 45)
        print(f"Rows:    {count:,}")
        print(f"Earliest: {show_time(earliest)}")
        print(f"Latest:   {show_time(latest)}")
