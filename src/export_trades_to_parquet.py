import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "raw" / "trades"

def export_trades():
    connection = sqlite3.connect(DATABASE_PATH)

    query = """
        SELECT
            id,
            event_type,
            event_time,
            symbol,
            trade_id,
            price,
            quantity,
            trade_time,
            buyer_is_maker
        FROM crypto_trades
        ORDER BY id
    """

    dataframe = pd.read_sql_query(query, connection)

    connection.close()

    if dataframe.empty:
        print("No trade data found.")
        return

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIRECTORY / "trades.parquet"

    dataframe.to_parquet(
        output_path,
        engine="pyarrow",
        index=False,
    )

    print(f"Exported {len(dataframe):,} trades.")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    export_trades()