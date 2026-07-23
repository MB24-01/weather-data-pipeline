import os
import sys
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount
sys.path.append('/opt/airflow/scripts')
from insert_records import main

HOST_PROJECT_DIR = os.environ["HOST_PROJECT_DIR"]
DOCKER_NETWORK = os.environ["DOCKER_NETWORK"]

default_args = {
    'description': "A DAG to orchestrate data pipeline",
    'start_date': datetime(2026, 4, 9),
    'catchup': False,
}

dag = DAG(
    dag_id="weather-api-dbt-orchestrator",
    default_args=default_args,
    schedule=timedelta(minutes=5)
)

with dag:
    task1 = PythonOperator(
        task_id='ingest_data',
        python_callable=main
    )
    task2 = DockerOperator(
    task_id='transform_data_task',
    image='ghcr.io/dbt-labs/dbt-postgres:1.9.latest',
    command='run',
    working_dir='/usr/app',
    mounts=[
            Mount(
                source=f'{HOST_PROJECT_DIR}/dbt/my_project',
                target='/usr/app', 
                type='bind'),
            Mount(
                source=f'{HOST_PROJECT_DIR}/dbt/profiles.yml',
                target='/root/.dbt/profiles.yml', 
                type='bind'),
    ],
    network_mode=DOCKER_NETWORK,
    docker_url='unix://var/run/docker.sock',
    auto_remove='success'
    )

    task1 >> task2
