
SELECT
    snapshot_id,
    symbol,
    snapshot_time_ms,
    snapshot_timestamp_utc
FROM {{ ref('stg_order_book_snapshots') }}
WHERE snapshot_time_ms >
      (EPOCH(CURRENT_TIMESTAMP) * 1000)
