
SELECT
    trade_record_id,
    price,
    quantity
FROM {{ ref('stg_crypto_trades') }}
WHERE price <= 0
   OR quantity <= 0
