
SELECT
    level_id,
    snapshot_id,
    side,
    level_rank
FROM {{ ref('stg_order_book_levels') }}
WHERE level_rank <= 0
