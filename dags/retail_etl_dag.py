"""Main scheduled ETL DAG, with controlled failure scenarios and downstream trigger."""
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.models.param import Param
from airflow.operators.python import PythonOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from src.io_utils import run_key
from src.pipeline import SCENARIOS, extract_task, transform_task, load_task, verify_task
from src.monitoring import on_failure, on_retry


def extract_callable(**context):
    params=context['params']
    return extract_task(run_key(context['run_id']),params['dataset'],params['scenario'])


def transform_callable(ti, **context):
    return transform_task(ti.xcom_pull(task_ids='extract_data'))


def load_callable(ti, **context):
    return load_task(ti.xcom_pull(task_ids='validate_transform'),attempt=ti.try_number)


def verify_callable(ti, **context):
    return verify_task(ti.xcom_pull(task_ids='load_csv'))


with DAG(
    dag_id='retail_etl_monitoring',
    description='Sampled retail ETL: monitoring, failures, retries, and verification',
    start_date=pendulum.datetime(2026,1,1,tz='Asia/Jakarta'),
    schedule='0 8 * * *', catchup=False, max_active_runs=1,
    is_paused_upon_creation=True,
    default_args={'owner':'kelompok4','retries':0,'on_failure_callback':on_failure,'on_retry_callback':on_retry,'execution_timeout':timedelta(minutes=5)},
    params={'dataset':Param('sample',type='string',enum=['sample','demo'],description='sample = original 10%; demo = synthetic fixture'), 'scenario':Param('normal',type='string',enum=list(SCENARIOS),description='Controlled experiment; scheduled runs use normal')},
    tags=['uas','retail','monitoring'],
    doc_md='''## ETL Monitoring Lab\nManual trigger: choose dataset and scenario. Normal scheduled run uses real sample. Load retries twice (3 total attempts); only the Load task has retry. Verified output triggers the independent summary DAG. No retail database.''',
) as dag:
    extract=PythonOperator(task_id='extract_data',python_callable=extract_callable)
    transform=PythonOperator(task_id='validate_transform',python_callable=transform_callable)
    load=PythonOperator(task_id='load_csv',python_callable=load_callable,retries=2,retry_delay=timedelta(seconds=10),execution_timeout=timedelta(seconds=60))
    verify=PythonOperator(task_id='verify_output',python_callable=verify_callable)
    trigger=TriggerDagRunOperator(
        task_id='trigger_summary',trigger_dag_id='retail_summary',
        trigger_run_id="summary__{{ ti.xcom_pull(task_ids='verify_output')['run_key'] }}",
        conf={'run_key':"{{ ti.xcom_pull(task_ids='verify_output')['run_key'] }}"},
        wait_for_completion=False,reset_dag_run=True,
    )
    extract >> transform >> load >> verify >> trigger
