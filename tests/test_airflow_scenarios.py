"""Unit tests for Airflow DAGs and orchestration scenarios.

Author: Kelompok 4
"""

import pytest

airflow = pytest.importorskip("airflow")
from airflow.models import DagBag


@pytest.fixture(scope="session")
def dag_bag():
    """Load all DAGs from dags/ directory."""
    return DagBag(dag_folder="dags/", include_examples=False)


def test_dag_loaded_without_errors(dag_bag):
    """Ensure all DAG files parse without import or syntax errors."""
    assert len(dag_bag.import_errors) == 0, f"Import errors detected: {dag_bag.import_errors}"


def test_rnd_monitoring_dag_integrity(dag_bag):
    """Verify rnd_monitoring_pipeline structure and task count."""
    dag = dag_bag.get_dag("rnd_monitoring_pipeline")
    assert dag is not None
    assert len(dag.tasks) == 7


def test_production_retail_etl_dag_integrity(dag_bag):
    """Verify retail_etl_production_pipeline structure and sequential dependencies."""
    dag = dag_bag.get_dag("retail_etl_production_pipeline")
    assert dag is not None
    assert len(dag.tasks) == 3

    task_ids = [t.task_id for t in dag.tasks]
    assert "extract_retail_data" in task_ids
    assert "validate_and_transform_retail_data" in task_ids
    assert "load_to_data_warehouse" in task_ids

    # Verify linear dependency: extract -> transform -> load
    extract = dag.get_task("extract_retail_data")
    transform = dag.get_task("validate_and_transform_retail_data")
    load = dag.get_task("load_to_data_warehouse")

    assert transform in extract.downstream_list
    assert load in transform.downstream_list


def test_monitoring_callbacks_configured(dag_bag):
    """Verify retries and failure/retry callbacks are configured."""
    for dag_id in ("rnd_monitoring_pipeline", "retail_etl_production_pipeline"):
        dag = dag_bag.get_dag(dag_id)
        assert dag.default_args.get("retries") >= 1
        assert dag.default_args.get("on_failure_callback") is not None
        assert dag.default_args.get("on_retry_callback") is not None
