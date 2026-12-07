
SELECT
    snapshot_id,
    side,
    price,
    level_rank,
    COUNT(*) AS occurrences
FROM {{ ref('stg_order_book_levels') }}
GROUP BY
    snapshot_id,
    side,
    price,
    level_rank
HAVING COUNT(*) > 1
