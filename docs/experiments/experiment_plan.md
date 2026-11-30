# Controlled experiment plan

**Goal:** evaluate whether each fault is detected at the correct task, downstream tasks are blocked when appropriate, and temporary failures recover through Airflow retry. Use actual sample for academic evidence, demo fixture for quick smoke tests. Run one scenario at a time; distinguish expected failure from failed experiment.

## Preparation
- Prepare sampled CSV and manifest; run normal local pipeline first.
- Build Docker stack; `airflow dags list-import-errors` should show no errors.
- Unpause summary and main DAG. In Trigger UI set dataset=sample or demo and scenario from table.
- Record Airflow run ID, run_key, start/end, states, try numbers, log excerpt and output file state. Do not mark tests passed before execution.

| ID | scenario | Injection / action | Expected state | Evidence |
|---|---|---|---|---|
| E01 | normal | No injection | All parent tasks success; child success separately | Graph, output CSV, summary JSON |
| E02 | missing_file | Extract uses nonexistent path in isolated run | Extract failed; downstream upstream_failed | FileNotFoundError log, Graph |
| E03 | invalid_schema | Transform drops Quantity from in-memory raw copy | Extract success, Transform failed | ValueError, Grid/Graph |
| E04 | partial_invalid | Add one row with negative price to copy | Success; one additional rejected row | quality audit and warning log |
| E05 | temporary_failure | Load attempt 1 raises OSError; next writes normally | up_for_retry → success, then verify/trigger | attempt logs, retry event, final CSV |
| E06 | permanent_failure | Load raises OSError on every attempt | Load failed after 3 attempts; downstream blocked | logs, failure callback event |
| E07 | invalid_output | Write one fewer row than transform result | Load success; Verify failed, trigger blocked | row count mismatch, no verified summary |
| E08 | timeout | Load first attempt sleeps 70s, timeout 60s | timeout → retry → success (if normal load under timeout) | timeout exception, attempts |
| E09 | normal repeated | Trigger same dataset twice | Both verified, CSV checksum identical if data unchanged | two distinct run keys + hashes |
| E10 | missing_file recovery | Restore source in isolated path, clear failed task/downstream | Extract and subsequent tasks rerun successfully | before/after Graph, logs |

E01–E07 are core. E08–E10 additional once baseline is stable. E09 demonstrates output consistency; separate runs deliberately retain separate files. No retail DB is involved.

### Recovery E10
Find failed Extract log with source path ending `data/interim/<key>/missing_source.csv`. On host, create that directory if needed and copy the corresponding valid source (demo or sample) to that exact path. Do not edit original. In Airflow Grid select failed Extract and clear it with downstream tasks; don't mark tasks success manually. Observe rerun. `invalid_schema` / `permanent_failure` are deterministic scenario flags; trigger a new normal run to resolve those rather than expect clearing alone to remove injection.

### Controlled versus genuine faults
E03/E04/E05/E06/E07/E08 are deliberate injections in a demo-only branch of logic selected via DAG Params. E02 genuinely reads an unavailable file. No destruction of original source, no chmod or disk filling. Timeout needs real scheduler test; local test mocks sleep rather than actually applying Airflow timeout.

### Grid and logs checklist
- Graph: correct task transitions and downstream blocked states.
- Grid: record at least five distinct runs and compare their outcomes.
- Logs: inspect failed attempt and successful retry attempt separately.
- XCom: verify `raw_rows`, `output_rows`, `rejected_rows`, `load_attempt`, `verification_passed`; failed task may have no return XCom.
- Duration: record task duration from Airflow UI and elapsed DAG time; don't assume sum equals wall-clock time.
- Callback: check `data/reports/<key>/events/` and scheduler logs. JSON callback is local notification/evidence, not Telegram or email.
- Child DAG: verify that it is triggered only after parent verification, and separately check child task success.

## Evaluation metrics
- Normal success rate = successful normal runs / normal runs × 100%.
- Failure detection rate = injected-failure runs detected at intended task / failure runs executed × 100%.
- Recovery success rate = temporary-fault runs recovered / temporary-fault runs executed × 100%.
- Scenario conformance = scenarios matching all required expected states / scenarios executed × 100%.
- Retry count = attempts minus initial attempt; record actual try number and retry events.
- Task duration and DAG wall-clock duration (median if repeated). For timeout or retry, note elapsed includes wait.
- Output consistency = count of verified outputs matching reference count + checksum / comparable normal outputs × 100%.
- Data rejection count and reasons; reasons may overlap.

Example protocol: three normal runs, one each E02–E07, optionally E08–E10. Use more repetitions if time permits. Do not combine intentional failure runs into the normal success rate. Denominator zero → N/A.

## Evidence template
Fill `results_template.csv` with actual values. Use relative evidence paths in notes (screenshots/logs), redact credentials. Leave not-run scenarios unmeasured. Final report should discuss root cause, expected vs actual state, and whether recovery succeeded.
