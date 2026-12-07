# Crypto Analytics — dbt

This dbt project transforms cryptocurrency trade and order-book data into analytical models for market microstructure analysis.

It uses DuckDB as its analytical database engine and Parquet files as its data sources.

## Data Flow

```text
Raw Parquet Data
       |
       v
Staging Models
- stg_crypto_trades
- stg_order_book_snapshots
- stg_order_book_levels
       |
       v
Mart Models
- fct_market_microstructure
- fct_order_book_metrics
- fct_order_book_minute
- fct_trade_activity
       |
       v
Analytical Data and Reports
```

## Models

### Staging
The staging models prepare the source trade and order-book data for downstream analysis.

- `stg_crypto_trades`
- `stg_order_book_snapshots`
- `stg_order_book_levels`

### Marts
The mart models provide analytical datasets for market activity and order-book behaviour.

- `fct_market_microstructure`
- `fct_order_book_metrics`
- `fct_order_book_minute`
- `fct_trade_activity`

## Data Quality

The project includes custom SQL tests covering areas such as:

- Duplicate records
- Invalid or non-positive values
- Order-book consistency
- Snapshot and level relationships
- Mid-price and spread calculations
- Imbalance calculations
- Timestamp ordering and data coverage

Additional diagnostic queries are available in the `diagnostics/` directory.

## Running dbt

The project uses a DuckDB profile named `crypto_analytics`.

From the `crypto_analytics` directory, run:

```bash
dbt debug
dbt build
```

The Airflow setup also includes a DAG that runs `dbt build`.

## Configuration

The dbt profile is configured through `profiles.yml`. The project currently uses a local DuckDB database for development.

Configure the Parquet source directory for your own environment before running the models. Avoid committing machine-specific paths or generated DuckDB database files.

## Project Structure

```text
crypto_analytics/
├── models/
│   ├── staging/
│   └── marts/
├── tests/          # Custom SQL data-quality tests
├── diagnostics/    # Data investigation queries
├── analyses/
├── macros/
├── dbt_project.yml
└── README.md
```