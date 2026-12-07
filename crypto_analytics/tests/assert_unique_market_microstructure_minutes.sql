SELECT
    minute_timestamp_utc,
    symbol,
    COUNT(*) AS row_count
FROM {{ ref('fct_market_microstructure') }}
GROUP BY
    minute_timestamp_utc,
    symbol
HAVING COUNT(*) > 1