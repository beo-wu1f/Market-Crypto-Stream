import duckdb

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = PROJECT_ROOT / "data" / "analytics" / "trade_metrics.parquet"

connection = duckdb.connect()

print("=== ANALYTICAL PARQUET VERIFICATION ===")

row_count = connection.execute(
    f"""
    SELECT COUNT(*)
    FROM '{PARQUET_PATH}'
    """
).fetchone()[0]

print(f"Rows: {row_count:,}")

print("\nColumns:")

columns = connection.execute(
    f"""
    DESCRIBE SELECT *
    FROM '{PARQUET_PATH}'
    """
).fetchall()

for column in columns:
    print(f"- {column[0]} ({column[1]})")

print("\nFirst 5 analytical windows:")

rows = connection.execute(
    f"""
    SELECT *
    FROM '{PARQUET_PATH}'
    ORDER BY bucket
    LIMIT 5
    """
).fetchall()

for row in rows:
    print(row)

connection.close()