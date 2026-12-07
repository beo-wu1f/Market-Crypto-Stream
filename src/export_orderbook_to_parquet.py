import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "raw" / "orderbook"
OUTPUT_PARQUET_PATH = OUTPUT_DIRECTORY / "orderbook_snapshots.parquet"


def export_orderbook():
    connection = sqlite3.connect(DATABASE_PATH)

    query = """
        SELECT
            snapshot_id,
            timestamp,
            symbol,
            last_update_id,
            best_bid,
            best_ask,
            mid_price,
            spread,
            bid_depth,
            ask_depth,
            imbalance
        FROM order_book_snapshots
        ORDER BY snapshot_id
    """

    dataframe = pd.read_sql_query(query, connection)

    connection.close()

    if dataframe.empty:
        print("No order-book data found.")
        return

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    dataframe.to_parquet(
        OUTPUT_PARQUET_PATH,
        engine="pyarrow",
        index=False
    )

    print(f"Exported {len(dataframe):,} order-book snapshots.")
    print(f"Output: {OUTPUT_PARQUET_PATH}")


if __name__ == "__main__":
    export_orderbook()