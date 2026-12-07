import sqlite3
import pandas as pd


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
PARQUET_PATH = PROJECT_ROOT / "data" / "raw" / "orderbook" / "orderbook_snapshots.parquet"


def main():
    connection = sqlite3.connect(DATABASE_PATH)

    sqlite_count = connection.execute(
        "SELECT COUNT(*) FROM order_book_snapshots"
    ).fetchone()[0]

    connection.close()

    parquet_data = pd.read_parquet(PARQUET_PATH)
    parquet_count = len(parquet_data)

    print("=== ORDER-BOOK PARQUET VERIFICATION ===")

    print(f"SQLite snapshots:   {sqlite_count:,}")
    print(f"Parquet snapshots:  {parquet_count:,}")

    if sqlite_count == parquet_count:
        print("Row count: PASS")
    else:
        print("Row count: FAIL")

    print("\nParquet columns:")

    for column in parquet_data.columns:
        print(f"- {column}")

    print("\nFirst 5 snapshots:")

    print(parquet_data.head())


if __name__ == "__main__":
    main()