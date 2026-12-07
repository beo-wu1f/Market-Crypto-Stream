from pathlib import Path

import duckdb


DATABASE_PATH = Path(__file__).resolve().parent / "dev.duckdb"

con = duckdb.connect(str(DATABASE_PATH), read_only=True)

query = """
WITH trade_minutes AS (
    SELECT DISTINCT
        DATE_TRUNC('minute', trade_timestamp_utc) AS minute
    FROM stg_crypto_trades
),

book_minutes AS (
    SELECT DISTINCT
        DATE_TRUNC('minute', snapshot_timestamp_utc) AS minute
    FROM stg_order_book_snapshots
),

comparison AS (
    SELECT
        COALESCE(t.minute, b.minute) AS minute,
        CASE
            WHEN t.minute IS NOT NULL AND b.minute IS NOT NULL
                THEN 'both'
            WHEN t.minute IS NOT NULL
                THEN 'trade_only'
            ELSE 'order_book_only'
        END AS coverage
    FROM trade_minutes t
    FULL OUTER JOIN book_minutes b
        ON t.minute = b.minute
)

SELECT
    coverage,
    COUNT(*) AS minutes,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_observed_minutes
FROM comparison
GROUP BY coverage
ORDER BY coverage;
"""

print("=== SOURCE MINUTE COMPARISON ===")
print(con.execute(query).df().to_string(index=False))

daily_query = """
WITH trade_minutes AS (
    SELECT DISTINCT
        DATE_TRUNC('minute', trade_timestamp_utc) AS minute
    FROM stg_crypto_trades
),

book_minutes AS (
    SELECT DISTINCT
        DATE_TRUNC('minute', snapshot_timestamp_utc) AS minute
    FROM stg_order_book_snapshots
),

comparison AS (
    SELECT
        COALESCE(t.minute, b.minute) AS minute,
        CASE
            WHEN t.minute IS NOT NULL AND b.minute IS NOT NULL
                THEN 'both'
            WHEN t.minute IS NOT NULL
                THEN 'trade_only'
            ELSE 'order_book_only'
        END AS coverage
    FROM trade_minutes t
    FULL OUTER JOIN book_minutes b
        ON t.minute = b.minute
)

SELECT
    CAST(minute AS DATE) AS date,
    COUNT(*) FILTER (WHERE coverage = 'both') AS both_sources,
    COUNT(*) FILTER (WHERE coverage = 'trade_only') AS trade_only,
    COUNT(*) FILTER (WHERE coverage = 'order_book_only') AS order_book_only
FROM comparison
GROUP BY CAST(minute AS DATE)
ORDER BY date;
"""

print("\n=== DAILY SOURCE DIFFERENCES ===")
print(con.execute(daily_query).df().to_string(index=False))

con.close()
