import duckdb


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = PROJECT_ROOT / "data" / "raw" / "trades" / "trades.parquet"


def main():
    connection = duckdb.connect()

    print("\n=== 5-SECOND TRADE ANALYSIS ===")

    result = connection.execute(
        f"""
        SELECT
            CAST(FLOOR(trade_time / 5000) * 5000 AS BIGINT) AS bucket,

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
            SUM(
                CAST(quantity AS DOUBLE)
            ) AS vwap

        FROM '{PARQUET_PATH}'

        GROUP BY bucket

        ORDER BY bucket

        LIMIT 20
        """
    ).fetchall()

    print(
        "\n"
        "Bucket (ms)            "
        "Trades    "
        "Volume       "
        "Buy Vol      "
        "Sell Vol     "
        "Net Flow     "
        "Imbalance    "
        "VWAP"
    )

    print("-" * 125)

    for row in result:
        print(
            f"{row[0]:<23}"
            f"{row[1]:<10}"
            f"{row[2]:<13.5f}"
            f"{row[3]:<13.5f}"
            f"{row[4]:<13.5f}"
            f"{row[5]:<13.5f}"
            f"{row[6]:<13.5f}"
            f"{row[7]:,.2f}"
        )

    connection.close()


if __name__ == "__main__":
    main()