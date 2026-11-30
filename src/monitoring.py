"""Airflow event callbacks: log structured metadata; save best-effort per-attempt JSON."""
import logging
from datetime import datetime, timezone
from .io_utils import run_key, run_paths, write_json

log = logging.getLogger(__name__)


def _event(context,event):
    ti = context['ti']
    payload = {'event':event,'dag_id':ti.dag_id,'task_id':ti.task_id,'run_id':ti.run_id,'try_number':int(ti.try_number),'state':str(ti.state),'exception_type':type(context['exception']).__name__ if context.get('exception') else None,'timestamp_utc':datetime.now(timezone.utc).isoformat()}
    log.warning('[MONITOR] %s',payload)
    try:
        key = run_key(ti.run_id)
        filename = f'{ti.dag_id}__{ti.task_id}__{event}__{ti.try_number}.json'
        write_json(run_paths(key)['events']/filename,payload)
    except Exception:
        # Callback reporting must not conceal the actual task failure.
        log.exception('[MONITOR] Could not persist callback event')


def on_failure(context):
    _event(context,'failure')


def on_retry(context):
    _event(context,'retry')
