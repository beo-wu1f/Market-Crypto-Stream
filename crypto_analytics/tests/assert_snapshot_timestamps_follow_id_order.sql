
WITH ordered_snapshots AS (
    SELECT
        snapshot_id,
        symbol,
        snapshot_time_ms,
        LAG(snapshot_time_ms) OVER (
            PARTITION BY symbol
            ORDER BY snapshot_id
        ) AS previous_timestamp_ms
    FROM {{ ref('stg_order_book_snapshots') }}
)

SELECT
    snapshot_id,
    symbol,
    previous_timestamp_ms,
    snapshot_time_ms
FROM ordered_snapshots
WHERE snapshot_time_ms < previous_timestamp_ms
