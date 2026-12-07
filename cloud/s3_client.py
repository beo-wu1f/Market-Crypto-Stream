
import boto3
import os
import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

BUCKET_NAME = "market-crypto-stream-demo-2026-428579904687-ap-southeast-2-an"
AWS_REGION = "ap-southeast-2"


def get_s3_client():
    """Create an S3 client using the configured IAM role profile."""

    session = boto3.Session(
        profile_name="market-crypto-analytics"
    )

    return session.client(
        "s3",
        region_name=AWS_REGION
    )


def list_analytics_objects():
    """List all objects inside the analytics folder."""

    s3 = get_s3_client()
    paginator = s3.get_paginator("list_objects_v2")

    pages = paginator.paginate(
        Bucket=BUCKET_NAME,
        Prefix="analytics/"
    )

    for page in pages:
        for obj in page.get("Contents", []):
            print(f"{obj['Key']} | {obj['Size']} bytes")


def upload_file(local_path, s3_key):
    """Upload one local file to Amazon S3."""

    if not os.path.isfile(local_path):
        print(f"File not found: {local_path}")
        return False

    s3 = get_s3_client()

    s3.upload_file(
        local_path,
        BUCKET_NAME,
        s3_key
    )

    print(f"Uploaded successfully: {s3_key}")
    return True


def verify_s3_object(s3_key):
    """Verify that an object exists in S3 and display its metadata."""

    s3 = get_s3_client()

    try:
        response = s3.head_object(
            Bucket=BUCKET_NAME,
            Key=s3_key
        )

        print("\n========== S3 OBJECT VERIFIED ==========")
        print(f"Object: {s3_key}")
        print(f"Size: {response['ContentLength']:,} bytes")
        print(f"Last Modified: {response['LastModified']}")
        print(f"Content Type: {response.get('ContentType', 'Unknown')}")

        return True

    except Exception as error:
        print(f"Verification failed: {error}")
        return False


def generate_storage_inventory():
    """Generate an inventory report of the project's S3 storage."""

    s3 = get_s3_client()

    prefixes = [
        "raw/",
        "processed/",
        "analytics/",
        "reports/"
    ]

    inventory = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bucket": BUCKET_NAME,
        "prefixes": {}
    }

    total_objects = 0
    total_bytes = 0

    paginator = s3.get_paginator("list_objects_v2")

    for prefix in prefixes:

        objects = []
        prefix_bytes = 0

        pages = paginator.paginate(
            Bucket=BUCKET_NAME,
            Prefix=prefix
        )

        for page in pages:

            for obj in page.get("Contents", []):

                # Ignore empty S3 folder markers.
                if obj["Key"].endswith("/") and obj["Size"] == 0:
                    continue

                object_info = {
                    "key": obj["Key"],
                    "size_bytes": obj["Size"],
                    "last_modified": obj["LastModified"].isoformat()
                }

                objects.append(object_info)
                prefix_bytes += obj["Size"]

        inventory["prefixes"][prefix] = {
            "object_count": len(objects),
            "total_size_bytes": prefix_bytes,
            "objects": objects
        }

        total_objects += len(objects)
        total_bytes += prefix_bytes

    inventory["summary"] = {
        "total_objects": total_objects,
        "total_size_bytes": total_bytes,
        "total_size_mib": round(total_bytes / (1024 ** 2), 2)
    }

    report_path = PROJECT_ROOT / "cloud" / "s3_storage_inventory.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(inventory, file, indent=4)

    print("\n========== S3 STORAGE INVENTORY ==========")

    for prefix, details in inventory["prefixes"].items():

        size_mib = details["total_size_bytes"] / (1024 ** 2)

        print(
            f"{prefix:<12} | "
            f"{details['object_count']} objects | "
            f"{size_mib:.2f} MiB"
        )

    print("------------------------------------------")
    print(f"Total objects: {total_objects}")
    print(f"Total storage: {total_bytes:,} bytes")
    print(f"Total storage: {total_bytes / (1024 ** 2):.2f} MiB")

    print(f"\nLocal report generated: {report_path}")

    return report_path


def upload_datasets(datasets):
    """Upload multiple datasets to Amazon S3."""

    successful = 0
    failed = 0

    for dataset in datasets:

        local_path = dataset["local_path"]
        s3_key = dataset["s3_key"]

        print(f"\nUploading: {local_path}")

        try:
            if upload_file(local_path, s3_key):
                successful += 1
            else:
                failed += 1

        except Exception as error:
            print(f"Upload failed: {error}")
            failed += 1

    print("\n========== UPLOAD SUMMARY ==========")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")


# Datasets to upload

DATASETS = [
    {
        "local_path": PROJECT_ROOT / "data" / "raw" / "parquet" / "crypto_trades.parquet",
        "s3_key": "processed/crypto_trades.parquet"
    },
    {
        "local_path": PROJECT_ROOT / "data" / "raw" / "parquet" / "order_book_levels.parquet",
        "s3_key": "processed/order_book_levels.parquet"
    },
    {
        "local_path": PROJECT_ROOT / "data" / "raw" / "parquet" / "order_book_snapshots.parquet",
        "s3_key": "processed/order_book_snapshots.parquet"
    }
]


if __name__ == "__main__":

    report_path = PROJECT_ROOT / "cloud" / "s3_storage_inventory.json"

    upload_file(
        report_path,
        "reports/s3_storage_inventory.json"
    )