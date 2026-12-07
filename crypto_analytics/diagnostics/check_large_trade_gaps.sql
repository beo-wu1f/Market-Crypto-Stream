
WITH ordered_trades AS (

    SELECT
        trade_record_id,
        trade_id,
        trade_time_ms,

        LAG(trade_time_ms) OVER (
            ORDER BY trade_time_ms, trade_id
        ) AS previous_trade_time_ms

    FROM {{ ref('stg_crypto_trades') }}

)

SELECT
    trade_record_id,
    trade_id,
    previous_trade_time_ms,
    trade_time_ms,

    (trade_time_ms - previous_trade_time_ms)
        / 1000.0 AS gap_seconds

FROM ordered_trades

WHERE previous_trade_time_ms IS NOT NULL
  AND trade_time_ms - previous_trade_time_ms > 60000
