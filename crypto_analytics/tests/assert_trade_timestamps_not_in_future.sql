
SELECT
    trade_record_id,
    symbol,
    event_time_ms,
    trade_time_ms,
    event_timestamp_utc,
    trade_timestamp_utc
FROM {{ ref('stg_crypto_trades') }}
WHERE event_time_ms > EPOCH(CURRENT_TIMESTAMP) * 1000
   OR trade_time_ms > EPOCH(CURRENT_TIMESTAMP) * 1000
