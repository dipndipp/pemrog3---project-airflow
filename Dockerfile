# Version-pinned local educational stack (not a production deployment).
FROM apache/airflow:2.10.5-python3.12
USER airflow
RUN pip install --no-cache-dir "apache-airflow==2.10.5" "pandas==2.2.3"
