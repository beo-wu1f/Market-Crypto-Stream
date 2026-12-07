SELECT *
FROM {{ ref('fct_order_book_minute') }}
WHERE average_bid_depth < 0
   OR average_ask_depth < 0