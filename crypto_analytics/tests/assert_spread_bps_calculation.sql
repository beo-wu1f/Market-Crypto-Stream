
SELECT
    snapshot_id,
    symbol,
    spread,
    mid_price,
    spread_bps,
    (spread / NULLIF(mid_price, 0)) * 10000
        AS expected_spread_bps
FROM {{ ref('fct_order_book_metrics') }}
WHERE ABS(
    spread_bps -
    ((spread / NULLIF(mid_price, 0)) * 10000)
) > 0.00000001
