import duckdb
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRADE_METRICS_PATH = PROJECT_ROOT / "data" / "analytics" / "trade_metrics.parquet"
ORDERBOOK_METRICS_PATH = PROJECT_ROOT / "data" / "analytics" / "orderbook_metrics.parquet"

OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "analytics"
OUTPUT_PARQUET_PATH = OUTPUT_DIRECTORY / "combined_market_metrics.parquet"


def create_combined_metrics():
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect()

    connection.execute(
        f"""
        COPY (
            SELECT
                t.bucket AS window_start,
                t.bucket + 5000 AS window_end,

                t.trade_count,
                t.total_volume,
                t.aggressive_buy_volume,
                t.aggressive_sell_volume,
                t.net_aggressive_volume,
                t.trade_imbalance,
                t.vwap,

                o.timestamp AS orderbook_timestamp,
                o.symbol,
                o.last_update_id,

                o.best_bid,
                o.best_ask,
                o.mid_price,
                o.spread,
                o.spread_bps,
                o.bid_depth,
                o.ask_depth,
                o.imbalance AS book_imbalance

            FROM '{TRADE_METRICS_PATH}' AS t

            ASOF JOIN '{ORDERBOOK_METRICS_PATH}' AS o
                ON t.bucket + 5000 >= o.timestamp

            ORDER BY t.bucket
        )
        TO '{OUTPUT_PARQUET_PATH}'
        (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """
    )

    connection.close()

    print("=== COMBINED MARKET METRICS CREATED ===")
    print(f"Output: {OUTPUT_PARQUET_PATH}")


if __name__ == "__main__":
    create_combined_metrics()