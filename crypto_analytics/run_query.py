from pathlib import Path

import duckdb


DATABASE_PATH = Path(__file__).resolve().parent / "dev.duckdb"

query = """
SELECT
    minute_timestamp_utc,
    average_imbalance,
    first_mid_price,
    last_mid_price,
    ROUND(
        (
            (last_mid_price - first_mid_price)
            / NULLIF(first_mid_price, 0)
        ) * 100,
        6
    ) AS midpoint_return_pct
FROM fct_market_microstructure
WHERE average_imbalance IS NOT NULL
  AND first_mid_price IS NOT NULL
  AND last_mid_price IS NOT NULL
ORDER BY minute_timestamp_utc
LIMIT 20;
"""

con = duckdb.connect(str(DATABASE_PATH), read_only=True)
df = con.execute(query).df()
print(df)
con.close()