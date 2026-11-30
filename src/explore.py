"""Print a sample profile without modifying data."""
import argparse,json
from .contracts import SAMPLE_PATH
from .extract import read_csv,check_structure
from .validate_transform import assess_data_quality

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',default=str(SAMPLE_PATH));a=p.parse_args()
    df=read_csv(a.source)
    print(json.dumps({'structure':check_structure(df),'quality':assess_data_quality(df)},indent=2))
