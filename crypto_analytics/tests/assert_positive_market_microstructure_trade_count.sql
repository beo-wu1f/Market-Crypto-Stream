
SELECT *
FROM {{ ref('fct_market_microstructure') }}
WHERE trade_count IS NOT NULL
  AND trade_count <= 0
