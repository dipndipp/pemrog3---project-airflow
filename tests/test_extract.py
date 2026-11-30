import pandas as pd
import pytest
from src.extract import read_csv,check_structure,extract_data
from src.contracts import RAW_COLUMNS


def test_read_preserves_identifiers(raw):
    assert raw.iloc[0]['Invoice']=='000101'
    assert raw.iloc[0]['StockCode']=='0007A'


def test_profile(raw):
    report=check_structure(raw)
    assert (report['rows'],report['columns'],report['duplicates'])==(12,8,1)


def test_missing(tmp_path):
    with pytest.raises(FileNotFoundError): read_csv(tmp_path/'missing.csv')


def test_empty(tmp_path):
    p=tmp_path/'empty.csv';p.write_text('')
    with pytest.raises(ValueError): read_csv(p)


def test_header_only():
    with pytest.raises(ValueError): check_structure(pd.DataFrame(columns=RAW_COLUMNS))


def test_bad_schema(raw):
    with pytest.raises(ValueError): check_structure(raw.drop(columns='Quantity'))


def test_duplicate_header(tmp_path):
    p=tmp_path/'duplicate.csv';p.write_text('Invoice,Invoice\na,b\n')
    with pytest.raises(ValueError,match='Duplicate'): read_csv(p)


def test_latin1(tmp_path):
    p=tmp_path/'latin.csv';p.write_bytes('Description\ncafé\n'.encode('latin-1'))
    assert read_csv(p).iloc[0,0]=='café'


def test_pickle_roundtrip(tmp_path,raw):
    p=tmp_path/'raw.csv';raw.to_csv(p,index=False)
    output=tmp_path/'interim/raw.pkl'
    assert extract_data(p,output)==str(output)
    pd.testing.assert_frame_equal(pd.read_pickle(output),read_csv(p))
