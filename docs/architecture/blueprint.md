# Architecture V2 — monitoring first

## Problem and scope
Raw retail transactions require a predictable ETL process; more importantly, runtime failures must be visible, diagnosable and recoverable. Feedback dosen: kurangi kompleksitas data infrastructure, gunakan 10% dataset. ETL berfungsi sebagai workload untuk observability.

**In scope:** offline sampling, Python ETL, CSV load, verification, one primary DAG and one report DAG, schedule, logs, Grid/Graph, XCom, controlled failure, retry/timeout, callback, evaluation.
**Out of scope:** retail DB, data warehouse, SQL schema, prediction, BI dashboard, external notification, distributed executor. PostgreSQL internal Airflow tetap diperlukan oleh pilihan LocalExecutor; bukan tempat menyimpan retail.

```mermaid
flowchart TD
    S[Sampled CSV] --> E[Extract]
    E --> T[Validate and Transform]
    T --> L[Load CSV]
    L --> V[Verify output]
    V --> R[Trigger summary DAG]
    R --> J[Generate JSON report]
    E -. task state and logs .-> M[Airflow UI]
    T -. task state and logs .-> M
    L -. retry timeout callback .-> M
    V -. verification result .-> M
```

## Dependency and configuration
- Parent DAG `retail_etl_monitoring`, daily 08:00 Asia/Jakarta, catchup false, max_active_runs 1, params dataset/scenario.
- Child `retail_summary`, schedule None, triggered on parent verification success. Parent does not wait for child; each has its own status.
- PythonOperator callable accepts context. Metadata is JSON-serializable; large DataFrames never use XCom.
- Load retries=2, retry_delay=10 seconds, execution_timeout=60 seconds. Others retries=0, default timeout 5 minutes (summary 2 minutes). Temporary injected errors on first attempt; permanent errors every attempt.
- Trigger task deterministic child run ID from parent run_key and resets existing child if trigger is cleared and rerun. Child conf is immutable but key stays the same.

## File handoff
LocalExecutor shares bind mounts across scheduler/webserver. Key from parent `run_id` separates raw/clean/output/report paths. CSV writes to temporary file on same filesystem and replaces target only after successful write. Old success reports invalidated at start of rerun, so incomplete/failed rerun does not retain stale verification. Failed verify may leave candidate CSV; don't treat file existence as success. Repeated same-run writes replace CSV; separate runs produce separate artifacts for comparison. No append.

## Task contracts
| Task | Input | Output metadata / artifact | Failure behavior |
|---|---|---|---|
| extract_data | dataset, scenario | raw_rows, source_sha256, raw_path, run_key | exception; downstream blocked |
| validate_transform | extract metadata + raw pickle | input/output rows, rejected_rows, clean_path, quality audit | exception; row-level issues filtered |
| load_csv | transform metadata + clean pickle | loaded_rows, output_path, checksum, duration, load_attempt | retries on exception; atomic write |
| verify_output | load metadata + CSV | actual/expected rows, verification_passed, checksum | fatal no retry |
| trigger_summary | verified key | child DAG run | trigger only on success |
| generate_summary | key, audit, verification, CSV | processing_summary.json | fails if verification missing/inconsistent |

## Monitoring evidence
Airflow state is operational truth. `on_retry` and `on_failure` log structured metadata and write best-effort event JSON; callback errors may appear in scheduler logs, not necessarily in task logs. Event JSON excludes exception text/credentials. Airflow UI provides task logs and attempt history; no separate monitoring service.

## Technical trade-offs
CSV is portable but does not enforce schema itself. Verify reloads and checks data. Pickle is local trusted intermediate only. Row-level sample can split invoices. No distributed concurrency guarantee across different installations. `max_active_runs=1` simplifies experiments. This is a lab, not production security or HA infrastructure.
