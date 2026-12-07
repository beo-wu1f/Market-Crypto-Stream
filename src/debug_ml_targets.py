import pandas as pd


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PATH = PROJECT_ROOT / "data" / "analytics" / "ml_dataset.parquet"

HORIZONS = [5, 30, 60, 120]


def main():

    df = pd.read_parquet(PATH)

    print("=" * 70)
    print(" ML TARGET DIAGNOSTIC")
    print("=" * 70)

    print(f"\nRows: {len(df):,}")

    print("\nTarget availability:")

    for horizon in HORIZONS:

        column = f"future_return_{horizon}s"

        available = df[column].notna().sum()
        missing = df[column].isna().sum()

        print(
            f"{horizon:>3} sec: "
            f"{available:,} available | "
            f"{missing:,} missing"
        )

    # ---------------------------------------------------------
    # Check target timestamps indirectly
    # ---------------------------------------------------------

    print("\n" + "-" * 70)
    print(" LAST AVAILABLE TARGETS")
    print("-" * 70)

    for horizon in HORIZONS:

        column = f"future_mid_price_{horizon}s"

        valid = df[df[column].notna()]

        if valid.empty:
            print(f"\n{horizon}s: NO TARGETS")
            continue

        print(f"\n{horizon}s:")

        print(
            valid[
                [
                    "timestamp",
                    "mid_price",
                    column,
                ]
            ].tail(5).to_string(index=False)
        )

    # ---------------------------------------------------------
    # Check missing regions
    # ---------------------------------------------------------

    print("\n" + "-" * 70)
    print(" MISSING TARGET RANGES")
    print("-" * 70)

    for horizon in HORIZONS:

        column = f"future_return_{horizon}s"

        missing = df[df[column].isna()]

        if missing.empty:
            print(f"\n{horizon}s: none")
            continue

        print(f"\n{horizon}s missing rows: {len(missing):,}")

        print(
            "First missing timestamp:",
            pd.to_datetime(
                missing["timestamp"],
                unit="ms",
                utc=True
            )
            .dt.tz_convert("Asia/Kolkata")
            .iloc[0]
        )

        print(
            "Last missing timestamp:",
            pd.to_datetime(
                missing["timestamp"],
                unit="ms",
                utc=True
            )
            .dt.tz_convert("Asia/Kolkata")
            .iloc[-1]
        )


if __name__ == "__main__":
    main()