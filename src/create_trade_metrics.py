import duckdb
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PARQUET_PATH = PROJECT_ROOT / "data" / "raw" / "trades" / "trades.parquet"
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "analytics"
OUTPUT_PARQUET_PATH = OUTPUT_DIRECTORY / "trade_metrics.parquet"


def create_trade_metrics():
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect()

    connection.execute(
        f"""
        COPY (
            SELECT
                CAST(
                    FLOOR(trade_time / 5000) * 5000
                    AS BIGINT
                ) AS bucket,

                COUNT(*) AS trade_count,

                SUM(
                    CAST(quantity AS DOUBLE)
                ) AS total_volume,

                SUM(
                    CASE
                        WHEN buyer_is_maker = 0
                        THEN CAST(quantity AS DOUBLE)
                        ELSE 0
                    END
                ) AS aggressive_buy_volume,

                SUM(
                    CASE
                        WHEN buyer_is_maker = 1
                        THEN CAST(quantity AS DOUBLE)
                        ELSE 0
                    END
                ) AS aggressive_sell_volume,

                SUM(
                    CASE
                        WHEN buyer_is_maker = 0
                        THEN CAST(quantity AS DOUBLE)
                        ELSE 0
                    END
                )
                -
                SUM(
                    CASE
                        WHEN buyer_is_maker = 1
                        THEN CAST(quantity AS DOUBLE)
                        ELSE 0
                    END
                ) AS net_aggressive_volume,

                (
                    SUM(
                        CASE
                            WHEN buyer_is_maker = 0
                            THEN CAST(quantity AS DOUBLE)
                            ELSE 0
                        END
                    )
                    -
                    SUM(
                        CASE
                            WHEN buyer_is_maker = 1
                            THEN CAST(quantity AS DOUBLE)
                            ELSE 0
                        END
                    )
                )
                /
                NULLIF(
                    SUM(
                        CAST(quantity AS DOUBLE)
                    ),
                    0
                ) AS trade_imbalance,

                SUM(
                    CAST(price AS DOUBLE)
                    * CAST(quantity AS DOUBLE)
                )
                /
                NULLIF(
                    SUM(
                        CAST(quantity AS DOUBLE)
                    ),
                    0
                ) AS vwap

            FROM '{RAW_PARQUET_PATH}'

            GROUP BY bucket

            ORDER BY bucket

        )
        TO '{OUTPUT_PARQUET_PATH}'
        (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """
    )

    connection.close()

    print("=== ANALYTICAL PARQUET CREATED ===")
    print(f"Output: {OUTPUT_PARQUET_PATH}")


if __name__ == "__main__":
    create_trade_metrics()