SELECT *
FROM {{ ref('fct_order_book_minute') }}
WHERE first_mid_price <= 0
   OR last_mid_price <= 0