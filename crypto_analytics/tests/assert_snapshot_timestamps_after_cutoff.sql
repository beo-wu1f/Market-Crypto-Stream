
SELECT
    snapshot_id,
    symbol,
    snapshot_time_ms,
    snapshot_timestamp_utc
FROM {{ ref('stg_order_book_snapshots') }}
WHERE snapshot_timestamp_utc <
      TIMESTAMPTZ '2026-10-01 00:00:00+00'
