import pytest
from src.io_utils import run_key,run_paths
from src.pipeline import extract_task,transform_task,load_task,verify_task,summary_task


def prepare(scenario):
    key=run_key(scenario);return key,transform_task(extract_task(key,'demo',scenario))


def test_normal(isolated):
    key,meta=prepare('normal');out=verify_task(load_task(meta));report=summary_task(key)
    assert out['actual_rows']==9 and report['rejected_rows']==3
    assert run_paths(key)['summary'].is_file()


def test_missing_file(isolated):
    with pytest.raises(FileNotFoundError):extract_task(run_key('missing'),'demo','missing_file')


def test_invalid_schema(isolated):
    with pytest.raises(ValueError,match='schema'):prepare('invalid_schema')


def test_partial_invalid(isolated):
    key,meta=prepare('partial_invalid');verify_task(load_task(meta));report=summary_task(key)
    assert report['input_rows']==13 and report['rejected_rows']==4 and report['output_rows']==9


def test_retry_recovery(isolated):
    key,meta=prepare('temporary_failure')
    with pytest.raises(OSError):load_task(meta,1)
    assert not run_paths(key)['csv'].exists()
    result=verify_task(load_task(meta,2));assert result['actual_rows']==9


def test_permanent_failure(isolated):
    key,meta=prepare('permanent_failure')
    for n in [1,2,3]:
        with pytest.raises(OSError):load_task(meta,n)
    assert not run_paths(key)['verification'].exists()


def test_verification_failure(isolated):
    key,meta=prepare('invalid_output')
    with pytest.raises(ValueError,match='row count'):verify_task(load_task(meta))
    assert not run_paths(key)['verification'].exists()
    with pytest.raises(FileNotFoundError):summary_task(key)


def test_timeout_simulation(isolated,monkeypatch):
    import src.pipeline as p
    def timeout(seconds):raise TimeoutError('simulated timeout')
    monkeypatch.setattr(p.time,'sleep',timeout)
    key,meta=prepare('timeout')
    with pytest.raises(TimeoutError):load_task(meta,1)
    assert verify_task(load_task(meta,2))['verification_passed']


def test_run_isolation(isolated):
    a=run_key('a');b=run_key('b')
    assert run_paths(a)['csv']!=run_paths(b)['csv']
    with pytest.raises(ValueError):run_paths('../escape')


def test_stale_success_invalidated(isolated):
    key,meta=prepare('normal');verify_task(load_task(meta));summary_task(key)
    with pytest.raises(OSError):load_task({**meta,'scenario':'permanent_failure'})
    assert not run_paths(key)['summary'].exists() and not run_paths(key)['verification'].exists()
