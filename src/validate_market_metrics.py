import pandas as pd

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"


def main():

    print("=" * 70)
    print(" MARKET METRICS DATA VALIDATION")
    print("=" * 70)
    print()

    df = pd.read_parquet(INPUT_PATH)

    print(f"Rows:    {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print()

    # ------------------------------------------------------------
    # 1. Missing values
    # ------------------------------------------------------------

    print("-" * 70)
    print("1. MISSING VALUES")
    print("-" * 70)

    missing = df.isna().sum()

    if missing.sum() == 0:
        print("PASS — No missing values.")
    else:
        print("WARNING — Missing values found:")
        print(missing[missing > 0])

    print()

    # ------------------------------------------------------------
    # 2. Duplicate timestamps
    # ------------------------------------------------------------

    print("-" * 70)
    print("2. DUPLICATE TIMESTAMPS")
    print("-" * 70)

    duplicate_count = df.duplicated(
        subset=["timestamp", "symbol"]
    ).sum()

    if duplicate_count == 0:
        print("PASS — No duplicate timestamp/symbol combinations.")
    else:
        print(f"WARNING — {duplicate_count:,} duplicates found.")

    print()

    # ------------------------------------------------------------
    # 3. Timestamp ordering
    # ------------------------------------------------------------

    print("-" * 70)
    print("3. TIMESTAMP ORDER")
    print("-" * 70)

    timestamp_diff = df["timestamp"].diff().dropna()

    if (timestamp_diff >= 0).all():
        print("PASS — Timestamps are in chronological order.")
    else:
        print("FAIL — Timestamp ordering problem detected.")

    print()

    # ------------------------------------------------------------
    # 4. Timestamp gaps
    # ------------------------------------------------------------

    print("-" * 70)
    print("4. TIMESTAMP GAPS")
    print("-" * 70)

    print(
        f"Smallest gap: {timestamp_diff.min():,.0f} ms"
    )
    print(
        f"Largest gap:  {timestamp_diff.max():,.0f} ms"
    )
    print(
        f"Average gap:  {timestamp_diff.mean():,.2f} ms"
    )

    large_gaps = timestamp_diff[timestamp_diff > 10_000]

    print(
        f"Gaps > 10 seconds: {len(large_gaps):,}"
    )

    print()

    # ------------------------------------------------------------
    # 5. Trade volume
    # ------------------------------------------------------------

    print("-" * 70)
    print("5. TRADE VOLUME")
    print("-" * 70)

    negative_volume = (df["total_volume"] < 0).sum()
    zero_volume = (df["total_volume"] == 0).sum()

    print(f"Negative volume: {negative_volume:,}")
    print(f"Zero volume:     {zero_volume:,}")

    if negative_volume == 0:
        print("PASS — No negative trade volumes.")
    else:
        print("FAIL — Negative trade volumes found.")

    print()

    # ------------------------------------------------------------
    # 6. Trade counts
    # ------------------------------------------------------------

    print("-" * 70)
    print("6. TRADE COUNTS")
    print("-" * 70)

    invalid_trade_count = (df["trade_count"] <= 0).sum()

    print(f"Zero/negative trade-count rows: {invalid_trade_count:,}")

    if invalid_trade_count == 0:
        print("PASS — All windows contain trades.")
    else:
        print("WARNING — Some windows have zero/negative trade counts.")

    print()

    # ------------------------------------------------------------
    # 7. Prices
    # ------------------------------------------------------------

    print("-" * 70)
    print("7. PRICE VALIDATION")
    print("-" * 70)

    price_columns = [
        "vwap",
        "best_bid",
        "best_ask",
        "mid_price",
    ]

    for column in price_columns:

        invalid = (df[column] <= 0).sum()

        print(
            f"{column:12}: invalid = {invalid:,}"
        )

    print()

    # ------------------------------------------------------------
    # 8. Bid / Ask relationship
    # ------------------------------------------------------------

    print("-" * 70)
    print("8. BID / ASK VALIDATION")
    print("-" * 70)

    crossed = (df["best_bid"] > df["best_ask"]).sum()

    print(f"Crossed markets: {crossed:,}")

    if crossed == 0:
        print("PASS — No crossed bid/ask markets.")
    else:
        print("WARNING — Crossed markets detected.")

    print()

    # ------------------------------------------------------------
    # 9. Spread
    # ------------------------------------------------------------

    print("-" * 70)
    print("9. SPREAD VALIDATION")
    print("-" * 70)

    negative_spread = (df["spread"] < 0).sum()

    print(f"Negative spreads: {negative_spread:,}")

    if negative_spread == 0:
        print("PASS — No negative spreads.")
    else:
        print("FAIL — Negative spreads detected.")

    print()

    # ------------------------------------------------------------
    # 10. Mid-price consistency
    # ------------------------------------------------------------

    print("-" * 70)
    print("10. MID-PRICE CONSISTENCY")
    print("-" * 70)

    calculated_mid = (
        df["best_bid"] + df["best_ask"]
    ) / 2

    mid_difference = (
        df["mid_price"] - calculated_mid
    ).abs()

    inconsistent_mid = (
        mid_difference > 0.000001
    ).sum()

    print(
        f"Inconsistent mid-prices: {inconsistent_mid:,}"
    )

    if inconsistent_mid == 0:
        print("PASS — Mid-price matches bid/ask midpoint.")
    else:
        print("WARNING — Mid-price inconsistencies detected.")

    print()

    # ------------------------------------------------------------
    # 11. Imbalance
    # ------------------------------------------------------------

    print("-" * 70)
    print("11. ORDER-BOOK IMBALANCE")
    print("-" * 70)

    invalid_imbalance = (
        (df["imbalance"] < -1) |
        (df["imbalance"] > 1)
    ).sum()

    print(
        f"Outside [-1, 1]: {invalid_imbalance:,}"
    )

    if invalid_imbalance == 0:
        print("PASS — All imbalance values are valid.")
    else:
        print("FAIL — Invalid imbalance values found.")

    print()

    # ------------------------------------------------------------
    # 12. Aggressive volume consistency
    # ------------------------------------------------------------

    print("-" * 70)
    print("12. AGGRESSIVE BUY/SELL VOLUME")
    print("-" * 70)

    aggressive_total = (
        df["aggressive_buy_volume"] +
        df["aggressive_sell_volume"]
    )

    volume_difference = (
        aggressive_total - df["total_volume"]
    ).abs()

    inconsistent_volume = (
        volume_difference > 0.000000001
    ).sum()

    print(
        f"Inconsistent volume rows: {inconsistent_volume:,}"
    )

    if inconsistent_volume == 0:
        print("PASS — Buy + sell volume matches total volume.")
    else:
        print("WARNING — Aggressive volume mismatch detected.")

    print()

    # ------------------------------------------------------------
    # 13. VWAP sanity
    # ------------------------------------------------------------

    print("-" * 70)
    print("13. VWAP SANITY")
    print("-" * 70)

    vwap_outside_book = (
        (df["vwap"] < df["best_bid"]) |
        (df["vwap"] > df["best_ask"])
    ).sum()

    print(
        f"VWAP outside current bid/ask: {vwap_outside_book:,}"
    )

    print(
        "NOTE: This is not automatically an error."
    )
    print(
        "VWAP represents trades during the window, while"
    )
    print(
        "bid/ask represent the order book at the snapshot."
    )

    print()

    # ------------------------------------------------------------
    # 14. Statistical summary
    # ------------------------------------------------------------

    print("-" * 70)
    print("14. STATISTICAL SUMMARY")
    print("-" * 70)

    summary_columns = [
        "trade_count",
        "total_volume",
        "vwap",
        "mid_price",
        "spread",
        "spread_bps",
        "bid_depth",
        "ask_depth",
        "imbalance",
    ]

    print(
        df[summary_columns]
        .describe()
        .round(6)
        .to_string()
    )

    print()

    # ------------------------------------------------------------
    # Final
    # ------------------------------------------------------------

    print("=" * 70)
    print(" VALIDATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()