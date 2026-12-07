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

    df = pd.read_parquet(INPUT_PATH)
    df = df.sort_values("timestamp").reset_index(drop=True)

    df["gap_ms"] = df["timestamp"].diff()

    large_gaps = df[df["gap_ms"] > 10_000].copy()

    print("=" * 70)
    print(" MARKET METRICS — TIMESTAMP GAP INVESTIGATION")
    print("=" * 70)
    print()

    print(f"Total rows: {len(df):,}")
    print(f"Gaps > 10 seconds: {len(large_gaps):,}")
    print()

    if large_gaps.empty:
        print("No gaps greater than 10 seconds.")
        return

    print("-" * 70)
    print("LARGE GAPS")
    print("-" * 70)
    print()

    for index, row in large_gaps.iterrows():

        previous_timestamp = df.loc[index - 1, "timestamp"]

        gap_seconds = row["gap_ms"] / 1000

        print(
            f"Gap: {gap_seconds:,.1f} seconds "
            f"({gap_seconds / 60:.2f} minutes)"
        )

        print(
            f"Before: {format_ist(previous_timestamp)}"
        )

        print(
            f"After:  {format_ist(row['timestamp'])}"
        )

        print(
            f"Rows affected by gap: "
            f"{index:,}"
        )

        print()

    print("=" * 70)
    print(" GAP INVESTIGATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()