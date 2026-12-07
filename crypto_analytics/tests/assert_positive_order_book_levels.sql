
SELECT
    level_id,
    snapshot_id,
    side,
    price,
    quantity
FROM {{ ref('stg_order_book_levels') }}
WHERE price <= 0
   OR quantity <= 0
