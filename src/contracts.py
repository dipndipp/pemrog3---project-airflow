"""Single source of truth for the raw and processed column contracts."""
from pathlib import Path
import os

ROOT = Path(os.getenv('PROJECT_DIR', Path(__file__).resolve().parents[1])).resolve()
RAW_COLUMNS = ['Invoice', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'Price', 'Customer ID', 'Country']
COLUMN_NAMES = dict(zip(RAW_COLUMNS, ['invoice_no', 'stock_code', 'description', 'quantity', 'invoice_date', 'unit_price', 'customer_id', 'country']))
OUTPUT_DTYPES = {'invoice_no':'string','stock_code':'string','description':'string','quantity':'int64','invoice_date':'datetime64[us]','unit_price':'float64','customer_id':'string','country':'string','total_amount':'float64','is_cancelled':'bool','is_return':'bool'}
OUTPUT_COLUMNS = list(OUTPUT_DTYPES)
NULLABLE = {'description','customer_id'}
REQUIRED_OUTPUT = [c for c in OUTPUT_COLUMNS if c not in NULLABLE]
SAMPLE_PATH = ROOT / 'data/raw/online_retail_II_sample.csv'
DEMO_PATH = ROOT / 'data/raw/demo_retail.csv'
