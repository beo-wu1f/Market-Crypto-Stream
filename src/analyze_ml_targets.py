
import pandas as pd

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "ml_dataset.parquet"

HORIZONS_SECONDS = [5, 30, 60, 120]

# Define a near-zero return as less than 1 basis point
# in either direction.
NEAR_ZERO_BPS = 1.0
NEAR_ZERO_RETURN = NEAR_ZERO_BPS / 10_000


def analyze_target(df, horizon):
    column = f"future_return_{horizon}s"

    target = df[column].dropna()

    if target.empty:
        print(f"\n{horizon}-second horizon: No valid targets")
        return

    # Convert decimal returns into basis points.
    bps = target * 10_000

    print("\n" + "=" * 70)
    print(f" FUTURE RETURN TARGET: {horizon} SECONDS")
    print("=" * 70)

    print(f"Observations: {len(target):,}")

    # ---------------------------------------------------------
    # 1. Central tendency
    # ---------------------------------------------------------

    print("\n--- CENTRAL TENDENCY ---")

    print(f"Mean return:   {target.mean() * 100:.6f}%")
    print(f"Median return: {target.median() * 100:.6f}%")

    # ---------------------------------------------------------
    # 2. Volatility
    # ---------------------------------------------------------

    print("\n--- VOLATILITY ---")

    print(f"Standard deviation: {bps.std():.4f} bps")

    # ---------------------------------------------------------
    # 3. Return distribution
    # ---------------------------------------------------------

    print("\n--- RETURN DISTRIBUTION ---")

    percentiles = [0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99]

    for percentile in percentiles:
        value = bps.quantile(percentile)

        print(
            f"{percentile * 100:>5.1f}th percentile: "
            f"{value:>10.4f} bps"
        )

    print(f"Minimum: {bps.min():.4f} bps")
    print(f"Maximum: {bps.max():.4f} bps")

    # ---------------------------------------------------------
    # 4. Direction of movement
    # ---------------------------------------------------------

    print("\n--- DIRECTION ---")

    positive = (target > 0).sum()
    negative = (target < 0).sum()
    zero = (target == 0).sum()
    total = len(target)

    print(
        f"Positive:     {positive:,} "
        f"({positive / total * 100:.2f}%)"
    )

    print(
        f"Negative:     {negative:,} "
        f"({negative / total * 100:.2f}%)"
    )

    print(
        f"Exactly zero: {zero:,} "
        f"({zero / total * 100:.2f}%)"
    )

    # ---------------------------------------------------------
    # 5. Near-zero movements
    # ---------------------------------------------------------

    print("\n--- NEAR-ZERO MOVEMENTS ---")

    near_zero = (target.abs() < NEAR_ZERO_RETURN).sum()

    print(
        f"Within +/- {NEAR_ZERO_BPS:.1f} bps: "
        f"{near_zero:,} "
        f"({near_zero / total * 100:.2f}%)"
    )

    # ---------------------------------------------------------
    # 6. Absolute movement
    # ---------------------------------------------------------

    print("\n--- ABSOLUTE MOVEMENT ---")

    absolute_returns = bps.abs()

    for percentile in [0.50, 0.75, 0.90, 0.95, 0.99]:
        value = absolute_returns.quantile(percentile)

        print(
            f"{percentile * 100:>5.1f}th percentile "
            f"of |return|: {value:.4f} bps"
        )


def main():
    print("=" * 70)
    print(" CRYPTO ML TARGET ANALYSIS")
    print("=" * 70)

    df = pd.read_parquet(INPUT_PATH)

    print(f"\nDataset rows: {len(df):,}")

    print("\nTarget availability:")

    for horizon in HORIZONS_SECONDS:
        column = f"future_return_{horizon}s"

        available = df[column].notna().sum()
        missing = df[column].isna().sum()

        print(
            f"{horizon:>3} sec: "
            f"{available:,} available | "
            f"{missing:,} missing"
        )

    for horizon in HORIZONS_SECONDS:
        analyze_target(df, horizon)

    print("\n" + "=" * 70)
    print(" TARGET ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
