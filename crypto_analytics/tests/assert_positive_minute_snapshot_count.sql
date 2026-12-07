SELECT *
FROM {{ ref('fct_order_book_minute') }}
WHERE snapshot_count <= 0