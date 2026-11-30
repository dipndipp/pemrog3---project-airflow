"""Downstream DAG: create a report only from a verified upstream run."""
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.operators.python import PythonOperator
from src.pipeline import summary_task
from src.monitoring import on_failure


def summarize_callable(**context):
    conf=context['dag_run'].conf or {}
    if not conf.get('run_key'):
        raise ValueError('Trigger from main ETL DAG with run_key')
    return summary_task(conf['run_key'])

with DAG(dag_id='retail_summary',description='Generate JSON from verified ETL output',start_date=pendulum.datetime(2026,1,1,tz='Asia/Jakarta'),schedule=None,catchup=False,max_active_runs=1,is_paused_upon_creation=True,default_args={'owner':'kelompok4','retries':0,'on_failure_callback':on_failure,'execution_timeout':timedelta(minutes=2)},tags=['uas','retail','summary']) as dag:
    PythonOperator(task_id='generate_summary',python_callable=summarize_callable)
