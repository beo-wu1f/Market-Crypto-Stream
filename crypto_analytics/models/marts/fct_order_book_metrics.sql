
SELECT
    snapshot_id,
    snapshot_timestamp_utc,
    symbol,

    best_bid,
    best_ask,
    mid_price,
    spread,

    -- Spread relative to the mid-price, expressed in basis points
    (spread / NULLIF(mid_price, 0)) * 10000
        AS spread_bps,

    bid_depth,
    ask_depth,
    imbalance

FROM {{ ref('stg_order_book_snapshots') }}
