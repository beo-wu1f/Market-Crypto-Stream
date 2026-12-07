import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"

OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "raw" / "synchronized"

TRADE_OUTPUT = OUTPUT_DIRECTORY / "trades.parquet"
ORDERBOOK_OUTPUT = OUTPUT_DIRECTORY / "orderbook_snapshots.parquet"

START_TIMESTAMP = 1791112675926
END_TIMESTAMP = 1791187020434


def export_synchronized_batch():
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    # ---------------------------------------------------------
    # Trades
    # ---------------------------------------------------------

    trade_query = """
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
        WHERE trade_time >= ?
          AND trade_time <= ?
        ORDER BY trade_time
    """

    trades = pd.read_sql_query(
        trade_query,
        connection,
        params=(START_TIMESTAMP, END_TIMESTAMP)
    )

    # ---------------------------------------------------------
    # Order book
    # ---------------------------------------------------------

    orderbook_query = """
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
        WHERE timestamp >= ?
          AND timestamp <= ?
        ORDER BY timestamp
    """

    orderbook = pd.read_sql_query(
        orderbook_query,
        connection,
        params=(START_TIMESTAMP, END_TIMESTAMP)
    )

    connection.close()

    # ---------------------------------------------------------
    # Write Parquet
    # ---------------------------------------------------------

    trades.to_parquet(
        TRADE_OUTPUT,
        engine="pyarrow",
        index=False
    )

    orderbook.to_parquet(
        ORDERBOOK_OUTPUT,
        engine="pyarrow",
        index=False
    )

    print("=== SYNCHRONIZED BATCH EXPORTED ===")

    print("\nTime range:")
    print(f"Start: {START_TIMESTAMP}")
    print(f"End:   {END_TIMESTAMP}")

    print("\nTrades:")
    print(f"Rows: {len(trades):,}")
    print(f"Output: {TRADE_OUTPUT}")

    print("\nOrder book:")
    print(f"Rows: {len(orderbook):,}")
    print(f"Output: {ORDERBOOK_OUTPUT}")


if __name__ == "__main__":
    export_synchronized_batch()