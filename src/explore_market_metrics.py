
from pathlib import Path

import pandas as pd
from openpyxl.utils import get_column_letter

# --------------------------------------------------
# 0. Paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "analytics" / "market_metrics.parquet"
OUTPUT_PATH = ROOT / "data" / "analytics" / "inspection_2.xlsx"

df = pd.read_parquet(DATA_PATH)

# Every table we want to see goes in here: {sheet name: DataFrame}
# Sheet names must be 31 characters or fewer
report = {}

# --------------------------------------------------
# 1. Dataset overview
# --------------------------------------------------
 
report["columns"] = pd.DataFrame(
    {
        "column": df.columns,
        "dtype": df.dtypes.astype(str).values,
    }
 )

report["first_rows"] = df.head(20)
report["last_rows"] = df.tail(20)

# --------------------------------------------------
# 2. Time converage
# --------------------------------------------------

df = df.sort_values(["symbol", "timestamp"]).reset_index(drop=True)

# Convert to IST, then drop the timezone label.
# Excel cannot store timezone-aware datetimes.

df["datetime_ist"] = (
    pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

df["gap_seconds"] = df.groupby("symbol")["timestamp"].diff() / 1000

report["rows_per_symbol"] = (
    df.groupby("symbol")
    .size()
    .rename("rows")
    .reset_index()
)

report["gap_stats"] = (
    df["gap_seconds"]
    .describe(percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99])
    .round(3)
    .rename("gap_seconds")
    .rename_axis("stat")
    .reset_index()
)

report["largest_gaps"] = df.nlargest(10, "gap_seconds")[
    ["datetime_ist", "symbol", "gap_seconds"]
]

# --------------------------------------------------
# 3. Data Quality
# --------------------------------------------------

report["missing_values"] = (
    df.isna()
    .sum()
    .rename("missing")
    .rename_axis("column")
    .reset_index()
)


# .T flips the table so each column is a row (easier to read read in Excel)
report["numeric_summary"] = (
    df.select_dtypes(include="number")
    .describe()
    .round(5)
    .T
    .rename_axis("column")
    .reset_index()
)


# --------------------------------------------------
# 4. Basic market behaviour
# -------------------------------------------------

market_columns = [
    "trade_count",
    "total_volume",
    "net_aggressive_volume",
    "trade_imbalance",
    "mid_price",
    "spread",
    "spread_bps",
    "bid_depth",
    "ask_depth",
    "imbalance",
]

market_columns = [c for c in market_columns if c in df.columns]

report["market_behaviour"] = (
    df[market_columns]
    .describe(percentiles=[0.01, 0.05, 0.50, 0.95, 0.99])
    .round(6)
    .T
    .rename_axis("column")
    .reset_index()
)

# -----------------------------------------------------------
# 5. Overview sheet (built last, goes first in the new file)
# -----------------------------------------------------------

overview = pd.DataFrame(
    {
        "metric": [
            "Rows",
            "Columns",
            "Memory (MB)",
            "Start (IST)",
            "End (IST)",
            "Duplicate timestamp/symbol rows",
        ],
        "value": [
            f"{len(df):,}",
            len(df.columns) - 2, # minus the two columns we added above
            round(df.memory_usage(deep=True).sum() / 1024**2, 2),
            str(df["datetime_ist"].min()),
            str(df["datetime_ist"].max()),
            int(df.duplicated(["timestamp", "symbol"]).sum()),
        ],
    }
)

report = {"overview": overview, **report}

# --------------------------------------------------
# 6. Write Everything to Excel
# --------------------------------------------------
with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:

    for sheet_name, table in report.items():

        table.to_excel(writer, sheet_name=sheet_name, index=False)

        sheet = writer.sheets[sheet_name]

        # Freeze the header row so it stays visible while scrolling
        sheet.freeze_panes = "A2"

        # Auto-size each column (capped to nothing gets silly wide)
        for position, column in enumerate(table.columns, start=1):
            longest_value = (
                table[column].astype(str).str.len().max()
                if len(table)
                else 0
            )
            width = max(len(str(column)), longest_value) + 2
            sheet.column_dimensions[get_column_letter(position)].width = min(
                width, 40
            )

print("Inspection complete.")
print("Open:", OUTPUT_PATH)
