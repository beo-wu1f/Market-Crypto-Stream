
WITH ordered_snapshots AS (

    SELECT
        snapshot_id,
        snapshot_time_ms,

        LAG(snapshot_time_ms) OVER (
            ORDER BY snapshot_time_ms
        ) AS previous_snapshot_time_ms

    FROM {{ ref('stg_order_book_snapshots') }}

)

SELECT
    snapshot_id,
    previous_snapshot_time_ms,
    snapshot_time_ms,

    (snapshot_time_ms - previous_snapshot_time_ms)
        / 1000.0 AS gap_seconds

FROM ordered_snapshots

WHERE previous_snapshot_time_ms IS NOT NULL
  AND snapshot_time_ms - previous_snapshot_time_ms > 60000
