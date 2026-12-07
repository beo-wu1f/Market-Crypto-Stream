
SELECT
    snapshot_id,
    symbol,
    best_bid,
    best_ask,
    spread
FROM {{ ref('stg_order_book_snapshots') }}
WHERE spread < 0
