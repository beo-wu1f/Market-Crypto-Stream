SELECT
    COALESCE(t.minute_timestamp_utc, b.minute_timestamp_utc)
        AS minute_timestamp_utc,

    COALESCE(t.symbol, b.symbol) AS symbol,

    -- Trade activity metrics
    t.trade_count,
    t.total_volume,
    t.average_trade_size,
    t.min_trade_price,
    t.max_trade_price,
    t.average_trade_price,

    -- Order-book metrics
    b.snapshot_count,
    b.average_spread,
    b.average_spread_bps,
    b.average_bid_depth,
    b.average_ask_depth,
    b.average_imbalance,
    b.first_mid_price,
    b.last_mid_price,

    -- Data availability
    CASE
        WHEN t.minute_timestamp_utc IS NOT NULL
         AND b.minute_timestamp_utc IS NOT NULL
            THEN 'both'

        WHEN t.minute_timestamp_utc IS NOT NULL
            THEN 'trade_only'

        ELSE 'order_book_only'
    END AS data_coverage

FROM {{ ref('fct_trade_activity') }} AS t

FULL OUTER JOIN {{ ref('fct_order_book_minute') }} AS b
    ON t.minute_timestamp_utc = b.minute_timestamp_utc
   AND t.symbol = b.symbol