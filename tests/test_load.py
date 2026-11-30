import pytest
from src.load import load_data
from src.io_utils import atomic_write,sha256_file
from src.extract import read_csv


def test_load_csv(tmp_path,clean):
    p=tmp_path/'nested/output.csv';r=load_data(clean,p)
    assert r['loaded_rows']==9 and r['output_columns']==11
    assert list(read_csv(p).columns)==list(clean.columns)


def test_reload_same_data(tmp_path,clean):
    p=tmp_path/'output.csv';load_data(clean,p);digest=sha256_file(p);load_data(clean,p)
    assert sha256_file(p)==digest and len(read_csv(p))==9


def test_atomic_failure(tmp_path):
    p=tmp_path/'out.csv';p.write_text('original')
    def fail(temp):
        temp.write_text('partial');raise OSError('simulated failure')
    with pytest.raises(OSError):atomic_write(p,fail)
    assert p.read_text()=='original' and list(tmp_path.iterdir())==[p]


def test_empty(tmp_path,clean):
    with pytest.raises(ValueError):load_data(clean.iloc[:0],tmp_path/'out.csv')


def test_bad_columns(tmp_path,clean):
    with pytest.raises(ValueError):load_data(clean.drop(columns='quantity'),tmp_path/'out.csv')


def test_bad_dtype(tmp_path,clean):
    clean=clean.assign(quantity=clean.quantity.astype(float))
    with pytest.raises(ValueError,match='dtype'):load_data(clean,tmp_path/'out.csv')
