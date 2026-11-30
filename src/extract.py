"""Read CSV, validate basic structure, profile, and export a raw pickle path."""
import argparse
import csv
import logging
from pathlib import Path
import pandas as pd
from .contracts import RAW_COLUMNS, SAMPLE_PATH, ROOT
from .io_utils import atomic_write

log = logging.getLogger(__name__)


def read_csv(path=SAMPLE_PATH):
    path = Path(path)
    for encoding in ('utf-8-sig', 'latin-1'):
        try:
            with path.open(encoding=encoding, newline='') as stream:
                header = next(csv.reader(stream), [])
            if not header:
                raise ValueError('Source CSV is empty')
            if len(header) != len(set(header)):
                raise ValueError('Duplicate source column labels')
            # Preserve identifiers and raw numeric spellings for exact validation.
            return pd.read_csv(path, encoding=encoding, dtype='string', keep_default_na=False, na_values=[''])
        except UnicodeDecodeError:
            if encoding == 'latin-1':
                raise
            log.warning('[EXTRACT] UTF-8 failed; fallback Latin-1')
        except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
            raise ValueError(f'Cannot parse source CSV: {path.name}') from exc
    raise RuntimeError('No supported encoding')


def check_structure(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError('Expected DataFrame')
    if df.empty:
        raise ValueError('Source contains no records')
    missing = sorted(set(RAW_COLUMNS) - set(df.columns))
    if missing or df.columns.has_duplicates:
        raise ValueError(f'Raw schema missing={missing}; duplicate labels={df.columns.has_duplicates}')
    return {'rows':len(df), 'columns':len(df.columns), 'dtypes':{str(k):str(v) for k,v in df.dtypes.items()}, 'missing':{str(k):int(v) for k,v in df.isna().sum().items()}, 'duplicates':int(df.duplicated().sum())}


def extract_data(path=SAMPLE_PATH, output_path=ROOT/'data/interim/retail_raw.pkl'):
    log.info('[EXTRACT] Reading %s', path)
    df = read_csv(path)
    info = check_structure(df)
    log.info('[EXTRACT] Profile: %s', info)
    output = atomic_write(output_path, lambda p: df.to_pickle(p))
    log.info('[EXTRACT] Saved raw artifact: %s', output)
    return str(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SAMPLE_PATH)
    parser.add_argument('--output', type=Path, default=ROOT/'data/interim/retail_raw.pkl')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    print(extract_data(args.source, args.output))

if __name__ == '__main__':
    main()
