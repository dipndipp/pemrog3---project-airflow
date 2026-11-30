"""Unit tests for src/load.py module."""

import pandas as pd
import pytest
from sqlalchemy import create_engine, inspect

from src.load import init_target_table, load_data, prepare_for_database


@pytest.fixture
def sample_clean_df():
    """Create a small valid cleaned DataFrame matching the output schema."""
    return pd.DataFrame({
        "invoice_no": ["536365", "C536366"],
        "stock_code": ["85123A", "22633"],
        "description": ["WHITE HANGING HEART", None],
        "quantity": [6, -1],
        "invoice_date": pd.to_datetime(["2010-12-01 08:26:00", "2010-12-01 08:28:00"]),
        "unit_price": [2.55, 1.85],
        "customer_id": ["17850", None],
        "country": ["United Kingdom", "United Kingdom"],
        "total_amount": [15.30, -1.85],
        "is_cancelled": [False, True],
        "is_return": [False, True],
    })


def test_prepare_for_database_null_handling(sample_clean_df):
    """Ensure pd.NA and None on nullable fields are preserved as None."""
    sample_clean_df.loc[1, "customer_id"] = pd.NA
    prepared = prepare_for_database(sample_clean_df)
    assert prepared.loc[1, "customer_id"] is None
    assert prepared.loc[0, "customer_id"] == "17850"


def test_sqlite_fallback_loading(sample_clean_df, tmp_path):
    """Test loading functionality using an in-memory or SQLite database."""
    db_file = tmp_path / "test_retail.db"
    db_url = f"sqlite:///{db_file}"

    inserted = load_data(
        df=sample_clean_df,
        table_name="test_retail_clean",
        database_url=db_url,
        if_exists="replace",
    )
    assert inserted == 2

    # Verify table contents
    engine = create_engine(db_url)
    read_back = pd.read_sql_table("test_retail_clean", engine)
    assert len(read_back) == 2
    assert "invoice_no" in read_back.columns
    assert read_back.loc[0, "invoice_no"] == "536365"
