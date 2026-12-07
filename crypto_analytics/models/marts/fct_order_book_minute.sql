SELECT
    DATE_TRUNC('minute', snapshot_timestamp_utc) AS minute_timestamp_utc,
    symbol,

    COUNT(*) AS snapshot_count,

    AVG(spread) AS average_spread,
    AVG(spread_bps) AS average_spread_bps,

    AVG(bid_depth) AS average_bid_depth,
    AVG(ask_depth) AS average_ask_depth,
    AVG(imbalance) AS average_imbalance,

    FIRST(mid_price ORDER BY snapshot_timestamp_utc) AS first_mid_price,
    LAST(mid_price ORDER BY snapshot_timestamp_utc) AS last_mid_price

FROM {{ ref('fct_order_book_metrics') }}

GROUP BY
    DATE_TRUNC('minute', snapshot_timestamp_utc),
    symbol