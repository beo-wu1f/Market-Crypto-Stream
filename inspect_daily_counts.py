import sqlite3
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
IST = ZoneInfo("Asia/Kolkata")
with sqlite3.connect(DB_PATH, timeout=10) as con:
    for table, column in [
        ("crypto_trades", "trade_time"),
        ("order_book_snapshots", "timestamp"),
    ]:
        print(f"\n{table.upper()} — DAILY COUNTS (IST)")
        print("-" * 55)

        rows = con.execute(f"""
            SELECT
                date("{column}" / 1000, 'unixepoch', '+5 hours', '+30 minutes') AS day,
                COUNT(*) AS records
            FROM "{table}"
            GROUP BY day
            ORDER BY day
        """).fetchall()

        for day, count in rows:
            print(f"{day}: {count:>12,}")
