
from pathlib import Path

import duckdb


DATABASE_PATH = Path(__file__).resolve().parent / "dev.duckdb"
con = duckdb.connect(str(DATABASE_PATH), read_only=True)

# Analyze each source independently.
sources = {
    "TRADE DATA": "stg_crypto_trades",
    "ORDER BOOK DATA": "stg_order_book_snapshots",
}

coverage_query_template = """
WITH minute_data AS (
    SELECT DISTINCT
        DATE_TRUNC('minute', {timestamp_column}) AS observed_minute
    FROM {table_name}
),
ordered_minutes AS (
    SELECT
        observed_minute,
        LAG(observed_minute) OVER (
            ORDER BY observed_minute
        ) AS previous_minute
    FROM minute_data
),
gaps AS (
    SELECT
        DATE_DIFF(
            'minute',
            previous_minute,
            observed_minute
        ) AS gap_minutes
    FROM ordered_minutes
    WHERE previous_minute IS NOT NULL
      AND DATE_DIFF(
          'minute',
          previous_minute,
          observed_minute
      ) > 1
)
SELECT
    MIN(m.observed_minute) AS first_observed_minute,
    MAX(m.observed_minute) AS last_observed_minute,
    COUNT(*) AS observed_minutes,
    DATE_DIFF(
        'minute',
        MIN(m.observed_minute),
        MAX(m.observed_minute)
    ) + 1 AS expected_minutes_in_span,
    (
        DATE_DIFF(
            'minute',
            MIN(m.observed_minute),
            MAX(m.observed_minute)
        ) + 1
    ) - COUNT(*) AS missing_minutes_in_span,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(
            DATE_DIFF(
                'minute',
                MIN(m.observed_minute),
                MAX(m.observed_minute)
            ) + 1,
            0
        ),
        2
    ) AS observed_minute_coverage_pct,
    (SELECT COUNT(*) FROM gaps) AS number_of_gaps,
    (SELECT COALESCE(SUM(gap_minutes - 1), 0)
     FROM gaps) AS missing_minutes_across_gaps,
    (SELECT COALESCE(MAX(gap_minutes), 0)
     FROM gaps) AS largest_gap_minutes
FROM minute_data AS m;
"""

try:
    for label, table in sources.items():
        print(f"\n=== {label} ===")

        query = coverage_query_template.format(
            table_name=table,
            timestamp_column="trade_timestamp_utc"
            if table == "stg_crypto_trades"
            else "snapshot_timestamp_utc",
        )

        result = con.execute(query).fetchdf()
        print(result.to_string(index=False))

finally:
    con.close()
