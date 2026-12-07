SELECT *
FROM {{ ref('fct_market_microstructure') }}
WHERE data_coverage NOT IN (
    'both',
    'trade_only',
    'order_book_only'
)
   OR data_coverage IS NULL