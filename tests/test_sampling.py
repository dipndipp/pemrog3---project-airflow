from src.sampling import sample_data
from src.io_utils import sha256_file
import pytest


def test_reproducible_sampling(tmp_path,raw):
    src=tmp_path/'original.csv';raw.to_csv(src,index=False)
    a=sample_data(src,tmp_path/'a.csv',.5,42);b=sample_data(src,tmp_path/'b.csv',.5,42)
    assert a['sample_rows']==6 and a['sample_sha256']==b['sample_sha256']
    assert a['source_sha256']==sha256_file(src)
    assert (tmp_path/'a.manifest.json').exists()


def test_refuse_overwrite(tmp_path):
    p=tmp_path/'a.csv'
    with pytest.raises(ValueError,match='overwrite'):sample_data(p,p)


def test_invalid_fraction(tmp_path):
    with pytest.raises(ValueError):sample_data(tmp_path/'a.csv',tmp_path/'b.csv',0)
