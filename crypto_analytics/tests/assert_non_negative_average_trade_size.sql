
SELECT *
FROM {{ ref('fct_trade_activity') }}
WHERE average_trade_size < 0
