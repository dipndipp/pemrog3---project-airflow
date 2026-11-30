"""Production ETL DAG for Online Retail II.

Author: Kelompok 4 (Pipeline & Orchestration)
Flow:
    extract_task -> validate_transform_task -> load_to_postgres_task
"""

from datetime import datetime, timedelta
import logging
import os
from pathlib import Path

import pandas as pd
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.exceptions import AirflowException, AirflowFailException

logger = logging.getLogger(__name__)

# Base paths
BASE_DIR = Path(os.getenv("AIRFLOW_HOME", "/opt/airflow"))
RAW_CSV_PATH = Path(os.getenv("RETAIL_CSV_PATH", BASE_DIR / "data" / "raw" / "online_retail_II.csv"))
INTERIM_PKL_PATH = Path(os.getenv("EXTRACT_OUTPUT_PATH", BASE_DIR / "data" / "interim" / "retail_raw.pkl"))
CLEAN_PKL_PATH = Path(os.getenv("TRANSFORM_OUTPUT_PATH", BASE_DIR / "data" / "processed" / "retail_cleaned.pkl"))


# ======================================================================
# MONITORING & ERROR HANDLING CALLBACKS
# ======================================================================
def on_failure_alert(context):
    """Callback triggered automatically on task failure."""
    ti = context.get("task_instance")
    dag_id = context.get("dag").dag_id
    err = context.get("exception")
    execution_date = context.get("logical_date")

    alert = f"""
    ======================================================================
    🚨 [AIRFLOW ALERT - TASK FAILED] 🚨
    ----------------------------------------------------------------------
    • DAG ID        : {dag_id}
    • Task ID       : {ti.task_id}
    • Execution Time: {execution_date}
    • Attempt       : {ti.try_number}
    • Error Detail  : {err}
    • Log URL       : {ti.log_url}
    ======================================================================
    """
    print(alert)
    logger.error(alert)


def on_retry_alert(context):
    """Callback triggered on automatic retry attempts."""
    ti = context.get("task_instance")
    warning = f"⚠️ [RETRY WARNING] Task '{ti.task_id}' failed on Attempt {ti.try_number}. Retrying..."
    print(warning)
    logger.warning(warning)


default_args = {
    "owner": "kelompok_pemrog3",
    "depends_on_past": False,
    "start_date": datetime(2023, 1, 1),
    "retries": 2,
    "retry_delay": timedelta(seconds=30),
    "retry_exponential_backoff": False,
    "on_failure_callback": on_failure_alert,
    "on_retry_callback": on_retry_alert,
}


# ======================================================================
# TASK CALLABLES
# ======================================================================
def run_extract(**kwargs):
    """Extract and sample Online Retail II transactions."""
    from src.extract import extract_data

    if not RAW_CSV_PATH.exists():
        raise AirflowFailException(
            f"Raw dataset not found at: {RAW_CSV_PATH}. Place online_retail_II.csv in data/raw/."
        )

    logger.info("[PIPELINE] Starting Extract from %s", RAW_CSV_PATH)
    output_path = extract_data(
        path=RAW_CSV_PATH,
        output_path=INTERIM_PKL_PATH,
        sample_frac=float(os.getenv("SAMPLE_FRAC", "0.1")),
    )
    
    if not Path(output_path).exists():
        raise AirflowException(f"Extract output was not created at: {output_path}")

    kwargs["ti"].xcom_push(key="interim_pkl_path", value=str(output_path))
    return str(output_path)


def run_validate_transform(**kwargs):
    """Validate data quality, clean, and transform to analytical schema."""
    from src.validate_transform import validate_and_transform

    ti = kwargs["ti"]
    input_path = ti.xcom_pull(key="interim_pkl_path", task_ids="extract_retail_data") or INTERIM_PKL_PATH
    input_path = Path(input_path)

    if not input_path.exists():
        raise AirflowFailException(f"Interim pickle missing for transformation: {input_path}")

    logger.info("[PIPELINE] Loading raw sampled data from %s", input_path)
    raw_df = pd.read_pickle(input_path)

    try:
        clean_df = validate_and_transform(raw_df)
    except (TypeError, ValueError) as e:
        raise AirflowFailException(f"Fatal Data Quality error during transformation: {e}")

    CLEAN_PKL_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_pickle(CLEAN_PKL_PATH)
    logger.info("[PIPELINE] Cleaned data saved to %s (%d rows)", CLEAN_PKL_PATH, len(clean_df))

    ti.xcom_push(key="clean_pkl_path", value=str(CLEAN_PKL_PATH))
    return str(CLEAN_PKL_PATH)


def run_load(**kwargs):
    """Load cleaned records into PostgreSQL target table."""
    from src.load import load_data

    ti = kwargs["ti"]
    input_path = ti.xcom_pull(key="clean_pkl_path", task_ids="validate_and_transform_retail_data") or CLEAN_PKL_PATH
    input_path = Path(input_path)

    if not input_path.exists():
        raise AirflowFailException(f"Cleaned dataset missing for loading: {input_path}")

    clean_df = pd.read_pickle(input_path)
    loaded_count = load_data(df=clean_df, table_name="online_retail_clean", if_exists="append")
    logger.info("[PIPELINE] Successfully loaded %d records into PostgreSQL", loaded_count)
    return loaded_count


# ======================================================================
# DAG DEFINITION
# ======================================================================
with DAG(
    dag_id="retail_etl_production_pipeline",
    default_args=default_args,
    description="End-to-End Online Retail II Pipeline: Extract, Validate, Transform, and Load",
    schedule_interval="@daily",
    catchup=False,
    tags=["retail", "etl", "production", "monitoring"],
) as dag:

    task_extract = PythonOperator(
        task_id="extract_retail_data",
        python_callable=run_extract,
    )

    task_validate_transform = PythonOperator(
        task_id="validate_and_transform_retail_data",
        python_callable=run_validate_transform,
    )

    task_load = PythonOperator(
        task_id="load_to_data_warehouse",
        python_callable=run_load,
    )

    task_extract >> task_validate_transform >> task_load
