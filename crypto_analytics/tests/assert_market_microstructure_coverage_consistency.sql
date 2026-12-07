
SELECT *
FROM {{ ref('fct_market_microstructure') }}
WHERE
    (
        data_coverage = 'both'
        AND (trade_count IS NULL OR snapshot_count IS NULL)
    )
    OR
    (
        data_coverage = 'trade_only'
        AND (trade_count IS NULL OR snapshot_count IS NOT NULL)
    )
    OR
    (
        data_coverage = 'order_book_only'
        AND (trade_count IS NOT NULL OR snapshot_count IS NULL)
    )
