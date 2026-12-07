from pathlib import Path

import duckdb


DATABASE_PATH = Path(__file__).resolve().parent / "dev.duckdb"


query = """

WITH minute_returns AS (
    SELECT
        average_imbalance,
        (
            (last_mid_price - first_mid_price)
            / NULLIF(first_mid_price, 0)
        ) * 100 AS midpoint_return_pct,
        CASE
            WHEN average_imbalance < -0.10
                THEN 'Negative imbalance'
            WHEN average_imbalance > 0.10
                THEN 'Positive imbalance'
            ELSE 'Near-balanced'
        END AS imbalance_group
    FROM fct_market_microstructure
    WHERE average_imbalance IS NOT NULL
      AND first_mid_price IS NOT NULL
      AND last_mid_price IS NOT NULL
      AND first_mid_price <> 0
)
SELECT
    imbalance_group,
    COUNT(*) AS minute_count,
    ROUND(AVG(average_imbalance), 4) AS avg_imbalance,
    ROUND(AVG(midpoint_return_pct), 6) AS avg_return_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE midpoint_return_pct > 0
        ) / COUNT(*),
        2
    ) AS positive_return_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE midpoint_return_pct < 0
        ) / COUNT(*),
        2
    ) AS negative_return_pct
FROM minute_returns
GROUP BY imbalance_group
ORDER BY
    CASE imbalance_group
        WHEN 'Negative imbalance' THEN 1
        WHEN 'Near-balanced' THEN 2
        ELSE 3
    END;

"""

con = duckdb.connect(str(DATABASE_PATH), read_only=True)
df = con.execute(query).df()
print(df)
con.close()