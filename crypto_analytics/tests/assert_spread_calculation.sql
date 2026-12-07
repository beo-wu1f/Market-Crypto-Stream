
SELECT
    snapshot_id,
    symbol,
    best_bid,
    best_ask,
    spread,
    best_ask - best_bid AS calculated_spread
FROM {{ ref('stg_order_book_snapshots') }}
WHERE ABS(
    spread - (best_ask - best_bid)
) > 0.00000001
