import duckdb


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = PROJECT_ROOT / "data" / "analytics" / "combined_market_metrics.parquet"


def main():
    connection = duckdb.connect()

    print("=== COMBINED MARKET METRICS ANALYSIS ===")

    # ---------------------------------------------------------
    # 1. Basic dataset information
    # ---------------------------------------------------------

    row_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM '{PARQUET_PATH}'
        """
    ).fetchone()[0]

    print(f"\nAnalytical windows: {row_count:,}")

    # ---------------------------------------------------------
    # 2. Summary statistics
    # ---------------------------------------------------------

    print("\n=== SUMMARY STATISTICS ===")

    summary = connection.execute(
        f"""
        SELECT
            MIN(trade_count) AS min_trades,
            MAX(trade_count) AS max_trades,
            AVG(trade_count) AS avg_trades,

            SUM(total_volume) AS total_volume,
            AVG(total_volume) AS avg_window_volume,

            MIN(vwap) AS min_vwap,
            MAX(vwap) AS max_vwap,
            AVG(vwap) AS avg_vwap,

            AVG(trade_imbalance) AS avg_trade_imbalance,
            AVG(book_imbalance) AS avg_book_imbalance,

            AVG(spread) AS avg_spread,
            AVG(spread_bps) AS avg_spread_bps,

            AVG(bid_depth) AS avg_bid_depth,
            AVG(ask_depth) AS avg_ask_depth

        FROM '{PARQUET_PATH}'
        """
    ).fetchone()

    labels = [
        "Min trades/window",
        "Max trades/window",
        "Avg trades/window",
        "Total BTC volume",
        "Avg BTC/window",
        "Min VWAP",
        "Max VWAP",
        "Avg VWAP",
        "Avg trade imbalance",
        "Avg book imbalance",
        "Avg spread",
        "Avg spread (bps)",
        "Avg bid depth",
        "Avg ask depth",
    ]

    for label, value in zip(labels, summary):
        print(f"{label}: {value}")

    # ---------------------------------------------------------
    # 3. Strongest aggressive buying
    # ---------------------------------------------------------

    print("\n=== STRONGEST BUY PRESSURE ===")

    rows = connection.execute(
        f"""
        SELECT
            window_start,
            trade_count,
            total_volume,
            trade_imbalance,
            book_imbalance,
            vwap,
            mid_price
        FROM '{PARQUET_PATH}'
        ORDER BY trade_imbalance DESC
        LIMIT 5
        """
    ).fetchall()

    for row in rows:
        print(row)

    # ---------------------------------------------------------
    # 4. Strongest aggressive selling
    # ---------------------------------------------------------

    print("\n=== STRONGEST SELL PRESSURE ===")

    rows = connection.execute(
        f"""
        SELECT
            window_start,
            trade_count,
            total_volume,
            trade_imbalance,
            book_imbalance,
            vwap,
            mid_price
        FROM '{PARQUET_PATH}'
        ORDER BY trade_imbalance ASC
        LIMIT 5
        """
    ).fetchall()

    for row in rows:
        print(row)

    # ---------------------------------------------------------
    # 5. Strongest order-book imbalance
    # ---------------------------------------------------------

    print("\n=== STRONGEST BID-SIDE BOOK PRESSURE ===")

    rows = connection.execute(
        f"""
        SELECT
            window_start,
            trade_imbalance,
            book_imbalance,
            bid_depth,
            ask_depth,
            spread_bps,
            mid_price
        FROM '{PARQUET_PATH}'
        ORDER BY book_imbalance DESC
        LIMIT 5
        """
    ).fetchall()

    for row in rows:
        print(row)

    print("\n=== STRONGEST ASK-SIDE BOOK PRESSURE ===")

    rows = connection.execute(
        f"""
        SELECT
            window_start,
            trade_imbalance,
            book_imbalance,
            bid_depth,
            ask_depth,
            spread_bps,
            mid_price
        FROM '{PARQUET_PATH}'
        ORDER BY book_imbalance ASC
        LIMIT 5
        """
    ).fetchall()

    for row in rows:
        print(row)

    # ---------------------------------------------------------
    # 6. Trade vs order-book imbalance relationship
    # ---------------------------------------------------------

    print("\n=== TRADE VS ORDER-BOOK IMBALANCE ===")

    correlation = connection.execute(
        f"""
        SELECT
            CORR(trade_imbalance, book_imbalance)
        FROM '{PARQUET_PATH}'
        """
    ).fetchone()[0]

    print(f"Correlation: {correlation}")

    # ---------------------------------------------------------
    # 7. High-activity windows
    # ---------------------------------------------------------

    print("\n=== HIGHEST ACTIVITY WINDOWS ===")

    rows = connection.execute(
        f"""
        SELECT
            window_start,
            trade_count,
            total_volume,
            trade_imbalance,
            book_imbalance,
            vwap,
            mid_price
        FROM '{PARQUET_PATH}'
        ORDER BY total_volume DESC
        LIMIT 10
        """
    ).fetchall()

    for row in rows:
        print(row)

    connection.close()


if __name__ == "__main__":
    main()