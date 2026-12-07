
SELECT
    snapshot_id,
    symbol,
    bid_depth,
    ask_depth
FROM {{ ref('fct_order_book_metrics') }}
WHERE bid_depth < 0
   OR ask_depth < 0
