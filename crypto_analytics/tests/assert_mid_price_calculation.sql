
SELECT
    snapshot_id,
    symbol,
    best_bid,
    best_ask,
    mid_price,
    (best_bid + best_ask) / 2 AS calculated_mid_price
FROM {{ ref('stg_order_book_snapshots') }}
WHERE ABS(
    mid_price - (best_bid + best_ask) / 2
) > 0.00000001
