
SELECT
    snapshot_id,
    symbol,
    imbalance
FROM {{ ref('stg_order_book_snapshots') }}
WHERE imbalance < -1
   OR imbalance > 1
