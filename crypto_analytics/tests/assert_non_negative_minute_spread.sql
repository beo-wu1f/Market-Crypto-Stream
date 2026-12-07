SELECT *
FROM {{ ref('fct_order_book_minute') }}
WHERE average_spread < 0