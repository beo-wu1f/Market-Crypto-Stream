
import duckdb

from pathlib import Path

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
),

ordered AS (
    SELECT
        minute,
        coverage,
        LAG(minute) OVER (ORDER BY minute) AS previous_minute,
        LAG(coverage) OVER (ORDER BY minute) AS previous_coverage
    FROM comparison
),

marked AS (
    SELECT
        *,
        CASE
            WHEN previous_minute IS NULL THEN 1
            WHEN minute != previous_minute + INTERVAL '1 minute' THEN 1
            WHEN coverage != previous_coverage THEN 1
            ELSE 0
        END AS new_interval
    FROM ordered
),

grouped AS (
    SELECT
        *,
        SUM(new_interval) OVER (
            ORDER BY minute
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS interval_id
    FROM marked
)

SELECT
    coverage,
    MIN(minute) AS start_time,
    MAX(minute) AS end_time,
    COUNT(*) AS observed_minutes,
    DATE_DIFF('minute', MIN(minute), MAX(minute)) + 1
        AS interval_length_minutes
FROM grouped
GROUP BY interval_id, coverage
ORDER BY start_time;
"""

intervals = con.execute(query).df()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = PROJECT_ROOT / "data" / "analytics" / "powerbi"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

export_path = EXPORT_DIR / "collection_intervals.csv"
intervals.to_csv(export_path, index=False)

print(f"\nInterval data exported to: {export_path}")

print("=== CONTINUOUS SOURCE-COVERAGE INTERVALS ===")
print(f"Total intervals: {len(intervals)}")
print(intervals.to_string(index=False))

print("\n=== INTERVAL COUNTS BY CATEGORY ===")
print(
    intervals.groupby("coverage")
    .agg(
        intervals=("coverage", "size"),
        observed_minutes=("observed_minutes", "sum"),
        longest_interval_minutes=("interval_length_minutes", "max"),
    )
    .to_string()
)

con.close()
