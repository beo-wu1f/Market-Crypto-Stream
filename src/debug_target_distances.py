import pandas as pd
import numpy as np


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "analytics" / "market_metrics.parquet"

HORIZONS = [5, 30, 60, 120]


def main():

    df = pd.read_parquet(INPUT_PATH)
    df = df.sort_values("timestamp").reset_index(drop=True)

    print("=" * 70)
    print(" FUTURE TARGET DISTANCE ANALYSIS")
    print("=" * 70)

    timestamps = df["timestamp"].to_numpy()

    for horizon in HORIZONS:

        target = timestamps + horizon * 1000

        # Find the first actual observation at or after
        # the requested future timestamp.
        positions = np.searchsorted(
            timestamps,
            target,
            side="left",
        )

        valid = positions < len(timestamps)

        distances = np.full(
            len(df),
            np.nan,
            dtype=float,
        )

        distances[valid] = (
            timestamps[positions[valid]]
            - target[valid]
        )

        valid_distances = distances[
            ~np.isnan(distances)
        ]

        print("\n" + "-" * 70)
        print(f"{horizon}-SECOND HORIZON")
        print("-" * 70)

        print(
            f"Targets found: "
            f"{len(valid_distances):,}"
        )

        print(
            f"Targets missing: "
            f"{len(df) - len(valid_distances):,}"
        )

        if len(valid_distances) == 0:
            continue

        print(
            f"Minimum delay: "
            f"{valid_distances.min():.0f} ms"
        )

        print(
            f"Median delay: "
            f"{np.median(valid_distances):.0f} ms"
        )

        print(
            f"Mean delay: "
            f"{valid_distances.mean():.0f} ms"
        )

        print(
            f"95th percentile: "
            f"{np.percentile(valid_distances, 95):.0f} ms"
        )

        print(
            f"99th percentile: "
            f"{np.percentile(valid_distances, 99):.0f} ms"
        )

        print(
            f"Maximum delay: "
            f"{valid_distances.max():.0f} ms"
        )

        for tolerance in [1000, 3000, 5000, 7500, 10000]:

            available = (
                valid_distances <= tolerance
            ).sum()

            percentage = (
                available / len(df) * 100
            )

            print(
                f"Within {tolerance:>5} ms: "
                f"{available:>5,} "
                f"({percentage:6.2f}%)"
            )


if __name__ == "__main__":
    main()