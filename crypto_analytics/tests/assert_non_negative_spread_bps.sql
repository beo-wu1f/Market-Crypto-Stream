
SELECT
    snapshot_id,
    symbol,
    spread,
    mid_price,
    spread_bps
FROM {{ ref('fct_order_book_metrics') }}
WHERE spread_bps < 0
