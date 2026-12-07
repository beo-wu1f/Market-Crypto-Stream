
SELECT
    snapshot_id,
    side,
    COUNT(*) AS level_count,
    MIN(level_rank) AS minimum_rank,
    MAX(level_rank) AS maximum_rank
FROM {{ ref('stg_order_book_levels') }}
GROUP BY
    snapshot_id,
    side
HAVING MIN(level_rank) != 1
    OR MAX(level_rank) != COUNT(*)
