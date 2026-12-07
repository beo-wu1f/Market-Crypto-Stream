# Market-Crypto-Stream

A real-time cryptocurrency data engineering project built around Binance market streams, Apache Kafka, Python, SQLite, Parquet, DuckDB, dbt, and Apache Airflow.

The project captures live trade and order-book events, processes and persists them, and builds analytical datasets for market microstructure exploration.

## Architecture

```text
Binance WebSocket Streams
        |
        v
Python Producers
- Trade events
- Order-book events
        |
        v
Apache Kafka
- crypto-trades
- Order-book event topic
        |
        v
Python Consumers
- Trade persistence
- Order-book reconstruction
- Analytics processing
        |
        v
SQLite
- Trades
- Order-book snapshots
- Order-book levels
        |
        v
Parquet Data Exports
        |
        v
DuckDB Analytics
        |
        v
dbt Models and Data Quality Tests
        |
        v
Reports, Visualizations, and Power BI
```

## Main Components

### Real-Time Ingestion
Python WebSocket producers connect to Binance market streams, normalize incoming events, and publish them to Kafka.

### Event Streaming
Kafka separates ingestion from downstream processing, allowing multiple consumers to work independently with the same event streams.

### Persistence and Order-Book Processing
Python consumers persist trade and order-book data into SQLite. The order-book processing components maintain a reconstructed book, handle synchronization, and store snapshots and levels.

### Analytical Data Pipeline
Data is exported from SQLite to Parquet. DuckDB is used to calculate trade activity, order-book metrics, and combined market metrics.

### dbt Analytics
The dbt project contains staging and mart models, along with custom SQL data-quality tests for market data consistency and order-book integrity.

### Orchestration
Apache Airflow provides DAGs for running the dbt build and generating data-coverage reports.

### Cloud Integration
The project includes an AWS S3 integration using Boto3 and an IAM role-based access workflow. The implemented cloud showcase uses S3 for storing analytical data.

## Technology Stack

- Python
- Binance WebSocket API
- Apache Kafka
- Docker Compose
- SQLite
- Parquet
- DuckDB
- dbt
- Apache Airflow
- pandas and NumPy
- Matplotlib
- scikit-learn
- Power BI
- AWS S3 and Boto3

## Repository Structure

```text
Market-Crypto-Stream/
├── airflow/              # Airflow DAGs and local orchestration setup
├── cloud/                # AWS S3 integration
├── crypto_analytics/     # dbt models, tests, and analytics utilities
├── docs/                 # Architecture and deployment documentation
├── images/               # Analytical visualizations
├── reports/              # Data coverage reports
├── scripts/              # Parquet export and validation utilities
├── src/                  # Producers, consumers, and analysis code
├── docker-compose.yml    # Local Kafka setup
└── requirements.txt      # Python dependencies
```

> Local databases, generated datasets, credentials, and environment files are excluded from version control.

## Analytical Visualizations

The project includes visual analysis of:

- BTCUSDT mid-price movement
- Trade activity and volume
- Trade pressure versus order-book pressure
- Aggressive trade imbalance
- Order-book imbalance

See the `images/` directory for the generated figures.

## Cloud Showcase

The AWS implementation demonstrates:

- S3 storage for analytical datasets
- Private bucket configuration
- Server-side encryption
- IAM permissions and role assumption
- Boto3-based upload and verification
- Storage inventory generation

The repository documents the implemented AWS resources and distinguishes them from production architecture proposals.

## Documentation

Additional documentation is available in `docs/`:

- Cloud architecture
- AWS implementation
- Deployment guide
- Machine-learning findings

## Project Scope

This repository is a learning and portfolio project focused on practical data engineering: streaming ingestion, event processing, persistence, analytical transformations, data-quality validation, orchestration, and cloud storage.

The local Kafka and Airflow configurations are intended for demonstration and development, not production deployment.