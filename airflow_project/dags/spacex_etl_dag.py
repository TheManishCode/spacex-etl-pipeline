from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import os
import sys

# 👇 Add your ETL project path (inside Docker container)
sys.path.append("/opt/airflow/spacex-etl_project")

from etl.pipeline import run_pipeline
from etl.quality import run_quality_checks


def _configure_etl_database_env():
    os.environ["DB_USER"] = "airflow"
    os.environ["DB_PASSWORD"] = "airflow"
    os.environ["DB_HOST"] = "postgres"
    os.environ["DB_PORT"] = "5432"
    os.environ["DB_NAME"] = "airflow"

def run_etl():
    _configure_etl_database_env()
    run_pipeline()


def run_data_quality():
    _configure_etl_database_env()
    run_quality_checks()

default_args = {
    "owner": "manish",
    "start_date": datetime(2024, 1, 1),
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="spacex_etl_pipeline",
    default_args=default_args,
    schedule_interval="@hourly",
    dagrun_timeout=timedelta(minutes=30),
    catchup=False,
) as dag:

    etl_task = PythonOperator(
        task_id="run_spacex_pipeline",
        python_callable=run_etl
    )

    quality_task = PythonOperator(
        task_id="run_data_quality_checks",
        python_callable=run_data_quality,
    )

    etl_task >> quality_task
