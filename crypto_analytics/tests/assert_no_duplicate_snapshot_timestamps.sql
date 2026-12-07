
SELECT
    symbol,
    snapshot_time_ms,
    COUNT(*) AS occurrences
FROM {{ ref('stg_order_book_snapshots') }}
GROUP BY
    symbol,
    snapshot_time_ms
HAVING COUNT(*) > 1
