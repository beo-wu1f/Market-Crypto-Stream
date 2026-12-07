
SELECT
    symbol,
    trade_id,
    COUNT(*) AS occurrences
FROM {{ ref('stg_crypto_trades') }}
GROUP BY
    symbol,
    trade_id
HAVING COUNT(*) > 1
