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
        current.minute_timestamp_utc,
        current.average_imbalance,
        next.minute_timestamp_utc AS next_timestamp,
        next.midpoint_return_pct AS next_minute_return_pct,
        CASE
            WHEN current.average_imbalance < -0.10
                THEN 'Negative imbalance'
            WHEN current.average_imbalance > 0.10
                THEN 'Positive imbalance'
            ELSE 'Near-balanced'
        END AS imbalance_group
    FROM minute_data AS current
    JOIN minute_data AS next
      ON next.minute_timestamp_utc =
         current.minute_timestamp_utc + INTERVAL '1 minute'
)
SELECT
    imbalance_group,
    COUNT(*) AS paired_minutes,
    ROUND(AVG(average_imbalance), 4) AS avg_imbalance,
    ROUND(AVG(next_minute_return_pct), 6)
        AS avg_next_minute_return_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE next_minute_return_pct > 0
        ) / COUNT(*),
        2
    ) AS positive_next_return_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE next_minute_return_pct < 0
        ) / COUNT(*),
        2
    ) AS negative_next_return_pct
FROM paired_minutes
GROUP BY imbalance_group
ORDER BY CASE imbalance_group
    WHEN 'Negative imbalance' THEN 1
    WHEN 'Near-balanced' THEN 2
    ELSE 3
END;

"""

con = duckdb.connect(str(DATABASE_PATH), read_only=True)
df = con.execute(query).df()
print(df)
con.close()