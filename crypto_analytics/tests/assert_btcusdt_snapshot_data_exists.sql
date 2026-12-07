
SELECT
    'BTCUSDT' AS expected_symbol
WHERE NOT EXISTS (
    SELECT 1
    FROM {{ ref('stg_order_book_snapshots') }}
    WHERE symbol = 'BTCUSDT'
)
