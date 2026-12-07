
from pathlib import Path
import argparse
import sys

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQLITE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "parquet"

TABLES = [
    "crypto_trades",
    "order_book_snapshots",
    "order_book_levels",
]


def sql_string(value: str) -> str:
    """Safely quote a string as a SQL literal."""
    return "'" + value.replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser(
        description="Export the raw SQLite tables to Parquet."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing Parquet exports after validation.",
    )
    args = parser.parse_args()

    if not SQLITE_PATH.is_file():
        sys.exit(f"SQLite database not found: {SQLITE_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        table: OUTPUT_DIR / f"{table}.parquet"
        for table in TABLES
    }

    existing = [
        str(path) for path in targets.values() if path.exists()
    ]

    if existing and not args.overwrite:
        sys.exit(
            "Export files already exist. Nothing was overwritten.\n"
            "Use --overwrite if you intentionally want to replace them:\n"
            + "\n".join(existing)
        )

    # Temporary files are promoted to final filenames only
    # after all three exports pass row-count validation.
    temporary = {
        table: OUTPUT_DIR / f"{table}.parquet.tmp"
        for table in TABLES
    }

    for path in temporary.values():
        if path.exists():
            path.unlink()

    con = duckdb.connect(":memory:")

    try:
        print("Loading DuckDB SQLite extension...")
        con.execute("INSTALL sqlite")
        con.execute("LOAD sqlite")

        db_path = sql_string(str(SQLITE_PATH.resolve()))
        con.execute(
            f"ATTACH {db_path} AS source_db (TYPE sqlite)"
        )

        expected_counts = {}

        for table in TABLES:
            result = con.execute(
                f"SELECT COUNT(*) FROM source_db.main.{table}"
            ).fetchone()

            expected_counts[table] = result[0]

        print("\nSource database:")
        print(SQLITE_PATH)

        for table in TABLES:
            print(f"  {table}: {expected_counts[table]:,} rows")

        print("\nExporting tables...")

        for table in TABLES:
            destination = sql_string(str(temporary[table].resolve()))

            print(f"\nExporting {table}...")

            con.execute(
                f"""
                COPY (
                    SELECT *
                    FROM source_db.main.{table}
                )
                TO {destination}
                (FORMAT PARQUET, COMPRESSION ZSTD)
                """
            )

            exported_count = con.execute(
                f"SELECT COUNT(*) FROM read_parquet("
                f"{destination})"
            ).fetchone()[0]

            expected_count = expected_counts[table]

            print(f"  SQLite rows: {expected_count:,}")
            print(f"  Parquet rows: {exported_count:,}")

            if exported_count != expected_count:
                raise RuntimeError(
                    f"Row-count mismatch for {table}: "
                    f"SQLite={expected_count:,}, "
                    f"Parquet={exported_count:,}"
                )

            size_mb = temporary[table].stat().st_size / (1024 ** 2)
            print(f"  Temporary file size: {size_mb:,.2f} MB")
            print("  Row-count validation passed.")

        # Publish the completed exports only after all validations pass.
        for table in TABLES:
            temporary[table].replace(targets[table])

        print("\nAll exports completed successfully!")

        for table in TABLES:
            print(f"  {targets[table]}")

    finally:
        con.close()

        # Clean up unfinished temporary exports.
        for path in temporary.values():
            if path.exists():
                path.unlink()


if __name__ == "__main__":
    main()
