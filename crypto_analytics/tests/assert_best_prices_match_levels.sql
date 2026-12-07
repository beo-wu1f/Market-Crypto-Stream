
WITH calculated_prices AS (
    SELECT
        snapshot_id,
        MAX(CASE
            WHEN side = 'bid' THEN price
        END) AS calculated_best_bid,
        MIN(CASE
            WHEN side = 'ask' THEN price
        END) AS calculated_best_ask
    FROM {{ ref('stg_order_book_levels') }}
    GROUP BY snapshot_id
)

SELECT
    s.snapshot_id,
    s.symbol,
    s.best_bid,
    cp.calculated_best_bid,
    s.best_ask,
    cp.calculated_best_ask
FROM {{ ref('stg_order_book_snapshots') }} AS s
LEFT JOIN calculated_prices AS cp
    ON s.snapshot_id = cp.snapshot_id
WHERE s.best_bid != cp.calculated_best_bid
   OR s.best_ask != cp.calculated_best_ask
   OR cp.snapshot_id IS NULL
