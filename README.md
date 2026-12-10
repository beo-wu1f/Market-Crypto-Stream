# Market-Crypto-Stream

A real-time cryptocurrency data engineering pipeline built around Binance market streams, Apache Kafka, Python, and a modern analytical stack.

**Market-Crypto-Stream** captures live `BTCUSDT` trade and order-book events, streams them through Kafka, reconstructs and persists market data, and transforms the collected data into analytical datasets using Parquet, DuckDB, and dbt.

The project brings together real-time ingestion, event streaming, data persistence, analytical engineering, automated data-quality testing, orchestration, visualization, and cloud storage in one end-to-end portfolio project.

---

## Project at a Glance

| Area | Implementation |
| :--- | :--- |
| **Market data source** | Binance WebSocket API |
| **Streaming platform** | Apache Kafka |
| **Ingestion and processing** | Python |
| **Operational storage** | SQLite |
| **Analytical storage** | Parquet |
| **Query engine** | DuckDB |
| **Transformation framework** | dbt |
| **Orchestration** | Apache Airflow |
| **Data visualization** | Power BI, Matplotlib |
| **Cloud storage** | AWS S3 |
| **Cloud integration** | Boto3, IAM role assumption |

---

## Architecture

```text
                 BINANCE MARKET STREAMS
                  Trades and Order Book
                           |
                           v
                   PYTHON PRODUCERS
                  Event normalization
                           |
                           v
                     APACHE KAFKA
                  -------------------
                   crypto-trades
                   crypto-orderbook
                  -------------------
                           |
                           v
                   PYTHON CONSUMERS
                  -------------------
                   Trade persistence
                   Order-book reconstruction
                   Analytics processing
                  -------------------
                           |
                           v
                        SQLITE
                  -------------------
                   Crypto trades
                   Order-book snapshots
                   Order-book levels
                  -------------------
                           |
                           v
                    PARQUET EXPORTS
                           |
                           v
                     DUCKDB
                  Analytical queries
                           |
                           v
                       dbt
                  -------------------
                   Staging models
                   Mart models
                   SQL data-quality tests
                  -------------------
                           |
                           v
                  ANALYTICS AND REPORTS
                  -------------------
                   Power BI
                   Matplotlib
                   Coverage reports
                  -------------------
                           |
                           v
                    AWS S3 STORAGE
```

Apache Airflow orchestrates the analytical workflows.

## System Walkthrough

### 1. Real-Time Market Data Ingestion
Python producers connect to Binance WebSocket streams and continuously receive market events.

Incoming trade and order-book messages are normalized into structured events and serialized as JSON before being published to Kafka.

### 2. Event Streaming with Apache Kafka
Kafka acts as the central event broker, separating ingestion from downstream processing.

The project uses two topics:
- `crypto-trades` — individual trade events.
- `crypto-orderbook` — order-book depth updates.

![kafa powershell screenshot](images/kafka-live-stream.png)

Independent consumers can subscribe to these streams and perform different processing tasks without coupling the producers to individual applications.

### 3. Order-Book Reconstruction
A dedicated Python component maintains an in-memory order book using Binance snapshots and incremental depth updates.

It handles snapshot synchronization, update sequencing, gap detection, and resynchronization.

The reconstructed order book is used to calculate and persist:
- Best bid and ask prices
- Mid-price and bid-ask spread
- Bid and ask depth
- Order-book imbalance
- Individual order-book price levels

### 4. Data Persistence and Parquet Exports
SQLite stores the collected trades, order-book snapshots, and order-book levels.

The data is exported into Parquet files for analytical processing. Validation scripts check data integrity before the files are used downstream.

### 5. Analytical Engineering with DuckDB and dbt
DuckDB provides the analytical query layer over the exported datasets.

The dbt project organizes transformations into staging views and analytical mart tables.

Custom SQL data-quality tests validate market data consistency, calculations, timestamps, order-book integrity, and analytical relationships.

**Current dbt build results:**
- 7 models
- 73 data-quality tests
- 80 successful build operations
- 0 errors and 0 warnings in the recorded successful build

### 6. Workflow Orchestration with Apache Airflow
Apache Airflow provides two manually triggered workflows:
- `crypto_analytics_dbt` — executes the dbt analytical build.
- `crypto_coverage_report` — generates data-coverage reports.

The local orchestration environment uses Docker Compose.

![dags creenshot](images/airflow-dags.png)

### 7. Cloud Storage with AWS
The project extends the local data pipeline with an AWS S3 storage integration implemented using Python and Boto3.

The cloud workflow demonstrates how locally generated analytical datasets can be uploaded to private cloud storage and verified programmatically.

**Implemented capabilities:**
- S3 bucket configured with public access blocked.
- Server-side encryption using SSE-S3.
- Dedicated IAM user, policy, and role for controlled access.
- IAM role assumption using AWS STS.
- Boto3-based uploads and object verification.
- Storage inventory reporting across S3 prefixes.

The bucket organizes objects under four prefixes:
- `raw/`
- `processed/`
- `analytics/`
- `reports/`

The implementation uses role-based access rather than embedding AWS credentials in application code.

This is a working cloud integration, while larger production infrastructure such as managed Kafka, container orchestration, and cloud data warehouses remains outside the deployed scope.

![aws s3 screenshot](images/aws-s3-upload.png)

## Analytical Visualizations
The project includes visual analysis of the collected `BTCUSDT` market data:
- Mid-price movement over the longest continuous observation interval
- Trade activity and volume
- Trade volume versus price movement
- Trade pressure versus order-book pressure
- Aggressive trade imbalance
- Order-book imbalance

The generated analytical figures are available in the `images/` directory.

![power bi screenshot](images/power-bi-dashboard.png)

---

## Machine Learning Experiments
The repository also includes exploratory machine-learning work using `scikit-learn`.

These experiments include:
- Market direction prediction
- Return prediction
- ML dataset construction
- Target analysis and validation

These are exploratory components rather than the central focus of the streaming pipeline.

---

## Repository Structure

```text
Market-Crypto-Stream/
│
├── airflow/                  # Airflow DAGs and Docker setup
├── cloud/                    # AWS S3 and Boto3 integration
├── crypto_analytics/         # dbt models, tests and utilities
├── docs/                     # Architecture and implementation docs
├── images/                   # Screenshots and analytical figures
├── reports/                  # Data coverage and test reports
├── scripts/                  # Parquet export and validation
├── src/                      # Producers, consumers and processing
│
├── docker-compose.yml        # Local Kafka infrastructure
├── requirements.txt          # Python dependencies
├── .gitignore
└── README.md
```

## Documentation
Further technical details are available in the `docs/` directory:
- Cloud Architecture
- AWS Implementation
- Deployment Guide
- Machine Learning Findings

The dbt project also has its own `README`.

---

## Technology Stack
- **Languages and processing:** Python, SQL, pandas, NumPy
- **Streaming and infrastructure:** Binance WebSocket API, Apache Kafka, Docker Compose
- **Storage and analytics:** SQLite, Parquet, DuckDB
- **Transformation and orchestration:** dbt, Apache Airflow
- **Visualization and machine learning:** Power BI, Matplotlib, scikit-learn
- **Cloud:** AWS S3, IAM, Boto3

---

## Project Scope
**Market-Crypto-Stream** is a practical data engineering and portfolio project built around real cryptocurrency market data.

It demonstrates the integration of streaming ingestion, event-driven processing, order-book reconstruction, analytical storage, SQL transformations, data-quality validation, workflow orchestration, visualization, and cloud storage.

The Kafka and Airflow configurations are designed for local development and demonstration. They are not intended to represent a production-scale deployment.

Local databases, generated datasets, credentials, and environment files are excluded from version control.
