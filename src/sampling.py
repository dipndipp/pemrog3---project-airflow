"""Create an offline, reproducible 10% sample from the original Online Retail II CSV."""
import argparse
from pathlib import Path
import pandas as pd
from .contracts import SAMPLE_PATH, RAW_COLUMNS
from .extract import read_csv, check_structure
from .io_utils import atomic_write, sha256_file, write_json


def sample_data(source, output=SAMPLE_PATH, fraction=0.10, seed=42):
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise ValueError('Never overwrite the original dataset')
    if not 0 < fraction <= 1:
        raise ValueError('fraction must be in (0,1]')
    df = read_csv(source)
    check_structure(df)
    if set(df.columns) != set(RAW_COLUMNS):
        raise ValueError('Unexpected columns in source')
    n = round(len(df) * fraction)
    if n < 1:
        raise ValueError('Sample would be empty')
    # Sort by source position to retain original sequence of selected rows.
    sample = df.sample(n=n, random_state=seed).sort_index().reset_index(drop=True)
    atomic_write(output, lambda p: sample.to_csv(p, index=False, encoding='utf-8'))
    manifest = {'source_file':source.name,'source_sha256':sha256_file(source),'source_rows':len(df),'sample_file':output.name,'sample_sha256':sha256_file(output),'sample_rows':len(sample),'fraction':fraction,'seed':seed,'method':'row-level random without replacement; source order restored','pandas_version':pd.__version__}
    write_json(output.with_suffix('.manifest.json'), manifest)
    return manifest


def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=SAMPLE_PATH)
    parser.add_argument('--fraction', type=float, default=.10)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(sample_data(args.source,args.output,args.fraction,args.seed),indent=2))

if __name__ == '__main__':
    main()
