import pytest
from src.load import load_data
from src.verify import verify_output
from src.extract import read_csv


def test_valid(tmp_path,clean):
    p=tmp_path/'out.csv';load_data(clean,p)
    assert verify_output(p,9)['verification_passed']


def test_wrong_count(tmp_path,clean):
    p=tmp_path/'out.csv';load_data(clean.iloc[:-1],p)
    with pytest.raises(ValueError,match='row count'):verify_output(p,9)


def test_missing_file(tmp_path):
    with pytest.raises(ValueError,match='missing'):verify_output(tmp_path/'no.csv',9)

@pytest.mark.parametrize('column,value,match',[('unit_price','-1','Negative'),('total_amount','99','formula'),('is_return','True','is_return'),('invoice_date','bad','datetime')])
def test_tampered_output(tmp_path,clean,column,value,match):
    p=tmp_path/'out.csv';load_data(clean,p);df=read_csv(p);df.loc[0,column]=value;df.to_csv(p,index=False)
    with pytest.raises(ValueError,match=match):verify_output(p,9)


def test_bad_schema(tmp_path,clean):
    p=tmp_path/'out.csv';load_data(clean,p);read_csv(p).drop(columns='country').to_csv(p,index=False)
    with pytest.raises(ValueError,match='schema'):verify_output(p,9)
