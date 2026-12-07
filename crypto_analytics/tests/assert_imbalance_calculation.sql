
SELECT
    snapshot_id,
    symbol,
    bid_depth,
    ask_depth,
    imbalance,
    (bid_depth - ask_depth)
        / NULLIF(bid_depth + ask_depth, 0)
        AS calculated_imbalance
FROM {{ ref('stg_order_book_snapshots') }}
WHERE bid_depth + ask_depth > 0
  AND ABS(
      imbalance -
      (bid_depth - ask_depth)
          / NULLIF(bid_depth + ask_depth, 0)
  ) > 0.00000001
