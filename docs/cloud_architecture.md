# Market-Crypto-Stream — Cloud Architecture

## 1. Project Overview

Market-Crypto-Stream is a real-time cryptocurrency market data engineering project designed to ingest, process, store, and analyze market events.

The system uses Binance WebSocket streams to capture cryptocurrency trade events and order book updates. Apache Kafka acts as the event streaming layer, while Python consumers process and persist incoming data.

The project also incorporates analytical processing using DuckDB and dbt, with Power BI providing the visualization layer.

Amazon Web Services (AWS) is used to demonstrate cloud storage, identity management, access control, and programmatic cloud integration.

## 2. High-Level Architecture

The architecture consists of the following major layers:

### Data Source Layer

**Binance WebSocket API**

- Provides real-time cryptocurrency trade events.
- Provides order book depth updates.
- Supplies market data for configured trading pairs.

### Ingestion and Streaming Layer

**Python Producers**

- Establish WebSocket connections.
- Receive incoming market events.
- Normalize incoming messages into a consistent event structure.
- Serialize events into JSON.
- Publish events to Kafka topics.

**Apache Kafka**

- Acts as the central event broker.
- Separates data producers from downstream consumers.
- Supports independent processing of trade and order book events.

### Data Storage Layer

**SQLite**

- Stores persisted cryptocurrency trade events.
- Stores order book snapshots and individual order book levels.

**Parquet**

- Provides columnar storage for exported datasets.
- Supports efficient analytical workloads.

**Amazon S3**

- Provides cloud-based object storage.
- Stores raw and processed Parquet datasets.
- Stores analytical metadata and generated reports.

### Analytics Layer

**DuckDB**

- Queries Parquet datasets.
- Supports analytical transformations.

**dbt**

- Organizes SQL transformations into reusable models.
- Performs data quality tests.
- Produces analytical datasets.

### Visualization Layer

**Power BI**

- Connects analytical outputs to interactive reports.
- Presents cryptocurrency market activity and order book metrics.

## 3. AWS Cloud Storage Architecture

The project uses an Amazon S3 bucket in the Singapore region (`ap-southeast-2`).

The bucket is organized into four logical prefixes:

| Prefix | Purpose |
|---|---|
| `raw/` | Original exported Parquet datasets |
| `processed/` | Processed or copied datasets |
| `analytics/` | Analytical metadata and supporting files |
| `reports/` | Generated inventory and monitoring reports |

### Current S3 Datasets

The following Parquet datasets have been uploaded:

- `crypto_trades.parquet`
- `order_book_levels.parquet`
- `order_book_snapshots.parquet`

The `processed/` prefix also contains a verified copy of `order_book_snapshots.parquet`.

## 4. Identity and Access Management

AWS IAM provides controlled access to the S3 bucket.

Two IAM components are used:

**MarketCryptoAnalyticsPolicy**

A custom IAM policy defining the permitted S3 operations and resources.

**MarketCryptoAnalyticsRole**

An IAM role assumed by the local development environment to obtain temporary AWS credentials.

The local IAM user is configured with permission to assume this role.

The Python application uses Boto3 and the AWS CLI profile configuration to obtain temporary credentials through AWS Security Token Service (STS).

AWS credentials are not hardcoded into the Python application.

## 5. Python and Boto3 Integration

The project contains a Python module:

`cloud/s3_client.py`

This module provides reusable functions for interacting with Amazon S3.

Implemented capabilities include:

- Creating an authenticated S3 client.
- Listing objects in the analytics prefix.
- Uploading individual files.
- Uploading multiple datasets using a configurable dataset list.
- Verifying S3 objects through metadata requests.
- Generating a cloud storage inventory report.

The inventory report records:

- Object counts by prefix.
- Storage consumption by prefix.
- Individual object names.
- Object sizes.
- Last-modified timestamps.

The generated JSON report is stored locally and uploaded to the S3 `reports/` prefix.

## 6. Security Considerations

The current implementation follows several security practices:

- S3 Block Public Access is enabled.
- Server-side encryption uses Amazon S3 managed encryption keys (SSE-S3).
- IAM permissions are scoped to specific bucket prefixes and operations.
- Temporary role credentials are used for Python authentication.
- AWS access keys are kept outside application source code.
- The IAM role does not have permission to delete S3 objects.

## 7. Current Implementation vs. Proposed Production Architecture

The current project demonstrates cloud integration without deploying expensive managed infrastructure.

| Component | Current implementation | Potential AWS production equivalent |
|---|---|---|
| Event streaming | Apache Kafka | Amazon MSK |
| Container workloads | Docker | Amazon ECS |
| Object storage | Amazon S3 | Amazon S3 |
| Analytical warehouse | DuckDB | Amazon Redshift |
| Transformation | dbt | dbt with a cloud warehouse |
| Workflow orchestration | Apache Airflow | Amazon MWAA |
| Identity management | AWS IAM | AWS IAM |

The managed services listed in the final column are architectural possibilities, not currently deployed resources.

## 8. Conclusion

Market-Crypto-Stream demonstrates the design and implementation of a data engineering pipeline that combines real-time ingestion, event streaming, structured storage, analytical processing, and visualization.

The AWS implementation extends the project beyond local development by demonstrating secure role-based authentication, cloud object storage, programmatic file uploads, metadata verification, and storage inventory generation.

The architecture provides a foundation for future cloud deployment and scaling.