SELECT *
FROM {{ ref('fct_order_book_minute') }}
WHERE average_imbalance < -1
   OR average_imbalance > 1