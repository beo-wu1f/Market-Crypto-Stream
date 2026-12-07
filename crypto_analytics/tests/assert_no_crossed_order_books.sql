
SELECT
    snapshot_id,
    symbol,
    snapshot_timestamp_utc,
    best_bid,
    best_ask
FROM {{ ref('stg_order_book_snapshots') }}
WHERE best_bid > best_ask