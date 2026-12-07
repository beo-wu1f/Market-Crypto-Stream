
SELECT
    'BTCUSDT' AS expected_symbol
WHERE NOT EXISTS (
    SELECT 1
    FROM {{ ref('stg_crypto_trades') }}
    WHERE symbol = 'BTCUSDT'
)
