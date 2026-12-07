
SELECT
    trade_record_id,
    symbol,
    event_timestamp_utc,
    trade_timestamp_utc
FROM {{ ref('stg_crypto_trades') }}
WHERE event_timestamp_utc IS NULL
   OR trade_timestamp_utc IS NULL

UNION ALL

SELECT
    snapshot_id AS trade_record_id,
    symbol,
    snapshot_timestamp_utc AS event_timestamp_utc,
    snapshot_timestamp_utc AS trade_timestamp_utc
FROM {{ ref('stg_order_book_snapshots') }}
WHERE snapshot_timestamp_utc IS NULL
