import pandas as pd
import pytest
from src.contracts import OUTPUT_DTYPES
from src.validate_transform import validate_schema,validate_and_transform,assess_data_quality


def test_schema_and_dtypes(clean):
    assert {k:str(v) for k,v in clean.dtypes.items()}==OUTPUT_DTYPES
    assert clean.shape==(9,11)


def test_immutability(raw):
    snapshot=raw.copy(deep=True);validate_and_transform(raw)
    pd.testing.assert_frame_equal(raw,snapshot)


def test_quality_audit(raw):
    q=assess_data_quality(raw)
    assert q['rejected_rows']==3 and q['output_rows']==9
    assert q['rejection_reasons']['negative_price']==1
    assert q['duplicate_raw_rows']==1


def test_preserve_duplicates(clean):
    assert clean.duplicated().sum()==1


def test_nullable(clean):
    assert clean.customer_id.isna().sum()==3
    assert clean.description.isna().sum()==1


def test_flags(clean):
    assert clean.is_return.sum()==2 and clean.is_cancelled.sum()==1
    row=clean[clean.invoice_no=='C000102'].iloc[0]
    assert row.total_amount==-5 and row.is_return and row.is_cancelled


def test_zero_price_and_quantity(clean):
    assert (clean.unit_price==0).sum()==2
    assert (clean.quantity==0).sum()==1


def test_id_and_whitespace(clean):
    r=clean[clean.invoice_no=='000108'].iloc[0]
    assert r.customer_id=='0013089' and r.description=='CARD'

@pytest.mark.parametrize('change',[lambda x:x.drop(columns='Quantity'),lambda x:x.assign(extra=1),lambda x:x.iloc[:0],lambda x:x.rename(columns={'Price':'Quantity'})])
def test_invalid_schema(raw,change):
    with pytest.raises(ValueError): validate_schema(change(raw))


def test_non_dataframe():
    with pytest.raises(TypeError): validate_schema([])

@pytest.mark.parametrize('value',['2.5','NaN','Infinity',str(2**63),'not a number'])
def test_invalid_quantity(raw,value):
    df=raw.iloc[[0]].copy();df.loc[:,'Quantity']=value
    with pytest.raises(ValueError,match='All records rejected'):validate_and_transform(df)

@pytest.mark.parametrize('value',['-1','NaN','inf','oops'])
def test_invalid_price(raw,value):
    df=raw.iloc[[0]].copy();df.loc[:,'Price']=value
    with pytest.raises(ValueError): validate_and_transform(df)

@pytest.mark.parametrize('value',['bad','2020-13-01 00:00:00','2020-01-01 00:00:00+01:00'])
def test_invalid_date(raw,value):
    df=raw.iloc[[0]].copy();df.loc[:,'InvoiceDate']=value
    with pytest.raises(ValueError): validate_and_transform(df)


def test_microseconds(raw):
    df=raw.iloc[[0]].copy();df.loc[:,'InvoiceDate']='2020-01-01 00:00:00.123456'
    assert validate_and_transform(df).iloc[0].invoice_date.microsecond==123456


def test_required_blank(raw):
    df=raw.iloc[[0]].copy();df.loc[:,'Country']=' '
    with pytest.raises(ValueError):validate_and_transform(df)


def test_overlap_count(raw):
    df=raw.iloc[[0]].copy();df.loc[:,'Price']='-1';df.loc[:,'Quantity']='bad'
    q=assess_data_quality(df)
    assert q['rejected_rows']==1 and sum(q['rejection_reasons'].values())==2
