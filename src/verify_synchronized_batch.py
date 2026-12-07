import duckdb


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRADES_PATH = PROJECT_ROOT / "data" / "raw" / "synchronized" / "trades.parquet"
ORDERBOOK_PATH = PROJECT_ROOT / "data" / "raw" / "synchronized" / "orderbook_snapshots.parquet"


def main():
    connection = duckdb.connect()

    print("=== SYNCHRONIZED BATCH VERIFICATION ===")

    # ---------------------------------------------------------
    # Trades
    # ---------------------------------------------------------

    trade_stats = connection.execute(
        f"""
        SELECT
            COUNT(*),
            MIN(trade_time),
            MAX(trade_time)
        FROM '{TRADES_PATH}'
        """
    ).fetchone()

    # ---------------------------------------------------------
    # Order book
    # ---------------------------------------------------------

    orderbook_stats = connection.execute(
        f"""
        SELECT
            COUNT(*),
            MIN(timestamp),
            MAX(timestamp)
        FROM '{ORDERBOOK_PATH}'
        """
    ).fetchone()

    trade_count, trade_start, trade_end = trade_stats
    orderbook_count, orderbook_start, orderbook_end = orderbook_stats

    print("\nTRADES")
    print(f"Rows:  {trade_count:,}")
    print(f"Start: {trade_start}")
    print(f"End:   {trade_end}")

    print("\nORDER BOOK")
    print(f"Rows:  {orderbook_count:,}")
    print(f"Start: {orderbook_start}")
    print(f"End:   {orderbook_end}")

    # ---------------------------------------------------------
    # Overlap
    # ---------------------------------------------------------

    overlap_start = max(trade_start, orderbook_start)
    overlap_end = min(trade_end, orderbook_end)

    print("\n=== OVERLAP ===")
    print(f"Start: {overlap_start}")
    print(f"End:   {overlap_end}")

    if overlap_start <= overlap_end:
        print("Temporal overlap: PASS")
    else:
        print("Temporal overlap: FAIL")

    connection.close()


if __name__ == "__main__":
    main()