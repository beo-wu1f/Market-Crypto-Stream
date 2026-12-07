
SELECT *
FROM {{ ref('fct_market_microstructure') }}
WHERE snapshot_count IS NOT NULL
  AND snapshot_count <= 0
