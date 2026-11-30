"""CSV destination: strict column contract, no database, atomic replacement."""
import logging
import time
from pathlib import Path
import pandas as pd
from .contracts import OUTPUT_COLUMNS, OUTPUT_DTYPES, REQUIRED_OUTPUT
from .io_utils import atomic_write, sha256_file

log = logging.getLogger(__name__)


def validate_load_input(df):
    if not isinstance(df,pd.DataFrame):
        raise TypeError('Expected DataFrame')
    if df.empty or list(df.columns) != OUTPUT_COLUMNS:
        raise ValueError('Load input is empty or output schema mismatch')
    for c, dtype in OUTPUT_DTYPES.items():
        if str(df[c].dtype) != dtype:
            raise ValueError(f'Invalid dtype for {c}: {df[c].dtype}; expected {dtype}')
    if df[REQUIRED_OUTPUT].isna().any().any():
        raise ValueError('Required output field contains null')


def load_data(df, output_path):
    start = time.perf_counter()
    validate_load_input(df)
    path = Path(output_path)
    log.info('[LOAD] Writing %s rows to %s',len(df),path)
    atomic_write(path,lambda p: df.to_csv(p,index=False,encoding='utf-8',na_rep='',date_format='%Y-%m-%d %H:%M:%S.%f'))
    result = {'status':'success','loaded_rows':len(df),'output_columns':len(df.columns),'output_path':str(path),'sha256':sha256_file(path),'duration_seconds':round(time.perf_counter()-start,4)}
    log.info('[LOAD] %s',result)
    return result
