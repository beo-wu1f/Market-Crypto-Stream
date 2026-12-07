
from datetime import timedelta

import pendulum

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="crypto_analytics_dbt",
    description="Build and test the crypto market analytics models using dbt",
    start_date=pendulum.datetime(2026, 10, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "crypto-stream",
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },
    tags=["crypto", "dbt", "duckdb"],
) as dag:

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command="dbt build --profiles-dir /opt/airflow/profiles",
        cwd="/opt/airflow/project/crypto_analytics",
    )
