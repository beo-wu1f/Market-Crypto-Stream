# Market-Crypto-Stream — AWS Implementation Guide

## 1. Overview

This document describes the AWS infrastructure implemented for the Market-Crypto-Stream project.

The objective was to extend the locally developed data engineering project with cloud storage capabilities while maintaining secure authentication and controlled access to AWS resources.

The implementation uses:

- Amazon S3 for cloud object storage.
- AWS IAM for identity and access management.
- AWS STS for temporary role-based credentials.
- AWS CLI for local AWS configuration and administration.
- Python Boto3 for programmatic interaction with AWS.

The implementation was designed to demonstrate practical cloud integration without deploying expensive managed infrastructure.

## 2. AWS Account and Region

The project uses an AWS account with the following configuration:

| Setting | Value |
|---|---|
| Cloud provider | Amazon Web Services |
| Storage service | Amazon S3 |
| Region | Asia Pacific (Singapore) |
| Region identifier | `ap-southeast-2` |
| Storage encryption | SSE-S3 |
| Public access | Blocked |
| Bucket versioning | Disabled |

## 3. Amazon S3 Bucket

A dedicated S3 bucket was created for the project.

The bucket uses a logical folder structure to separate different categories of data.

### Bucket structure

```text
market-crypto-stream-demo/
│
├── raw/
│   ├── crypto_trades.parquet
│   ├── order_book_levels.parquet
│   └── order_book_snapshots.parquet
│
├── processed/
│   └── order_book_snapshots.parquet
│
├── analytics/
│   └── dataset_catalog.json
│
└── reports/
    └── s3_storage_inventory.json
```

The structure represents the project's logical storage organization. S3 implements these folders as object key prefixes.

### Storage responsibilities

| Prefix | Purpose |
|---|---|
| `raw/` | Stores original exported Parquet datasets |
| `processed/` | Stores processed or copied datasets |
| `analytics/` | Stores analytical metadata |
| `reports/` | Stores generated cloud inventory reports |

### Uploaded datasets

Three Parquet datasets were uploaded to the `raw/` prefix:

1. `crypto_trades.parquet`
2. `order_book_levels.parquet`
3. `order_book_snapshots.parquet`

A copy of `order_book_snapshots.parquet` was also uploaded to `processed/` and verified.

## 4. AWS Identity and Access Management

AWS IAM was configured to provide controlled access to the project bucket.

Instead of embedding AWS credentials in the application, the implementation uses an IAM user that assumes a dedicated IAM role.

### 4.1 IAM User

An IAM user named:

`market-crypto-local`

was created for local programmatic access.

The user was configured with an access key and secret access key.

No AWS Management Console access was enabled for this IAM user.

The access key is stored in the local AWS CLI credentials configuration, not in the project source code.

### 4.2 IAM Policy: MarketCryptoAssumeRolePolicy

A custom IAM policy was attached to the local IAM user.

Its purpose is to permit the user to assume the project's analytics role.

The policy grants:

- `sts:AssumeRole`

The permitted resource is the `MarketCryptoAnalyticsRole` IAM role.

### 4.3 IAM Role: MarketCryptoAnalyticsRole

A dedicated IAM role was created for the application.

The role contains the permissions required to interact with the project's S3 bucket.

Its trust policy allows the account principal to assume the role and also includes the ECS task service principal for potential future container deployment.

The account-level trust configuration is suitable for this demonstration, but a production deployment should restrict trust to explicitly designated principals.

### 4.4 IAM Policy: MarketCryptoAnalyticsPolicy

This custom policy defines the S3 permissions assigned to the analytics role.

The policy grants the following operations:

| S3 operation | Resource | Purpose |
|---|---|---|
| `s3:ListBucket` | Project bucket | List bucket objects |
| `s3:GetObject` | `raw/*` | Read raw datasets |
| `s3:GetObject` | `analytics/*` | Read analytical metadata |
| `s3:GetObject` | `processed/*` | Verify and read processed objects |
| `s3:PutObject` | `analytics/*` | Write analytical metadata |
| `s3:PutObject` | `reports/*` | Upload reports |
| `s3:PutObject` | `processed/*` | Upload processed datasets |

The role does not have permission to delete S3 objects.

## 5. Local AWS Authentication

The AWS CLI was installed and configured on the local Windows development machine.

Two profiles were configured.

### 5.1 Source profile

The source profile is named:

`market-crypto-local`

It stores the local IAM user's access credentials.

### 5.2 Role profile

A second profile named:

`market-crypto-analytics`

was configured in the AWS CLI config file.

Its configuration:

```ini
[profile market-crypto-analytics]
role_arn = arn:aws:iam::<ACCOUNT_ID>:role/MarketCryptoAnalyticsRole
source_profile = market-crypto-local
region = ap-southeast-2
output = json
```

The account ID is represented as a placeholder rather than hardcoded into this documentation.

### 5.3 Authentication workflow

The authentication process follows these steps:

1. AWS CLI reads the source profile credentials.
2. The source IAM user requests permission to assume the analytics role.
3. AWS STS validates the request.
4. STS issues temporary credentials for the assumed role.
5. AWS CLI uses the temporary credentials to access S3.

The role assumption was verified using:

```powershell
aws sts get-caller-identity --profile market-crypto-analytics
```

The returned ARN confirmed that the active identity was an assumed session of `MarketCryptoAnalyticsRole`.

## 6. Python and Boto3 Integration

The project contains a dedicated AWS integration module:

`cloud/s3_client.py`

Boto3 was installed in the project's Python virtual environment.

The S3 client uses the configured role profile:

```python
import boto3

def get_s3_client():

    session = boto3.Session(
        profile_name="market-crypto-analytics"
    )

    return session.client(
        "s3",
        region_name="ap-southeast-2"
    )
```

This approach avoids hardcoding credentials in the application.

### Implemented functionality

The module contains reusable functions for the following operations:

**1. S3 Client Creation**

Creates an authenticated S3 client using the configured AWS profile.

**2. Object Listing**

Lists objects within the `analytics/` prefix.

**3. File Upload**

Uploads individual local files to the specified S3 object key.

**4. Batch Upload Support**

Provides a configurable dataset list and a reusable function for uploading multiple files.

**5. Object Verification**

Uses the S3 `HeadObject` operation to retrieve object metadata.

The verification process checks whether an object can be accessed and retrieves:

- Object size.
- Last-modified timestamp.
- Content type.

**6. Storage Inventory Generation**

Inspects the four project prefixes and generates a JSON inventory containing:

- Object counts.
- Storage consumption.
- Object names.
- Object sizes.
- Last-modified timestamps.

The inventory is saved locally as:

`cloud/s3_storage_inventory.json`

The generated report is also stored in the bucket under:

`reports/s3_storage_inventory.json`

## 7. AWS Permission Validation

The implementation included testing of individual permissions rather than assuming that the IAM configuration was correct.

The following operations were verified:

| Test | Result |
|---|---|
| Assume IAM role using STS | Successful |
| List S3 analytics objects | Successful |
| Read existing analytical metadata | Successful |
| Upload to processed prefix | Successful |
| Verify processed object metadata | Successful |
| Generate storage inventory | Successful |
| Upload inventory report | Confirmed present in S3 |

During testing, the `HeadObject` operation initially returned HTTP 403 Forbidden.

The issue was resolved by adding `s3:GetObject` permission for the `processed/*` prefix.

This demonstrated the importance of granting permissions for individual S3 operations rather than assuming that upload permission automatically includes read access.

## 8. Cloud Storage Inventory

A Python-based inventory utility was implemented to monitor the project's S3 storage.

The inventory generator uses the S3 `ListObjectsV2` API through a Boto3 paginator.

The report provides a summary of storage usage across all four prefixes.

The inventory is exported as structured JSON for future monitoring and reporting.

This functionality provides basic visibility into cloud storage consumption without requiring additional AWS services.

## 9. Security Considerations

The implementation follows several security practices:

- S3 Block Public Access is enabled.
- S3 server-side encryption uses SSE-S3.
- IAM permissions are scoped to specific resources and operations.
- Local authentication uses a dedicated IAM user.
- Application access is performed through an assumed IAM role.
- Temporary STS credentials are used for role-based access.
- Credentials are not embedded in Python source files.
- The analytics role does not have S3 object deletion permission.

For production deployment, the IAM trust policy should be narrowed to explicitly authorized principals, and credential rotation and MFA requirements should be reviewed.

## 10. Conclusion

The AWS implementation successfully extends Market-Crypto-Stream beyond its local development environment.

The project demonstrates practical knowledge of:

- Amazon S3 object storage.
- IAM users, policies and roles.
- AWS Security Token Service.
- AWS CLI profile configuration.
- Boto3 integration.
- Role-based authentication.
- S3 object uploads and metadata verification.
- Cloud storage inventory generation.

The implementation establishes a foundation for future deployment of the project's data engineering workloads on AWS.

Managed services such as Amazon MSK, ECS, Redshift and MWAA remain potential future extensions rather than deployed components.