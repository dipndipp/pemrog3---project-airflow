"""Run the same ETL functions locally (not an Airflow scheduler/retry test)."""
import argparse,json,logging,uuid
from .io_utils import run_key
from .pipeline import extract_task,transform_task,load_task,verify_task,summary_task,SCENARIOS


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',choices=['sample','demo'],default='demo')
    p.add_argument('--scenario',choices=SCENARIOS,default='normal')
    p.add_argument('--attempt',type=int,default=1)
    p.add_argument('--run-id',default=None)
    a=p.parse_args();logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
    key=run_key(a.run_id or f'local-{uuid.uuid4()}')
    print(f'RUN_KEY={key}',flush=True)
    meta=extract_task(key,a.dataset,a.scenario)
    meta=transform_task(meta);meta=load_task(meta,a.attempt);verify_task(meta)
    print(json.dumps(summary_task(key),indent=2))

if __name__=='__main__':
    main()
