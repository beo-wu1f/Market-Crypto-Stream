import pandas as pd


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"


def format_ist(timestamp_ms):
    return pd.to_datetime(
        timestamp_ms,
        unit="ms",
        utc=True,
    ).tz_convert("Asia/Kolkata").strftime(
        "%Y-%m-%d %I:%M:%S %p IST"
    )


def main():

    print("=" * 70)
    print(" CRYPTO MARKET METRICS — EXPLORATORY ANALYSIS")
    print("=" * 70)
    print()

    # ------------------------------------------------------------
    # Load dataset
    # ------------------------------------------------------------

    df = pd.read_parquet(INPUT_PATH)

    df = df.sort_values("timestamp").reset_index(drop=True)

    print(f"Rows: {len(df):,}")
    print(
        f"Start: {format_ist(df['timestamp'].iloc[0])}"
    )
    print(
        f"End:   {format_ist(df['timestamp'].iloc[-1])}"
    )

    # ------------------------------------------------------------
    # Derived metrics
    # ------------------------------------------------------------

    # Normalized aggressive trade pressure.
    #
    # +1 = entirely aggressive buying
    #  0 = balanced
    # -1 = entirely aggressive selling
    df["trade_imbalance"] = (
        (
            df["aggressive_buy_volume"]
            - df["aggressive_sell_volume"]
        )
        / df["total_volume"]
    )

    # Price changes
    df["price_change"] = df["mid_price"].diff()

    df["price_return"] = (
        df["mid_price"].pct_change()
    )

    # Buy/sell percentages
    df["buy_ratio"] = (
        df["aggressive_buy_volume"]
        / df["total_volume"]
    )

    df["sell_ratio"] = (
        df["aggressive_sell_volume"]
        / df["total_volume"]
    )

    # ------------------------------------------------------------
    # 1. PRICE
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("1. PRICE")
    print("-" * 70)

    starting_price = df["mid_price"].iloc[0]
    ending_price = df["mid_price"].iloc[-1]

    total_return = (
        ending_price / starting_price - 1
    )

    print(f"Starting mid-price: ${starting_price:,.2f}")
    print(f"Ending mid-price:   ${ending_price:,.2f}")
    print(
        f"Minimum mid-price:  ${df['mid_price'].min():,.2f}"
    )
    print(
        f"Maximum mid-price:  ${df['mid_price'].max():,.2f}"
    )
    print(
        f"Overall price change: {total_return * 100:.4f}%"
    )

    # ------------------------------------------------------------
    # 2. TRADING ACTIVITY
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("2. TRADING ACTIVITY")
    print("-" * 70)

    print(
        f"Average trades / 5 sec: "
        f"{df['trade_count'].mean():,.2f}"
    )

    print(
        f"Median trades / 5 sec:  "
        f"{df['trade_count'].median():,.2f}"
    )

    print(
        f"Maximum trades / 5 sec: "
        f"{df['trade_count'].max():,.0f}"
    )

    print(
        f"Average BTC / 5 sec:    "
        f"{df['total_volume'].mean():,.4f}"
    )

    print(
        f"Median BTC / 5 sec:     "
        f"{df['total_volume'].median():,.4f}"
    )

    print(
        f"Maximum BTC / 5 sec:    "
        f"{df['total_volume'].max():,.4f}"
    )

    # ------------------------------------------------------------
    # 3. AGGRESSIVE BUY / SELL PRESSURE
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("3. AGGRESSIVE BUY / SELL PRESSURE")
    print("-" * 70)

    print(
        f"Average aggressive buy volume:  "
        f"{df['aggressive_buy_volume'].mean():,.4f} BTC"
    )

    print(
        f"Average aggressive sell volume: "
        f"{df['aggressive_sell_volume'].mean():,.4f} BTC"
    )

    print(
        f"Average net aggressive volume:   "
        f"{df['net_aggressive_volume'].mean():,.4f} BTC"
    )

    print(
        f"Median net aggressive volume:    "
        f"{df['net_aggressive_volume'].median():,.4f} BTC"
    )

    print(
        f"Average trade imbalance: "
        f"{df['trade_imbalance'].mean():.4f}"
    )

    print(
        f"Median trade imbalance:  "
        f"{df['trade_imbalance'].median():.4f}"
    )

    # ------------------------------------------------------------
    # 4. ORDER BOOK
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("4. ORDER BOOK")
    print("-" * 70)

    print(
        f"Average bid depth: "
        f"{df['bid_depth'].mean():,.4f} BTC"
    )

    print(
        f"Average ask depth: "
        f"{df['ask_depth'].mean():,.4f} BTC"
    )

    print(
        f"Average book imbalance: "
        f"{df['imbalance'].mean():.4f}"
    )

    print(
        f"Median book imbalance:  "
        f"{df['imbalance'].median():.4f}"
    )

    positive_book = (
        df["imbalance"] > 0
    ).mean() * 100

    negative_book = (
        df["imbalance"] < 0
    ).mean() * 100

    print(
        f"Positive book imbalance: "
        f"{positive_book:.2f}%"
    )

    print(
        f"Negative book imbalance: "
        f"{negative_book:.2f}%"
    )

    # ------------------------------------------------------------
    # 5. SPREAD
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("5. SPREAD")
    print("-" * 70)

    print(
        f"Average spread: "
        f"${df['spread'].mean():.6f}"
    )

    print(
        f"Median spread:  "
        f"${df['spread'].median():.6f}"
    )

    print(
        f"Maximum spread: "
        f"${df['spread'].max():.6f}"
    )

    print(
        f"Average spread: "
        f"{df['spread_bps'].mean():.6f} bps"
    )

    # ------------------------------------------------------------
    # 6. TRADE VS BOOK IMBALANCE
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("6. TRADE VS BOOK IMBALANCE")
    print("-" * 70)

    correlation = (
        df["trade_imbalance"]
        .corr(df["imbalance"])
    )

    print(
        f"Correlation: {correlation:.4f}"
    )

    # ------------------------------------------------------------
    # 7. PRESSURE AGREEMENT / DISAGREEMENT
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("7. TRADE PRESSURE + BOOK PRESSURE")
    print("-" * 70)

    strong_trade_threshold = 0.50
    strong_book_threshold = 0.50

    strong_buy = (
        df["trade_imbalance"]
        >= strong_trade_threshold
    )

    strong_sell = (
        df["trade_imbalance"]
        <= -strong_trade_threshold
    )

    strong_bid_book = (
        df["imbalance"]
        >= strong_book_threshold
    )

    strong_ask_book = (
        df["imbalance"]
        <= -strong_book_threshold
    )

    conditions = {
        "Strong buying + strong bid book": (
            strong_buy & strong_bid_book
        ),

        "Strong buying + strong ask book": (
            strong_buy & strong_ask_book
        ),

        "Strong selling + strong bid book": (
            strong_sell & strong_bid_book
        ),

        "Strong selling + strong ask book": (
            strong_sell & strong_ask_book
        ),
    }

    for name, condition in conditions.items():

        count = condition.sum()

        percentage = (
            count / len(df) * 100
        )

        print(
            f"{name}: "
            f"{count:,} windows "
            f"({percentage:.2f}%)"
        )

    # ------------------------------------------------------------
    # 8. STRONGEST BUY PRESSURE
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("8. STRONGEST AGGRESSIVE BUYING")
    print("-" * 70)

    columns = [
        "timestamp",
        "trade_count",
        "total_volume",
        "trade_imbalance",
        "imbalance",
        "vwap",
        "mid_price",
    ]

    strongest_buy = df.nlargest(
        10,
        "trade_imbalance"
    )[columns].copy()

    strongest_buy["time"] = (
        strongest_buy["timestamp"]
        .apply(format_ist)
    )

    print(
        strongest_buy[
            [
                "time",
                "trade_count",
                "total_volume",
                "trade_imbalance",
                "imbalance",
                "vwap",
                "mid_price",
            ]
        ].to_string(index=False)
    )

    # ------------------------------------------------------------
    # 9. STRONGEST SELL PRESSURE
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("9. STRONGEST AGGRESSIVE SELLING")
    print("-" * 70)

    strongest_sell = df.nsmallest(
        10,
        "trade_imbalance"
    )[columns].copy()

    strongest_sell["time"] = (
        strongest_sell["timestamp"]
        .apply(format_ist)
    )

    print(
        strongest_sell[
            [
                "time",
                "trade_count",
                "total_volume",
                "trade_imbalance",
                "imbalance",
                "vwap",
                "mid_price",
            ]
        ].to_string(index=False)
    )

    # ------------------------------------------------------------
    # 10. STRONGEST BID-SIDE BOOK
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("10. STRONGEST BID-SIDE BOOK PRESSURE")
    print("-" * 70)

    strongest_bid = df.nlargest(
        10,
        "imbalance"
    )[columns].copy()

    strongest_bid["time"] = (
        strongest_bid["timestamp"]
        .apply(format_ist)
    )

    print(
        strongest_bid[
            [
                "time",
                "trade_count",
                "total_volume",
                "trade_imbalance",
                "imbalance",
                "vwap",
                "mid_price",
            ]
        ].to_string(index=False)
    )

    # ------------------------------------------------------------
    # 11. STRONGEST ASK-SIDE BOOK
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("11. STRONGEST ASK-SIDE BOOK PRESSURE")
    print("-" * 70)

    strongest_ask = df.nsmallest(
        10,
        "imbalance"
    )[columns].copy()

    strongest_ask["time"] = (
        strongest_ask["timestamp"]
        .apply(format_ist)
    )

    print(
        strongest_ask[
            [
                "time",
                "trade_count",
                "total_volume",
                "trade_imbalance",
                "imbalance",
                "vwap",
                "mid_price",
            ]
        ].to_string(index=False)
    )

    # ------------------------------------------------------------
    # 12. HIGHEST ACTIVITY
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("12. HIGHEST ACTIVITY WINDOWS")
    print("-" * 70)

    highest_activity = df.nlargest(
        10,
        "total_volume"
    )[
        [
            "timestamp",
            "trade_count",
            "total_volume",
            "trade_imbalance",
            "imbalance",
            "vwap",
            "mid_price",
        ]
    ].copy()

    highest_activity["time"] = (
        highest_activity["timestamp"]
        .apply(format_ist)
    )

    print(
        highest_activity[
            [
                "time",
                "trade_count",
                "total_volume",
                "trade_imbalance",
                "imbalance",
                "vwap",
                "mid_price",
            ]
        ].to_string(index=False)
    )

    # ------------------------------------------------------------
    # 13. CORRELATION MATRIX
    # ------------------------------------------------------------

    print()
    print("-" * 70)
    print("13. CORRELATION MATRIX")
    print("-" * 70)

    correlation_columns = [
        "trade_count",
        "total_volume",
        "trade_imbalance",
        "imbalance",
        "spread_bps",
        "bid_depth",
        "ask_depth",
        "mid_price",
    ]

    print(
        df[correlation_columns]
        .corr()
        .round(3)
        .to_string()
    )

    # ------------------------------------------------------------
    # Finish
    # ------------------------------------------------------------

    print()
    print("=" * 70)
    print(" EXPLORATORY ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()