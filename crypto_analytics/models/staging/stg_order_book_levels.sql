{{ config(materialized='view') }}

WITH source AS (

    SELECT *
    FROM read_parquet('{{ var("parquet_dir") }}/order_book_levels.parquet')

)

SELECT
    CAST(level_id AS BIGINT) AS level_id,
    CAST(snapshot_id AS BIGINT) AS snapshot_id,

    CAST(side AS VARCHAR) AS side,
    CAST(price AS DECIMAL(38, 18)) AS price,
    CAST(quantity AS DECIMAL(38, 18)) AS quantity,

    CAST(level_rank AS INTEGER) AS level_rank

FROM source