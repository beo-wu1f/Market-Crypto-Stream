
from datetime import timedelta

import pendulum

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="crypto_coverage_report",
    description="Generate the crypto market data coverage report",
    start_date=pendulum.datetime(2026, 10, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "crypto-stream",
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },
    tags=["crypto", "data-quality", "coverage"],
) as dag:

    generate_coverage_report = BashOperator(
        task_id="generate_coverage_report",
        bash_command="python run_coverage_report.py",
        cwd="/opt/airflow/project/crypto_analytics",
    )
