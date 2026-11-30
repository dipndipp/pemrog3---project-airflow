"""Reusable task logic. Airflow wrappers pass small metadata, never a DataFrame via XCom."""
import logging
import time
from pathlib import Path
import pandas as pd
from .contracts import SAMPLE_PATH, DEMO_PATH
from .io_utils import run_paths, sha256_file, atomic_write, write_json, read_json
from .extract import extract_data
from .validate_transform import transform_with_report
from .load import load_data
from .verify import verify_output

log = logging.getLogger(__name__)
SCENARIOS = ('normal','missing_file','invalid_schema','partial_invalid','temporary_failure','permanent_failure','invalid_output','timeout')


def invalidate_reports(paths):
    # A rerun must not leave a stale success marker from an earlier attempt.
    for name in ('verification','summary'):
        paths[name].unlink(missing_ok=True)


def extract_task(key, dataset='sample', scenario='normal'):
    if dataset not in ('sample','demo') or scenario not in SCENARIOS:
        raise ValueError('Unknown dataset or scenario')
    paths = run_paths(key)
    invalidate_reports(paths)
    source = SAMPLE_PATH if dataset == 'sample' else DEMO_PATH
    if scenario == 'missing_file':
        # Isolated path; can copy a valid input here and clear failed task for recovery.
        source = paths['raw'].parent / 'missing_source.csv'
    log.info('[RUN] key=%s scenario=%s dataset=%s source=%s',key,scenario,dataset,source)
    path = extract_data(source,paths['raw'])
    df = pd.read_pickle(path)  # trusted local artifact only
    return {'run_key':key,'dataset':dataset,'scenario':scenario,'source_file':source.name,'source_sha256':sha256_file(source),'raw_rows':len(df),'raw_columns':len(df.columns),'raw_path':path}


def transform_task(meta):
    paths = run_paths(meta['run_key'])
    invalidate_reports(paths)
    df = pd.read_pickle(paths['raw'])
    if meta['scenario'] == 'invalid_schema':
        log.warning('[INJECTION] Removing Quantity from an in-memory copy')
        df = df.drop(columns=['Quantity'])
    elif meta['scenario'] == 'partial_invalid':
        log.warning('[INJECTION] Adding one invalid row in memory')
        bad = df.head(1).copy(); bad.loc[:, 'Price'] = '-999'
        df = pd.concat([df,bad],ignore_index=True)
    clean, audit = transform_with_report(df)
    atomic_write(paths['clean'],lambda p: clean.to_pickle(p))
    write_json(paths['audit'],audit)
    return {**meta,'input_rows':audit['input_rows'],'output_rows':len(clean),'rejected_rows':audit['rejected_rows'],'output_columns':len(clean.columns),'clean_path':str(paths['clean']),'audit_path':str(paths['audit'])}


def load_task(meta, attempt=1, timeout_sleep=70):
    paths = run_paths(meta['run_key'])
    invalidate_reports(paths)
    scenario = meta['scenario']
    log.info('[LOAD] Attempt %s; scenario=%s',attempt,scenario)
    if scenario == 'permanent_failure' or (scenario == 'temporary_failure' and attempt == 1):
        raise OSError('[INJECTION] Controlled write failure; no artifact modified')
    if scenario == 'timeout' and attempt == 1:
        log.warning('[INJECTION] Sleeping %s seconds; Airflow timeout is 60 seconds',timeout_sleep)
        time.sleep(timeout_sleep)
    df = pd.read_pickle(paths['clean'])
    if scenario == 'invalid_output':
        log.warning('[INJECTION] Exporting truncated candidate for verification failure')
        df = df.iloc[:-1].copy()
    result = load_data(df,paths['csv'])
    return {**meta,**result,'load_attempt':int(attempt)}


def verify_task(meta):
    paths = run_paths(meta['run_key'])
    invalidate_reports(paths)
    result = verify_output(paths['csv'],meta['output_rows'])
    if result['sha256'] != meta['sha256']:
        raise ValueError('Output changed after Load')
    write_json(paths['verification'],result)
    return {**meta,**result,'verification_path':str(paths['verification'])}


def summary_task(key):
    paths = run_paths(key)
    audit = read_json(paths['audit'])
    verification = read_json(paths['verification'])
    if not verification.get('verification_passed') or audit['output_rows'] != verification['actual_rows']:
        raise ValueError('No successful verified output')
    if sha256_file(paths['csv']) != verification['sha256']:
        raise ValueError('Verified CSV changed before reporting')
    report = {'run_key':key,'status':'success','input_rows':audit['input_rows'],'output_rows':audit['output_rows'],'rejected_rows':audit['rejected_rows'],'rejection_reasons':audit['rejection_reasons'],'output_columns':verification['output_columns'],'verification_passed':True,'output_path':str(paths['csv']),'sha256':verification['sha256']}
    write_json(paths['summary'],report)
    log.info('[SUMMARY] %s',report)
    return report
