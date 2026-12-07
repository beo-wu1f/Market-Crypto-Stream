import duckdb

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "trades" / "trades.parquet"
METRICS_PATH = PROJECT_ROOT / "data" / "analytics" / "trade_metrics.parquet"

connection = duckdb.connect()

raw = connection.execute(
    f"""
    SELECT
        COUNT(*) AS trade_count,
        SUM(CAST(quantity AS DOUBLE)) AS total_volume
    FROM '{RAW_PATH}'
    """
).fetchone()

metrics = connection.execute(
    f"""
    SELECT
        SUM(trade_count) AS trade_count,
        SUM(total_volume) AS total_volume
    FROM '{METRICS_PATH}'
    """
).fetchone()

raw_trade_count, raw_volume = raw
metric_trade_count, metric_volume = metrics

print("=== TRADE METRICS RECONCILIATION ===")

print(f"Raw trade count:       {raw_trade_count:,}")
print(f"Analytical trade count:{metric_trade_count:,.0f}")

print(f"\nRaw volume:             {raw_volume:.8f} BTC")
print(f"Analytical volume:      {metric_volume:.8f} BTC")

print("\n=== RESULTS ===")

if raw_trade_count == metric_trade_count:
    print("Trade count: PASS")
else:
    print("Trade count: FAIL")

if abs(raw_volume - metric_volume) < 1e-10:
    print("Volume:      PASS")
else:
    print("Volume:      FAIL")

connection.close()