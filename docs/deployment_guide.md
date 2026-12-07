# Market-Crypto-Stream — AWS Deployment Guide

## 1. Introduction

This guide explains how to configure and deploy the AWS storage integration for Market-Crypto-Stream.

The implementation uses Amazon S3, AWS IAM, AWS STS, AWS CLI, and Python Boto3.

The objective is to reproduce the project's cloud storage integration on a local Windows development environment.

This guide covers:

- AWS account and resource prerequisites.
- S3 bucket configuration.
- IAM user, role, and policy configuration.
- Local AWS CLI authentication.
- Python environment setup.
- Boto3 integration.
- File uploads and verification.
- Cloud storage inventory generation.

The instructions focus on the AWS components actually implemented in this project.

## 2. Prerequisites

Before beginning, ensure the following are available:

### AWS Requirements

- An active AWS account.
- Access to the AWS Management Console.
- Permission to create and configure IAM resources.
- Permission to create and manage S3 buckets.

### Local Development Requirements

- Windows 10 or Windows 11.
- Python installed.
- PowerShell.
- AWS CLI v2.
- An IDE or code editor such as Visual Studio Code.

### Python Dependencies

The project uses:

- `boto3`

Install it using:

```powershell
pip install boto3
```

Verify the installation:

```powershell
python -c "import boto3; print(boto3.__version__)"
```

## 3. Create the S3 Bucket

Sign in to the AWS Management Console.

Navigate to Amazon S3 and create a new bucket.

Recommended configuration:

| Setting | Value |
|---|---|
| Bucket name | Globally unique project-specific name |
| AWS Region | Asia Pacific (Singapore) |
| Region identifier | `ap-southeast-2` |
| Object Ownership | Bucket owner enforced |
| Public access | Block all public access |
| Default encryption | SSE-S3 |
| Bucket versioning | Disabled |

After creating the bucket, note its name and region.

### Create the storage prefixes

Create the following logical folders:

```text
raw/
processed/
analytics/
reports/
```

These prefixes separate original datasets, processed datasets, analytical metadata, and generated reports.

Upload the project's Parquet datasets into the `raw/` prefix.

The expected datasets are:

```text
crypto_trades.parquet
order_book_levels.parquet
order_book_snapshots.parquet
```

## 4. Configure AWS IAM

The application uses role-based authentication rather than embedding credentials in Python source code.

Three IAM components are required.

### 4.1 Create the IAM user

Navigate to IAM → Users.

Create an IAM user named:

`market-crypto-local`

Enable programmatic access through an access key.

Console access is not required for this application user.

Generate an access key and store its credentials securely.

Never commit access keys or secret access keys to GitHub.

### 4.2 Create the role-assumption policy

Create a custom IAM policy named:

`MarketCryptoAssumeRolePolicy`

The policy should allow the local IAM user to assume the analytics role.

Example:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "sts:AssumeRole",
            "Resource": "arn:aws:iam::<ACCOUNT_ID>:role/MarketCryptoAnalyticsRole"
        }
    ]
}
```

Replace `<ACCOUNT_ID>` with the AWS account ID.

Attach this policy to the `market-crypto-local` IAM user.

### 4.3 Create the analytics role

Navigate to IAM → Roles.

Create a role named:

`MarketCryptoAnalyticsRole`

Configure its trust relationship to permit authorized role assumption.

For this demonstration, the trust relationship includes the AWS account principal and the ECS task service principal.

For production, restrict the trusted account principal to explicitly designated identities and review the ECS trust relationship separately.

### 4.4 Create the S3 access policy

Create another custom IAM policy named:

`MarketCryptoAnalyticsPolicy`

The policy should grant the following permissions:

| Action | Resource |
|---|---|
| `s3:ListBucket` | Project bucket |
| `s3:GetObject` | `raw/*` |
| `s3:GetObject` | `analytics/*` |
| `s3:GetObject` | `processed/*` |
| `s3:PutObject` | `analytics/*` |
| `s3:PutObject` | `processed/*` |
| `s3:PutObject` | `reports/*` |

Attach this policy to `MarketCryptoAnalyticsRole`.

The role does not require S3 object deletion permissions for the demonstrated workflows.

## 5. Configure the AWS CLI

Install AWS CLI v2 if it is not already installed.

Verify the installation:

```powershell
aws --version
```

Configure the source profile:

```powershell
aws configure --profile market-crypto-local
```

Enter the following information when prompted:

- AWS Access Key ID.
- AWS Secret Access Key.
- Default region: `ap-southeast-2`.
- Default output format: `json`.

Credentials are stored in the local AWS configuration directory, not inside the project.

### Configure the role profile

Open:

```text
%USERPROFILE%\.aws\config
```

Add:

```ini
[profile market-crypto-analytics]
role_arn = arn:aws:iam::<ACCOUNT_ID>:role/MarketCryptoAnalyticsRole
source_profile = market-crypto-local
region = ap-southeast-2
output = json
```

Replace `<ACCOUNT_ID>` with the appropriate AWS account ID.

Save the configuration file.

### Verify authentication

First, verify the source identity:

```powershell
aws sts get-caller-identity --profile market-crypto-local
```

Next, verify role assumption:

```powershell
aws sts get-caller-identity --profile market-crypto-analytics
```

The second command should return an assumed-role ARN containing:

`assumed-role/MarketCryptoAnalyticsRole/`

This confirms that AWS STS successfully issued temporary credentials for the role.

## 6. Configure the Python Project

Activate the project's virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Install Boto3:

```powershell
pip install boto3
```

Create the cloud integration directory if it does not already exist:

```text
cloud/
```

Create the Python module:

```text
cloud/s3_client.py
```

Configure the bucket name and region:

```python
import boto3

BUCKET_NAME = "YOUR_S3_BUCKET_NAME"
AWS_REGION = "ap-southeast-2"
```

Replace the bucket name with the bucket created in the AWS console.

### Create the authenticated S3 client

Use the configured role profile:

```python
def get_s3_client():

    session = boto3.Session(
        profile_name="market-crypto-analytics"
    )

    return session.client(
        "s3",
        region_name=AWS_REGION
    )
```

Boto3 uses the AWS CLI profile to obtain temporary role credentials.

No access keys need to be placed in the Python application.

## 7. Test the S3 Connection

Before uploading files, verify that the Python application can communicate with S3.

The project includes a function for listing objects in the analytics prefix.

Run:

```powershell
python cloud/s3_client.py
```

The expected output should display the objects inside the configured S3 prefix.

If authentication fails, verify:

- The source profile exists.
- The role profile is configured correctly.
- The IAM user can assume the role.
- The role trust policy permits the request.
- The role has the required S3 permissions.

## 8. Upload Parquet Datasets

The project provides a reusable file upload function.

It accepts two arguments:

1. Local file path.
2. Destination S3 object key.

Example:

```python
upload_file(
    "data/raw/parquet/order_book_snapshots.parquet",
    "processed/order_book_snapshots.parquet"
)
```

The function uses Boto3's `upload_file()` operation.

After execution, the object should be available inside the S3 `processed/` prefix.

### Verify the upload using AWS CLI

```powershell
aws s3 ls s3://YOUR_S3_BUCKET_NAME/processed/ --profile market-crypto-analytics
```

This confirms that the object exists in the destination prefix.

## 9. Verify S3 Objects Using Metadata

The project implements an object verification function using:

`head_object()`

Example:

```python
verify_s3_object(
    "processed/order_book_snapshots.parquet"
)
```

The operation retrieves metadata without downloading the entire object.

The returned information includes:

- Object size.
- Last-modified timestamp.
- Content type.

The IAM role requires `s3:GetObject` permission for the relevant prefix.

## 10. Generate a Cloud Storage Inventory

The project includes a storage inventory utility.

Execute:

```python
generate_storage_inventory()
```

The function inspects the following prefixes:

- `raw/`
- `processed/`
- `analytics/`
- `reports/`

It collects object metadata and calculates:

- Total number of objects.
- Total storage consumption.
- Storage usage by prefix.
- Individual object sizes.
- Last-modified timestamps.

The report is generated locally:

```text
cloud/s3_storage_inventory.json
```

The generated inventory can also be uploaded to:

```text
reports/s3_storage_inventory.json
```

This provides basic visibility into the project's cloud storage.

## 11. Troubleshooting

### AccessDenied when assuming a role

Possible causes:

- Missing `sts:AssumeRole` permission.
- Incorrect role ARN.
- Role trust policy does not permit the source identity.

Check the IAM user policy and role trust relationship.

### AccessDenied during S3 uploads

Possible cause:

- Missing `s3:PutObject` permission for the destination prefix.

Check the resource ARN in the role's IAM policy.

### HTTP 403 during HeadObject

Possible cause:

- The role has upload permission but lacks `s3:GetObject` permission.

Grant read permission for the appropriate object prefix.

### Profile could not be found

Check the AWS configuration file:

```text
%USERPROFILE%\.aws\config
```

Ensure the profile name and INI section are correct.

### Invalid credentials

Verify the source profile configuration.

If an access key has been deactivated or rotated, configure the replacement credentials securely.

Never paste access keys or secret access keys into source files or public repositories.

## 12. Security Recommendations

For a production deployment:

- Restrict IAM trust relationships to explicitly authorized principals.
- Use temporary credentials wherever possible.
- Review and rotate long-lived access keys.
- Enable MFA for appropriate human identities.
- Keep secrets outside source control.
- Review IAM permissions periodically.
- Consider enabling S3 versioning and lifecycle policies.
- Monitor AWS usage and billing.

The current implementation is a demonstration environment and should not be treated as a complete production security architecture.

## 13. Final Verification Checklist

Use this checklist to verify the cloud integration:

- [ ] AWS CLI installed.
- [ ] S3 bucket created.
- [ ] S3 prefixes configured.
- [ ] Parquet datasets uploaded.
- [ ] IAM user created.
- [ ] IAM role created.
- [ ] IAM policies attached.
- [ ] AWS CLI profiles configured.
- [ ] STS role assumption verified.
- [ ] Python Boto3 installed.
- [ ] Python S3 connection tested.
- [ ] File upload tested.
- [ ] Object metadata verification tested.
- [ ] Cloud storage inventory generated.
- [ ] Inventory report stored in S3.

## 14. Conclusion

The AWS deployment demonstrates how a locally developed data engineering project can integrate with cloud infrastructure using secure authentication and programmatic object storage.

The implementation establishes the core cloud integration needed for Market-Crypto-Stream without requiring expensive managed services.

The resulting setup provides a foundation for future containerized workloads, managed streaming infrastructure, and cloud-based analytical processing.