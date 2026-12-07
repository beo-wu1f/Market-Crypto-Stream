
WITH calculated_depth AS (
    SELECT
        snapshot_id,
        SUM(CASE
            WHEN side = 'bid' THEN quantity
            ELSE 0
        END) AS calculated_bid_depth,
        SUM(CASE
            WHEN side = 'ask' THEN quantity
            ELSE 0
        END) AS calculated_ask_depth
    FROM {{ ref('stg_order_book_levels') }}
    GROUP BY snapshot_id
)

SELECT
    s.snapshot_id,
    s.symbol,
    s.bid_depth,
    cd.calculated_bid_depth,
    s.ask_depth,
    cd.calculated_ask_depth
FROM {{ ref('stg_order_book_snapshots') }} AS s
LEFT JOIN calculated_depth AS cd
    ON s.snapshot_id = cd.snapshot_id
WHERE cd.snapshot_id IS NULL
   OR ABS(s.bid_depth - cd.calculated_bid_depth) > 0.00000001
   OR ABS(s.ask_depth - cd.calculated_ask_depth) > 0.00000001
