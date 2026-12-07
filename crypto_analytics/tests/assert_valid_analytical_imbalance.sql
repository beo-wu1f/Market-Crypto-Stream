
SELECT
    snapshot_id,
    symbol,
    bid_depth,
    ask_depth,
    imbalance
FROM {{ ref('fct_order_book_metrics') }}
WHERE imbalance < -1
   OR imbalance > 1
