
SELECT
    DATE_TRUNC('minute', trade_timestamp_utc) AS minute_timestamp_utc,
    symbol,

    COUNT(*) AS trade_count,
    SUM(quantity) AS total_volume,
    AVG(quantity) AS average_trade_size,

    MIN(price) AS min_trade_price,
    MAX(price) AS max_trade_price,
    AVG(price) AS average_trade_price

FROM {{ ref('stg_crypto_trades') }}

GROUP BY
    DATE_TRUNC('minute', trade_timestamp_utc),
    symbol
