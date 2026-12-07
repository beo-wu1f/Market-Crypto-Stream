import duckdb
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PARQUET_PATH = PROJECT_ROOT / "data" / "raw" / "orderbook" / "orderbook_snapshots.parquet"

OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "analytics"
OUTPUT_PARQUET_PATH = OUTPUT_DIRECTORY / "orderbook_metrics.parquet"


def create_orderbook_metrics():
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect()

    connection.execute(
        f"""
        COPY (
            SELECT
                timestamp,
                symbol,
                last_update_id,

                CAST(best_bid AS DOUBLE) AS best_bid,
                CAST(best_ask AS DOUBLE) AS best_ask,
                CAST(mid_price AS DOUBLE) AS mid_price,
                CAST(spread AS DOUBLE) AS spread,

                CAST(bid_depth AS DOUBLE) AS bid_depth,
                CAST(ask_depth AS DOUBLE) AS ask_depth,
                CAST(imbalance AS DOUBLE) AS imbalance,

                (
                    CAST(spread AS DOUBLE)
                    /
                    NULLIF(CAST(mid_price AS DOUBLE), 0)
                ) * 10000 AS spread_bps

            FROM '{RAW_PARQUET_PATH}'
            ORDER BY timestamp
        )
        TO '{OUTPUT_PARQUET_PATH}'
        (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """
    )

    connection.close()

    print("=== ORDER-BOOK METRICS CREATED ===")
    print(f"Output: {OUTPUT_PARQUET_PATH}")


if __name__ == "__main__":
    create_orderbook_metrics()