
SELECT
    'BTCUSDT' AS expected_symbol
WHERE NOT EXISTS (
    SELECT 1
    FROM {{ ref('stg_order_book_levels') }} AS l
    INNER JOIN {{ ref('stg_order_book_snapshots') }} AS s
        ON l.snapshot_id = s.snapshot_id
    WHERE s.symbol = 'BTCUSDT'
)
