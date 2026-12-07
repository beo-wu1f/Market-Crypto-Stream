
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_DIR = PROJECT_ROOT / "data" / "raw" / "parquet"

TRADES_PARQUET = (PARQUET_DIR / "crypto_trades.parquet").as_posix()
SNAPSHOTS_PARQUET = (PARQUET_DIR / "order_book_snapshots.parquet").as_posix()
LEVELS_PARQUET = (PARQUET_DIR / "order_book_levels.parquet").as_posix()

con = duckdb.connect()

con.execute(f"""
    CREATE VIEW trades AS
    SELECT * FROM read_parquet('{TRADES_PARQUET}');

    CREATE VIEW snapshots AS
    SELECT * FROM read_parquet('{SNAPSHOTS_PARQUET}');

    CREATE VIEW levels AS
    SELECT * FROM read_parquet('{LEVELS_PARQUET}');
""")

checks = {
    "Null trade IDs": """
        SELECT COUNT(*) FROM trades
        WHERE trade_id IS NULL OR symbol IS NULL
    """,
    "Duplicate symbol/trade IDs": """
        SELECT COUNT(*) FROM (
            SELECT symbol, trade_id
            FROM trades
            GROUP BY symbol, trade_id
            HAVING COUNT(*) > 1
        )
    """,
    "Invalid trade prices": """
        SELECT COUNT(*) FROM trades
        WHERE TRY_CAST(price AS DECIMAL(38, 18)) IS NULL
           OR TRY_CAST(price AS DECIMAL(38, 18)) <= 0
    """,
    "Invalid trade quantities": """
        SELECT COUNT(*) FROM trades
        WHERE TRY_CAST(quantity AS DECIMAL(38, 18)) IS NULL
           OR TRY_CAST(quantity AS DECIMAL(38, 18)) <= 0
    """,
    "Order-book levels without a snapshot": """
        SELECT COUNT(*)
        FROM levels l
        LEFT JOIN snapshots s
            ON l.snapshot_id = s.snapshot_id
        WHERE s.snapshot_id IS NULL
    """,
    "Crossed order books": """
        SELECT COUNT(*) FROM snapshots
        WHERE TRY_CAST(best_bid AS DECIMAL(38, 18))
            > TRY_CAST(best_ask AS DECIMAL(38, 18))
    """
}

for name, query in checks.items():
    result = con.execute(query).fetchone()[0]
    print(f"{name}: {result:,}")

con.close()
