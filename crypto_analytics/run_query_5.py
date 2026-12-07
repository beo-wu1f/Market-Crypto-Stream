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
),
ranked AS (
    SELECT
        *,
        NTILE(5) OVER (
            ORDER BY average_imbalance
        ) AS imbalance_quintile
    FROM paired_minutes
)
SELECT
    imbalance_quintile,
    COUNT(*) AS paired_minutes,
    ROUND(MIN(average_imbalance), 4) AS min_imbalance,
    ROUND(MAX(average_imbalance), 4) AS max_imbalance,
    ROUND(AVG(next_minute_return_pct), 6)
        AS avg_next_minute_return_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE next_minute_return_pct > 0
        ) / COUNT(*),
        2
    ) AS positive_return_pct
FROM ranked
GROUP BY imbalance_quintile
ORDER BY imbalance_quintile;
"""


con = duckdb.connect(str(DATABASE_PATH), read_only=True)
df = con.execute(query).fetchdf()

print(df.to_string(index=False))

con.close()