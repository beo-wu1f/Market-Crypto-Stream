
SELECT
    snapshot_id,
    symbol,
    mid_price
FROM {{ ref('fct_order_book_metrics') }}
WHERE mid_price <= 0
