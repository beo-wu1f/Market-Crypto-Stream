
SELECT *
FROM {{ ref('fct_trade_activity') }}
WHERE min_trade_price > max_trade_price
