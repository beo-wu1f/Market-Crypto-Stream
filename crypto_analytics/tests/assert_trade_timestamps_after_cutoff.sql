
SELECT
    trade_record_id,
    symbol,
    trade_time_ms,
    trade_timestamp_utc
FROM {{ ref('stg_crypto_trades') }}
WHERE trade_timestamp_utc <
      TIMESTAMPTZ '2026-10-01 00:00:00+00'
