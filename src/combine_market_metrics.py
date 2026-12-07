import sqlite3
from pathlib import Path

import pandas as pd


# -------------------------------------------------
# Paths
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"


# -------------------------------------------------
# Configuration
# -------------------------------------------------

WINDOW_MS = 5_000


# -------------------------------------------------
# Load raw data
# -------------------------------------------------

def load_data():

    connection = sqlite3.connect(DATABASE_PATH)

    trades = pd.read_sql_query(
        """
        SELECT
            trade_time,
            price,
            quantity,
            buyer_is_maker
        FROM crypto_trades
        ORDER BY trade_time
        """,
        connection,
    )

    order_book = pd.read_sql_query(
        """
        SELECT
            timestamp,
            symbol,
            best_bid,
            best_ask,
            mid_price,
            spread,
            bid_depth,
            ask_depth,
            imbalance
        FROM order_book_snapshots
        ORDER BY timestamp
        """,
        connection,
    )

    connection.close()

    return trades, order_book


# -------------------------------------------------
# Prepare trade metrics
# -------------------------------------------------

def build_trade_windows(trades):

    if trades.empty:
        return pd.DataFrame()

    trades["price"] = trades["price"].astype(float)
    trades["quantity"] = trades["quantity"].astype(float)

    # Put each trade into a 5-second window.
    trades["window"] = (
        trades["trade_time"] // WINDOW_MS
    ) * WINDOW_MS

    trades["trade_value"] = (
        trades["price"] * trades["quantity"]
    )

    # Binance:
    # buyer_is_maker = False
    # means the buyer was aggressive.
    #
    # buyer_is_maker = True
    # means the seller was aggressive.

    trades["aggressive_buy_volume"] = trades.apply(
        lambda row:
            row["quantity"]
            if not row["buyer_is_maker"]
            else 0.0,
        axis=1,
    )

    trades["aggressive_sell_volume"] = trades.apply(
        lambda row:
            row["quantity"]
            if row["buyer_is_maker"]
            else 0.0,
        axis=1,
    )

    metrics = (
        trades
        .groupby("window")
        .agg(
            trade_count=("quantity", "count"),
            total_volume=("quantity", "sum"),
            aggressive_buy_volume=(
                "aggressive_buy_volume",
                "sum",
            ),
            aggressive_sell_volume=(
                "aggressive_sell_volume",
                "sum",
            ),
            total_trade_value=(
                "trade_value",
                "sum",
            ),
        )
        .reset_index()
    )

    metrics["net_aggressive_volume"] = (
        metrics["aggressive_buy_volume"]
        - metrics["aggressive_sell_volume"]
    )

    metrics["vwap"] = (
        metrics["total_trade_value"]
        / metrics["total_volume"]
    )

    metrics = metrics.drop(
        columns=["total_trade_value"]
    )

    return metrics


# -------------------------------------------------
# Match order-book state to trade windows
# -------------------------------------------------

def combine_data(trade_metrics, order_book):

    if trade_metrics.empty or order_book.empty:
        return pd.DataFrame()

    order_book["timestamp"] = (
        order_book["timestamp"].astype("int64")
    )

    numeric_columns = [
        "best_bid",
        "best_ask",
        "mid_price",
        "spread",
        "bid_depth",
        "ask_depth",
        "imbalance",
    ]

    for column in numeric_columns:
        order_book[column] = (
            order_book[column].astype(float)
        )

    trade_metrics = trade_metrics.rename(
        columns={"window": "timestamp"}
    )

    trade_metrics = trade_metrics.sort_values(
        "timestamp"
    )

    order_book = order_book.sort_values(
        "timestamp"
    )

    # Match every order-book snapshot with
    # the most recent trade window.
    combined = pd.merge_asof(
        order_book,
        trade_metrics,
        on="timestamp",
        direction="backward",
        tolerance=WINDOW_MS,
    )

    # Remove snapshots for which no trade window
    # existed within the allowed 5-second range.
    combined = combined.dropna(
        subset=["trade_count"]
    )

    # Calculate spread in basis points.
    combined["spread_bps"] = (
        combined["spread"]
        / combined["mid_price"]
    ) * 10_000

    # Keep useful columns in a logical order.
    combined = combined[
        [
            "timestamp",
            "symbol",
            "trade_count",
            "total_volume",
            "aggressive_buy_volume",
            "aggressive_sell_volume",
            "net_aggressive_volume",
            "vwap",
            "best_bid",
            "best_ask",
            "mid_price",
            "spread",
            "spread_bps",
            "bid_depth",
            "ask_depth",
            "imbalance",
        ]
    ]

    return combined


# -------------------------------------------------
# Save dataset
# -------------------------------------------------

def save_data(data):

    output_path = Path(OUTPUT_PATH)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    data.to_parquet(
        output_path,
        index=False,
    )

    print()
    print(
        f"Saved combined dataset to: "
        f"{OUTPUT_PATH}"
    )


# -------------------------------------------------
# Main
# -------------------------------------------------

def main():

    print()
    print("=" * 70)
    print(" COMBINING TRADE + ORDER-BOOK DATA")
    print("=" * 70)
    print()

    print("Loading SQLite data...")

    trades, order_book = load_data()

    print(
        f"Trades loaded: "
        f"{len(trades):,}"
    )

    print(
        f"Order-book snapshots loaded: "
        f"{len(order_book):,}"
    )

    print()
    print("Building 5-second trade windows...")

    trade_metrics = build_trade_windows(
        trades
    )

    print(
        f"Trade windows created: "
        f"{len(trade_metrics):,}"
    )

    print()
    print(
        "Matching order-book snapshots "
        "with trade windows..."
    )

    combined = combine_data(
        trade_metrics,
        order_book,
    )

    print(
        f"Combined rows: "
        f"{len(combined):,}"
    )

    if combined.empty:

        print()
        print(
            "ERROR: No combined rows were produced."
        )

        return

    save_data(combined)

    # -------------------------------------------------
    # Summary
    # -------------------------------------------------

    first_timestamp = combined["timestamp"].min()
    last_timestamp = combined["timestamp"].max()

    print()
    print("=" * 70)
    print(" COMBINED DATASET SUMMARY")
    print("=" * 70)

    print(
        f"Rows:        "
        f"{len(combined):,}"
    )

    print(
        f"First time:  "
        f"{first_timestamp}"
    )

    print(
        f"Last time:   "
        f"{last_timestamp}"
    )

    print()
    print("Sample:")
    print()

    print(
        combined.head(10).to_string(
            index=False
        )
    )

    print()
    print("=" * 70)


if __name__ == "__main__":
    main()