"""Validate, audit, clean and transform raw retail records without mutating input."""
import logging
from decimal import Decimal, InvalidOperation
import numpy as np
import pandas as pd
from .contracts import RAW_COLUMNS, COLUMN_NAMES, OUTPUT_DTYPES

log = logging.getLogger(__name__)


def validate_schema(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError('Expected pandas DataFrame')
    if df.empty:
        raise ValueError('Raw DataFrame is empty')
    missing = sorted(set(RAW_COLUMNS) - set(df.columns))
    unexpected = sorted(str(c) for c in set(df.columns) - set(RAW_COLUMNS))
    if df.columns.has_duplicates or missing or unexpected:
        raise ValueError(f'Raw schema mismatch: missing={missing}, unexpected={unexpected}, duplicate_labels={df.columns.has_duplicates}')


def _trim_text(s):
    s = s.astype('string').str.strip()
    return s.mask(s.eq('') | s.str.contains('\x00', regex=False, na=False))


def _parse_integer(value):
    if pd.isna(value) or isinstance(value, (bool, np.bool_)):
        return None
    try:
        num = Decimal(str(value).strip())
        if not num.is_finite() or num != num.to_integral_value() or not -(2**63) <= num <= 2**63-1:
            return None
        return int(num)
    except (InvalidOperation, ValueError, OverflowError):
        return None


def _parse_quantity(s):
    return pd.Series(pd.array([_parse_integer(x) for x in s], dtype='Int64'), index=s.index)


def _parse_price(s):
    numeric = pd.to_numeric(s, errors='coerce').astype('float64')
    return numeric.where(np.isfinite(numeric))


def _parse_invoice_date(s):
    text = _trim_text(s)
    # Naive timestamps only, microsecond precision; no timezone conversion.
    valid = text.str.fullmatch(r'\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?', na=False)
    return pd.to_datetime(text.where(valid), format='ISO8601', errors='coerce').astype('datetime64[us]')


def _prepare_rows(df):
    prepared = pd.DataFrame(index=df.index)
    for c in ('Invoice','StockCode','Description','Country'):
        prepared[c] = _trim_text(df[c])
    customer = _trim_text(df['Customer ID']).str.replace(r'\.0+$','',regex=True)
    prepared['Customer ID'] = customer.where(customer.str.fullmatch(r'\d+',na=False) & customer.str.contains(r'[1-9]',na=False))
    prepared['Quantity'] = _parse_quantity(df['Quantity'])
    prepared['Price'] = _parse_price(df['Price'])
    prepared['InvoiceDate'] = _parse_invoice_date(df['InvoiceDate'])
    issues = pd.DataFrame(index=df.index)
    for c in ('Invoice','StockCode','Country'):
        issues[f'missing_{c}'] = prepared[c].isna()
    issues['invalid_or_missing_quantity'] = prepared['Quantity'].isna()
    issues['invalid_or_missing_price'] = prepared['Price'].isna()
    issues['invalid_or_missing_invoice_date'] = prepared['InvoiceDate'].isna()
    issues['negative_price'] = prepared['Price'].lt(0).fillna(False)
    with np.errstate(over='ignore',invalid='ignore'):
        total = prepared['Quantity'].astype('float64') * prepared['Price']
    issues['non_finite_total'] = prepared['Quantity'].notna() & prepared['Price'].notna() & ~np.isfinite(total)
    return prepared[RAW_COLUMNS], issues.astype(bool)


def _quality_report(raw, prepared, issues):
    rejected = issues.any(axis=1)
    retained = prepared.loc[~rejected]
    def count(mask): return int(mask.fillna(False).sum())
    cancellation = prepared['Invoice'].str.upper().str.startswith('C',na=False)
    return {
        'input_rows':len(raw),'input_columns':len(raw.columns),
        'missing_raw':{c:int(raw[c].isna().sum()) for c in RAW_COLUMNS},
        'duplicate_raw_rows':int(raw.duplicated().sum()),
        'quantity_negative':count(prepared['Quantity'].lt(0)),
        'quantity_zero':count(prepared['Quantity'].eq(0)),
        'price_negative':count(prepared['Price'].lt(0)),
        'price_zero':count(prepared['Price'].eq(0)),
        'cancellation_rows':count(cancellation),
        'rejected_rows':int(rejected.sum()),'output_rows':len(retained),
        'rejection_reasons':{c:int(issues[c].sum()) for c in issues},
        'missing_retained':{c:int(retained[c].isna().sum()) for c in ('Customer ID','Description')},
        'notes':'Reason counts can overlap; rejected_rows counts each rejected row once. Raw duplicates are audited, not removed.'}


def assess_data_quality(df):
    validate_schema(df)
    prepared, issues = _prepare_rows(df)
    return _quality_report(df, prepared, issues)


def _clean_rows(prepared, issues):
    result = prepared.loc[~issues.any(axis=1)].copy().reset_index(drop=True)
    if result.empty:
        raise ValueError('All records rejected by cleaning rules')
    result['Quantity'] = result['Quantity'].astype('int64')
    return result


def clean_data(df):
    validate_schema(df)
    return _clean_rows(*_prepare_rows(df))


def transform_data(df):
    result = df.rename(columns=COLUMN_NAMES).copy()
    result['total_amount'] = result['quantity'].astype('float64') * result['unit_price']
    result['is_cancelled'] = result['invoice_no'].str.upper().str.startswith('C',na=False)
    result['is_return'] = result['quantity'].lt(0)
    return result[list(OUTPUT_DTYPES)].astype(OUTPUT_DTYPES)


def transform_with_report(df):
    log.info('[VALIDATE] Checking raw schema')
    validate_schema(df)
    prepared, issues = _prepare_rows(df)
    report = _quality_report(df, prepared, issues)
    log.info('[QUALITY] %s', report)
    if report['rejected_rows']:
        log.warning('[CLEAN] Rejected %s rows: %s',report['rejected_rows'],report['rejection_reasons'])
    result = transform_data(_clean_rows(prepared, issues))
    log.info('[TRANSFORM] Output: %s rows, %s columns',len(result),len(result.columns))
    return result, report


def validate_and_transform(df):
    return transform_with_report(df)[0]
