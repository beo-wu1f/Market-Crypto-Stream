import pandas as pd


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"
OUTPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "ml_dataset.parquet"

HORIZONS_SECONDS = [5, 30, 60, 120]


def add_future_returns(df):

    future_prices = df[
        ["timestamp", "mid_price"]
    ].copy()

    future_prices = future_prices.rename(
        columns={
            "timestamp": "future_timestamp",
            "mid_price": "future_mid_price",
        }
    )

    future_prices = future_prices.sort_values(
        "future_timestamp"
    )

    for horizon in HORIZONS_SECONDS:

        # The timestamp we actually want to investigate:
        #
        # current time + N seconds
        target_timestamp = (
            df["timestamp"] + horizon * 1000
        )

        current = pd.DataFrame({
            "timestamp": df["timestamp"],
            "mid_price": df["mid_price"],
            "target_timestamp": target_timestamp,
        })

        current = current.sort_values(
            "target_timestamp"
        )

        matched = pd.merge_asof(
            current,
            future_prices,
            left_on="target_timestamp",
            right_on="future_timestamp",
            direction="forward",
            tolerance=7500,
        )

        # Restore original row ordering.
        matched = matched.sort_values(
            "timestamp"
        )

        df[f"future_mid_price_{horizon}s"] = (
            matched["future_mid_price"].values
        )

        df[f"future_return_{horizon}s"] = (
            df[f"future_mid_price_{horizon}s"]
            / df["mid_price"]
            - 1
        )

    return df

    for horizon in HORIZONS_SECONDS:

        future_timestamp = (
            df["timestamp"] + horizon * 1000
        )

        future_prices = df[
            ["timestamp", "mid_price"]
        ].copy()

        future_prices = future_prices.rename(
            columns={
                "timestamp": "future_timestamp",
                "mid_price": "future_mid_price",
            }
        )

        # Find the first available observation at or after
        # the requested future timestamp.
        matched = pd.merge_asof(
            df[
                [
                    "timestamp",
                    "mid_price",
                ]
            ].sort_values("timestamp"),

            future_prices.sort_values("future_timestamp"),

            left_on="timestamp",
            right_on="future_timestamp",

            direction="forward",

            # Allow up to 3 seconds of timing difference.
            tolerance=3000,
        )

        df[f"future_mid_price_{horizon}s"] = (
            matched["future_mid_price"].values
        )

        df[f"future_return_{horizon}s"] = (
            df[f"future_mid_price_{horizon}s"]
            / df["mid_price"]
            - 1
        )

    return df


def main():

    print("=" * 70)
    print(" CREATING ML RESEARCH DATASET")
    print("=" * 70)
    print()

    # ------------------------------------------------------------
    # Load
    # ------------------------------------------------------------

    df = pd.read_parquet(INPUT_PATH)

    df = (
        df
        .sort_values("timestamp")
        .reset_index(drop=True)
    )

    print(
        f"Input rows: {len(df):,}"
    )

    # ------------------------------------------------------------
    # Create trade imbalance
    # ------------------------------------------------------------

    df["trade_imbalance"] = (
        (
            df["aggressive_buy_volume"]
            - df["aggressive_sell_volume"]
        )
        / df["total_volume"]
    )

    # ------------------------------------------------------------
    # Add future outcomes
    # ------------------------------------------------------------

    print()
    print("Creating future price outcomes...")

    df = add_future_returns(df)

    # ------------------------------------------------------------
    # Keep research columns
    # ------------------------------------------------------------

    feature_columns = [
        "timestamp",
        "symbol",

        # Current market state
        "mid_price",
        "vwap",

        # Trading activity
        "trade_count",
        "total_volume",
        "aggressive_buy_volume",
        "aggressive_sell_volume",
        "net_aggressive_volume",
        "trade_imbalance",

        # Order book
        "best_bid",
        "best_ask",
        "spread",
        "spread_bps",
        "bid_depth",
        "ask_depth",
        "imbalance",
    ]

    target_columns = []

    for horizon in HORIZONS_SECONDS:

        target_columns.extend(
            [
                f"future_mid_price_{horizon}s",
                f"future_return_{horizon}s",
            ]
        )

    df = df[
        feature_columns + target_columns
    ]

    # ------------------------------------------------------------
    # Save
    # ------------------------------------------------------------

    df.to_parquet(
        OUTPUT_PATH,
        index=False,
    )

    print()
    print(
        f"Saved ML dataset to:"
        f" {OUTPUT_PATH}"
    )

    # ------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print(" DATASET SUMMARY")
    print("-" * 70)

    print(
        f"Rows:    {len(df):,}"
    )

    print(
        f"Columns: {len(df.columns)}"
    )

    print()

    print("Future-return availability:")

    for horizon in HORIZONS_SECONDS:

        column = f"future_return_{horizon}s"

        available = df[column].notna().sum()
        missing = df[column].isna().sum()

        print(
            f"{horizon:>3} sec: "
            f"{available:,} available | "
            f"{missing:,} missing"
        )

    print()
    print("=" * 70)
    print(" ML DATASET CREATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()