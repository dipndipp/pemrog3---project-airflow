from types import SimpleNamespace
from src.monitoring import on_failure,on_retry
from src.io_utils import run_key,run_paths,read_json


def test_event_record(isolated):
    ti=SimpleNamespace(dag_id='retail_etl_monitoring',task_id='load_csv',run_id='manual__test',try_number=1,state='up_for_retry')
    context={'ti':ti,'exception':OSError('test')}
    on_retry(context);on_failure(context)
    events=list(run_paths(run_key(ti.run_id))['events'].glob('*.json'))
    assert len(events)==2
    assert {read_json(e)['event'] for e in events}=={'retry','failure'}
