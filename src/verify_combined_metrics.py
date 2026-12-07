import duckdb


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRADE_PATH = PROJECT_ROOT / "data" / "analytics" / "trade_metrics.parquet"
ORDERBOOK_PATH = PROJECT_ROOT / "data" / "analytics" / "orderbook_metrics.parquet"
COMBINED_PATH = PROJECT_ROOT / "data" / "analytics" / "combined_market_metrics.parquet"


def main():
    connection = duckdb.connect()

    print("=== COMBINED METRICS DIAGNOSTIC ===")

    trade_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM '{TRADE_PATH}'
        """
    ).fetchone()[0]

    orderbook_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM '{ORDERBOOK_PATH}'
        """
    ).fetchone()[0]

    combined_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM '{COMBINED_PATH}'
        """
    ).fetchone()[0]

    print(f"Trade metric rows:      {trade_count:,}")
    print(f"Order-book metric rows: {orderbook_count:,}")
    print(f"Combined metric rows:   {combined_count:,}")

    print("\n=== TIME RANGES ===")

    trade_range = connection.execute(
        f"""
        SELECT
            MIN(bucket),
            MAX(bucket)
        FROM '{TRADE_PATH}'
        """
    ).fetchone()

    orderbook_range = connection.execute(
        f"""
        SELECT
            MIN(timestamp),
            MAX(timestamp)
        FROM '{ORDERBOOK_PATH}'
        """
    ).fetchone()

    print(f"Trade buckets:   {trade_range}")
    print(f"Order-book time: {orderbook_range}")

    connection.close()


if __name__ == "__main__":
    main()