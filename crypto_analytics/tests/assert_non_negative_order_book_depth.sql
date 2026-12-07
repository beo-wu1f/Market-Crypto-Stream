
SELECT
    snapshot_id,
    symbol,
    bid_depth,
    ask_depth
FROM {{ ref('stg_order_book_snapshots') }}
WHERE bid_depth < 0
   OR ask_depth < 0
