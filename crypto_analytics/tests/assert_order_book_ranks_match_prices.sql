
WITH ranked_levels AS (
    SELECT
        snapshot_id,
        side,
        price,
        level_rank,
        CASE
            WHEN side = 'bid' THEN
                ROW_NUMBER() OVER (
                    PARTITION BY snapshot_id, side
                    ORDER BY price DESC
                )
            WHEN side = 'ask' THEN
                ROW_NUMBER() OVER (
                    PARTITION BY snapshot_id, side
                    ORDER BY price ASC
                )
        END AS expected_rank
    FROM {{ ref('stg_order_book_levels') }}
)

SELECT
    snapshot_id,
    side,
    price,
    level_rank,
    expected_rank
FROM ranked_levels
WHERE level_rank != expected_rank
