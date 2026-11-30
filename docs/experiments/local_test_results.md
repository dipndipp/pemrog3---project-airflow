# Local verification — actual results

Environment: Python 3.13.5, pandas 2.2.3, NumPy 2.3.5, pytest 9.0.2. Commands executed in packaging environment:

- `python -m pytest -q` → **65 passed in 1.11s**.
- `python -m compileall -q src dags tests` → success (syntax only).
- `yaml.safe_load(docker-compose.yml)` → parsed services airflow-db, airflow-init, airflow-webserver, airflow-scheduler (not Docker Compose runtime validation).
- `python -m src.run_local --dataset demo --run-id verified-demo` → success, 12 raw rows → 9 clean rows, 3 rejected, 11 output columns, CSV verification passed.

Tests cover reader, sample generation, preprocessing, atomic write, output verification, controlled fault logic, retry logic with explicit attempt numbers, timeout logic with mocked sleep, run isolation, stale reports and callback record generation. They do not exercise actual Airflow scheduler, retry semantics, execution_timeout enforcement, DAG imports with installed Airflow, Docker networking or web UI. Airflow/Docker not installed in environment; actual runtime tests remain to be performed using README and experiment plan.

Evidence in `evidence_local/` includes pytest output and synthetic demo logs/CSV/audit/verification. Packaging-specific absolute paths replaced with `<project-root>` in text logs for portability. Original dataset/sample not available; demo is synthetic. No real 10% sample results claimed.
