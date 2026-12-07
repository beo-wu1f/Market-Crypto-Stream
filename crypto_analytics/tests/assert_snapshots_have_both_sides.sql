
SELECT
    s.snapshot_id,
    s.symbol
FROM {{ ref('stg_order_book_snapshots') }} AS s
LEFT JOIN {{ ref('stg_order_book_levels') }} AS l
    ON s.snapshot_id = l.snapshot_id
GROUP BY
    s.snapshot_id,
    s.symbol
HAVING
    COUNT(CASE WHEN l.side = 'bid' THEN 1 END) = 0
    OR COUNT(CASE WHEN l.side = 'ask' THEN 1 END) = 0
