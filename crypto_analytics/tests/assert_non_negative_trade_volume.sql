
SELECT *
FROM {{ ref('fct_trade_activity') }}
WHERE total_volume < 0
