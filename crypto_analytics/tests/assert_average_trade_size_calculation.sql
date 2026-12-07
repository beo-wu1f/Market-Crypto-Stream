
SELECT *
FROM {{ ref('fct_trade_activity') }}
WHERE ABS(
    average_trade_size
    - (total_volume / trade_count)
) > 0.000000000001
