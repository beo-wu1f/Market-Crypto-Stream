import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"
OUTPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "round_trip_results.parquet"

# Holding periods to test.
# 0 seconds is included deliberately so we can see the exact
# cost of crossing the spread.
HORIZONS_SECONDS = list(range(0, 121, 5))


def format_ist(timestamp_ms):
    return pd.to_datetime(
        timestamp_ms,
        unit="ms",
        utc=True,
    ).tz_convert("Asia/Kolkata").strftime(
        "%Y-%m-%d %I:%M:%S %p IST"
    )


def simulate_round_trips(df):

    results = []

    timestamps = df["timestamp"].to_numpy()

    for horizon in HORIZONS_SECONDS:

        # --------------------------------------------------------
        # N = 0
        # --------------------------------------------------------
        #
        # Buy at ask and immediately sell at bid.
        # This should equal exactly -spread.
        #
        if horizon == 0:

            pnl = (
                df["best_bid"]
                - df["best_ask"]
            )

            valid = pnl.notna()

            results.append({
                "horizon_seconds": horizon,
                "observations": valid.sum(),
                "average_pnl": pnl.mean(),
                "median_pnl": pnl.median(),
                "std_pnl": pnl.std(),
                "min_pnl": pnl.min(),
                "max_pnl": pnl.max(),
                "pnl_q05": pnl.quantile(0.05),
                "pnl_q95": pnl.quantile(0.95),
            })

            continue

        # --------------------------------------------------------
        # Future timestamp
        # --------------------------------------------------------

        future = df[
            [
                "timestamp",
                "best_bid",
            ]
        ].copy()

        future = future.rename(
            columns={
                "timestamp": "future_timestamp",
                "best_bid": "future_bid",
            }
        )

        df_current = df[
            [
                "timestamp",
                "best_ask",
            ]
        ].copy()

        df_current["target_timestamp"] = (
            df_current["timestamp"]
            + horizon * 1000
        )

        # --------------------------------------------------------
        # Find the first available order-book observation
        # at or after the requested future time.
        #
        # This is better than using row shifts because our dataset
        # contains gaps.
        # --------------------------------------------------------

        matched = pd.merge_asof(
            df_current.sort_values("target_timestamp"),
            future.sort_values("future_timestamp"),
            left_on="target_timestamp",
            right_on="future_timestamp",
            direction="forward",
            tolerance=3000,
        )

        # Remove observations where no sufficiently close
        # future observation exists.
        matched = matched.dropna(
            subset=["future_bid"]
        )

        # --------------------------------------------------------
        # Round-trip P&L
        # --------------------------------------------------------

        matched["pnl"] = (
            matched["future_bid"]
            - matched["best_ask"]
        )

        pnl = matched["pnl"]

        results.append({
            "horizon_seconds": horizon,
            "observations": len(pnl),
            "average_pnl": pnl.mean(),
            "median_pnl": pnl.median(),
            "std_pnl": pnl.std(),
            "min_pnl": pnl.min(),
            "max_pnl": pnl.max(),
            "pnl_q05": pnl.quantile(0.05),
            "pnl_q95": pnl.quantile(0.95),
        })

    return pd.DataFrame(results)


def main():

    print("=" * 70)
    print(" ROUND-TRIP MARKET SIMULATOR")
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

    print(f"Input rows: {len(df):,}")
    print(
        f"Start: {format_ist(df['timestamp'].iloc[0])}"
    )
    print(
        f"End:   {format_ist(df['timestamp'].iloc[-1])}"
    )
    print()

    # ------------------------------------------------------------
    # Simulate
    # ------------------------------------------------------------

    print("Running round-trip simulations...")
    print()

    results = simulate_round_trips(df)

    # ------------------------------------------------------------
    # Display results
    # ------------------------------------------------------------

    print(
        results.to_string(
            index=False,
            float_format=lambda x: f"{x:,.6f}"
        )
    )

    print()

    # ------------------------------------------------------------
    # Verify N = 0
    # ------------------------------------------------------------

    zero_horizon = results[
        results["horizon_seconds"] == 0
    ].iloc[0]

    expected_zero_pnl = -df["spread"].mean()

    print("-" * 70)
    print("N = 0 VERIFICATION")
    print("-" * 70)

    print(
        f"Average simulated P&L: "
        f"${zero_horizon['average_pnl']:.6f}"
    )

    print(
        f"Expected -average spread: "
        f"${expected_zero_pnl:.6f}"
    )

    difference = (
        zero_horizon["average_pnl"]
        - expected_zero_pnl
    )

    print(
        f"Difference: ${difference:.12f}"
    )

    if abs(difference) < 1e-10:
        print("PASS — N=0 equals exactly -spread.")
    else:
        print("WARNING — N=0 does not match -spread.")

    print()

    # ------------------------------------------------------------
    # Save
    # ------------------------------------------------------------

    results.to_parquet(
        OUTPUT_PATH,
        index=False,
    )

    print(
        f"Saved results to: {OUTPUT_PATH}"
    )

    # ------------------------------------------------------------
    # Plot
    # ------------------------------------------------------------

    horizons = results["horizon_seconds"]

    mean = results["average_pnl"]
    std = results["std_pnl"]

    q05 = results["pnl_q05"]
    q95 = results["pnl_q95"]

    plt.figure(figsize=(11, 6))

    plt.plot(
        horizons,
        mean,
        marker="o",
        label="Average P&L",
    )

    # Standard-deviation envelope
    plt.fill_between(
        horizons,
        mean - std,
        mean + std,
        alpha=0.20,
        label="±1 standard deviation",
    )

    # 5th–95th percentile envelope
    plt.plot(
        horizons,
        q05,
        linestyle="--",
        alpha=0.7,
        label="5th percentile",
    )

    plt.plot(
        horizons,
        q95,
        linestyle="--",
        alpha=0.7,
        label="95th percentile",
    )

    plt.axhline(
        0,
        linestyle=":",
        linewidth=1,
    )

    plt.xlabel("Holding period (seconds)")
    plt.ylabel("Round-trip P&L ($ per BTC)")
    plt.title(
        "Round-Trip Execution Cost vs Holding Period"
    )

    plt.legend()
    plt.grid(True, alpha=0.25)
    plt.tight_layout()

    plt.show()


if __name__ == "__main__":
    main()