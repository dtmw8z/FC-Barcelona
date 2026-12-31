"""Run the Barcelona pipeline every Monday at 08:00 UTC, then check the result."""
from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT = '/opt/airflow/project'

with DAG(
    dag_id='barcelona_pipeline',
    schedule='0 8 * * 1',
    start_date=datetime(2026, 12, 1),
    catchup=False,
    default_args={'retries': 1, 'retry_delay': timedelta(minutes=1)},
):
    run_pipeline = BashOperator(
        task_id='run_pipeline',
        bash_command='python pipeline.py',
        cwd=PROJECT,
    )

    check_data = BashOperator(
        task_id='check_data',
        bash_command='python checks.py',
        cwd=PROJECT,
    )

    run_pipeline >> check_data
