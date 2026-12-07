
SELECT *
FROM {{ ref('fct_market_microstructure') }}
WHERE
    (total_volume IS NOT NULL AND total_volume < 0)
    OR
    (average_spread IS NOT NULL AND average_spread < 0)
