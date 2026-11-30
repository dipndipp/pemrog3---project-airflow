"""Re-read the persisted CSV; verify schema, row count, types and business rules."""
import logging
import re
from pathlib import Path
import numpy as np
import pandas as pd
from .contracts import OUTPUT_COLUMNS, REQUIRED_OUTPUT
from .extract import read_csv
from .io_utils import sha256_file
from .validate_transform import _parse_quantity, _parse_invoice_date, _parse_price

log = logging.getLogger(__name__)


def verify_output(path, expected_rows):
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError('Output file missing or empty')
    df = read_csv(path)
    if list(df.columns) != OUTPUT_COLUMNS:
        raise ValueError('Output schema mismatch')
    if len(df) != expected_rows or expected_rows <= 0:
        raise ValueError(f'Output row count mismatch: expected={expected_rows}, actual={len(df)}')
    if df[REQUIRED_OUTPUT].isna().any().any() or any(df[c].str.strip().eq('').any() for c in REQUIRED_OUTPUT):
        raise ValueError('Required output field missing')
    quantity = _parse_quantity(df['quantity'])
    price = _parse_price(df['unit_price'])
    total = _parse_price(df['total_amount'])
    date = _parse_invoice_date(df['invoice_date'])
    if quantity.isna().any() or price.isna().any() or total.isna().any() or date.isna().any():
        raise ValueError('Invalid numeric or datetime output')
    if price.lt(0).any():
        raise ValueError('Negative unit_price in output')
    with np.errstate(over='ignore',invalid='ignore'):
        expected_total = quantity.astype('float64') * price
    if not np.isclose(total,expected_total,rtol=1e-12,atol=1e-9).all():
        raise ValueError('total_amount formula mismatch')
    for field, expected in [('is_cancelled',df['invoice_no'].str.upper().str.startswith('C')),('is_return',quantity.lt(0))]:
        if not df[field].isin(['True','False']).all() or not np.array_equal(df[field].eq('True').to_numpy(dtype=bool),expected.to_numpy(dtype=bool)):
            raise ValueError(f'{field} mismatch')
    result = {'verification_passed':True,'expected_rows':expected_rows,'actual_rows':len(df),'output_columns':len(df.columns),'negative_price_rows':0,'invalid_total_amount':0,'sha256':sha256_file(path)}
    log.info('[VERIFY] %s',result)
    return result
