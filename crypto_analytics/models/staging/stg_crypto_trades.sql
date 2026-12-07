{{ config(materialized='view') }}

WITH source AS (

    SELECT *
    FROM read_parquet('{{ var("parquet_dir") }}/crypto_trades.parquet')
)

SELECT
    CAST(id AS BIGINT) AS trade_record_id,
    CAST(event_type AS VARCHAR) AS event_type,

    CAST(event_time AS BIGINT) AS event_time_ms,
    to_timestamp(event_time / 1000.0) AS event_timestamp_utc,

    CAST(symbol AS VARCHAR) AS symbol,
    CAST(trade_id AS BIGINT) AS trade_id,

    CAST(price AS DECIMAL(38, 18)) AS price,
    CAST(quantity AS DECIMAL(38, 18)) AS quantity,

    CAST(trade_time AS BIGINT) AS trade_time_ms,
    to_timestamp(trade_time / 1000.0) AS trade_timestamp_utc,

    CAST(buyer_is_maker AS BOOLEAN) AS buyer_is_maker

FROM source