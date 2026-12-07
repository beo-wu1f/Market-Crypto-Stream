
SELECT *
FROM {{ ref('fct_trade_activity') }}
WHERE trade_count <= 0
