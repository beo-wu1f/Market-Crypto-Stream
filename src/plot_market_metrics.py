import pandas as pd
import matplotlib.pyplot as plt


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"


def load_data():

    df = pd.read_parquet(INPUT_PATH)

    df = (
        df
        .sort_values("timestamp")
        .reset_index(drop=True)
    )

    df["datetime"] = (
        pd.to_datetime(
            df["timestamp"],
            unit="ms",
            utc=True,
        )
        .dt.tz_convert("Asia/Kolkata")
    )

    df["trade_imbalance"] = (
        (
            df["aggressive_buy_volume"]
            - df["aggressive_sell_volume"]
        )
        / df["total_volume"]
    )

    return df


# ==============================================================
# 1. MID-PRICE
# ==============================================================

def plot_price(df):

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["mid_price"],
        linewidth=1,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("BTC mid-price ($)")
    plt.title("BTCUSDT Mid-Price Over Time")

    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()


# ==============================================================
# 2. TRADING ACTIVITY
# ==============================================================

def plot_activity(df):

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["trade_count"],
        linewidth=1,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("Trades per 5-second window")
    plt.title("BTCUSDT Trading Activity")

    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["total_volume"],
        linewidth=1,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("BTC volume per 5-second window")
    plt.title("BTCUSDT Trading Volume")

    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()


# ==============================================================
# 3. TRADE IMBALANCE VS BOOK IMBALANCE
# ==============================================================

def plot_pressure_relationship(df):

    plt.figure(figsize=(8, 7))

    plt.scatter(
        df["trade_imbalance"],
        df["imbalance"],
        alpha=0.35,
        s=12,
    )

    plt.axhline(
        0,
        linestyle="--",
        linewidth=1,
    )

    plt.axvline(
        0,
        linestyle="--",
        linewidth=1,
    )

    plt.xlabel("Trade imbalance")
    plt.ylabel("Order-book imbalance")
    plt.title(
        "Trade Pressure vs Order-Book Pressure"
    )

    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()


# ==============================================================
# 4. PRESSURE THROUGH TIME
# ==============================================================

def plot_pressure_over_time(df):

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["trade_imbalance"],
        linewidth=0.8,
        label="Trade imbalance",
    )

    plt.axhline(
        0,
        linestyle="--",
        linewidth=1,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("Trade imbalance")
    plt.title("Aggressive Trade Pressure Over Time")

    plt.legend()
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["imbalance"],
        linewidth=0.8,
        label="Book imbalance",
    )

    plt.axhline(
        0,
        linestyle="--",
        linewidth=1,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("Order-book imbalance")
    plt.title("Order-Book Pressure Over Time")

    plt.legend()
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()


# ==============================================================
# 5. SPREAD
# ==============================================================

def plot_spread(df):

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["datetime"],
        df["spread"],
        linewidth=0.8,
    )

    plt.xlabel("Time (IST)")
    plt.ylabel("Spread ($)")
    plt.title("BTCUSDT Bid-Ask Spread Over Time")

    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.show()


# ==============================================================
# MAIN
# ==============================================================

def main():

    print("=" * 70)
    print(" MARKET METRICS — CHART SUITE")
    print("=" * 70)
    print()

    df = load_data()

    print(f"Loaded {len(df):,} observations.")
    print()
    print("Opening charts...")
    print()

    plot_price(df)

    plot_activity(df)

    plot_pressure_relationship(df)

    plot_pressure_over_time(df)

    plot_spread(df)

    print()
    print("=" * 70)
    print(" CHARTING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()