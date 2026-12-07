from pathlib import Path

import duckdb


DATABASE_PATH = Path(__file__).resolve().parent / "dev.duckdb"


query = """

WITH minute_data AS (
    SELECT
        minute_timestamp_utc,
        average_imbalance,
        100.0 * (last_mid_price - first_mid_price)
            / NULLIF(first_mid_price, 0) AS midpoint_return_pct
    FROM fct_market_microstructure
    WHERE average_imbalance IS NOT NULL
      AND first_mid_price IS NOT NULL
      AND last_mid_price IS NOT NULL
      AND first_mid_price <> 0
),
paired_minutes AS (
    SELECT
        current.average_imbalance,
        next.midpoint_return_pct AS next_minute_return_pct
    FROM minute_data AS current
    JOIN minute_data AS next
      ON next.minute_timestamp_utc =
         current.minute_timestamp_utc + INTERVAL '1 minute'
)
SELECT
    COUNT(*) AS paired_minutes,
    ROUND(
        CORR(average_imbalance, next_minute_return_pct),
        6
    ) AS imbalance_return_correlation,
    ROUND(AVG(average_imbalance), 6) AS avg_imbalance,
    ROUND(AVG(next_minute_return_pct), 6) AS avg_next_minute_return_pct
FROM paired_minutes;
"""

con = duckdb.connect(str(DATABASE_PATH), read_only=True)
df = con.execute(query).df()
print(df)
con.close()