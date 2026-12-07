{{ config(materialized='view') }}

WITH source AS (

    SELECT *
    FROM read_parquet('{{ var("parquet_dir") }}/order_book_snapshots.parquet')

)

SELECT
    CAST(snapshot_id AS BIGINT) AS snapshot_id,

    CAST(timestamp AS BIGINT) AS snapshot_time_ms,
    to_timestamp(timestamp / 1000.0) AS snapshot_timestamp_utc,

    CAST(symbol AS VARCHAR) AS symbol,
    CAST(last_update_id AS BIGINT) AS last_update_id,

    CAST(best_bid AS DECIMAL(38, 18)) AS best_bid,
    CAST(best_ask AS DECIMAL(38, 18)) AS best_ask,
    CAST(mid_price AS DECIMAL(38, 18)) AS mid_price,
    CAST(spread AS DECIMAL(38, 18)) AS spread,

    CAST(bid_depth AS DECIMAL(38, 18)) AS bid_depth,
    CAST(ask_depth AS DECIMAL(38, 18)) AS ask_depth,
    CAST(imbalance AS DECIMAL(18, 10)) AS imbalance

FROM source