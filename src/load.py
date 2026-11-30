"""PostgreSQL loading module for Online Retail II clean data.

Author: Kelompok 4 (Pipeline & Loading Module)
Reference: docs/preprocessing/output_schema.md
"""

import logging
import os
from pathlib import Path
from typing import Optional

import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

BASE_DIR = Path(os.getenv("PROJECT_DIR", Path(__file__).resolve().parents[1]))
DEFAULT_INPUT_PATH = Path(
    os.getenv("TRANSFORM_OUTPUT_PATH", BASE_DIR / "data" / "processed" / "retail_cleaned.pkl")
)
DEFAULT_TABLE = "online_retail_clean"

# PostgreSQL connection parameters (configurable via env vars)
POSTGRES_USER = os.getenv("POSTGRES_USER", "airflow")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "airflow")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres" if os.path.exists("/.dockerenv") else "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "airflow")

DEFAULT_DATABASE_URL = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)


def get_db_engine(database_url: Optional[str] = None):
    """Create SQLAlchemy engine using provided or default connection URL."""
    url = database_url or os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    return create_engine(url)


def init_target_table(engine, table_name: str = DEFAULT_TABLE) -> None:
    """Ensure destination table exists with correct column types and indexes."""
    statements = [
        f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id SERIAL PRIMARY KEY,
            invoice_no TEXT NOT NULL,
            stock_code TEXT NOT NULL,
            description TEXT,
            quantity BIGINT NOT NULL,
            invoice_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
            unit_price DOUBLE PRECISION NOT NULL,
            customer_id TEXT,
            country TEXT NOT NULL,
            total_amount DOUBLE PRECISION NOT NULL,
            is_cancelled BOOLEAN NOT NULL,
            is_return BOOLEAN NOT NULL,
            loaded_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
        )
        """,
        f"CREATE INDEX IF NOT EXISTS idx_{table_name}_invoice_no ON {table_name} (invoice_no)",
        f"CREATE INDEX IF NOT EXISTS idx_{table_name}_customer_id ON {table_name} (customer_id)",
        f"CREATE INDEX IF NOT EXISTS idx_{table_name}_invoice_date ON {table_name} (invoice_date)",
    ]
    with engine.begin() as conn:
        for stmt in statements:
            # Handle SQLite syntax variations if tested with sqlite
            if engine.dialect.name == "sqlite":
                stmt = stmt.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
                stmt = stmt.replace("WITHOUT TIME ZONE", "")
            conn.execute(text(stmt))
    logger.info("[LOAD] Table and indexes verified: %s", table_name)


def prepare_for_database(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare DataFrame for SQL insertion.
    
    Replaces pd.NA on nullable columns with None to ensure proper SQL NULL.
    """
    df_copy = df.copy()
    for col in ("description", "customer_id"):
        if col in df_copy.columns:
            df_copy[col] = df_copy[col].astype(object).where(df_copy[col].notna(), None)
    return df_copy


def load_data(
    df: Optional[pd.DataFrame] = None,
    input_path: Optional[str | Path] = None,
    table_name: str = DEFAULT_TABLE,
    database_url: Optional[str] = None,
    if_exists: str = "append",
    chunksize: int = 5000,
) -> int:
    """Load transformed retail DataFrame into PostgreSQL table.

    Args:
        df: Transformed DataFrame. If None, read from input_path.
        input_path: Path to pickled or parquet DataFrame.
        table_name: Name of target PostgreSQL table.
        database_url: SQLAlchemy connection URL.
        if_exists: 'append' or 'replace'.
        chunksize: Number of records to insert per batch.

    Returns:
        Number of inserted rows.
    """
    if df is None:
        target_path = Path(input_path or DEFAULT_INPUT_PATH)
        if not target_path.exists():
            raise FileNotFoundError(f"[LOAD] Input file not found: {target_path}")
        logger.info("[LOAD] Reading transformed dataset from %s", target_path)
        if target_path.suffix == ".parquet":
            df = pd.read_parquet(target_path)
        else:
            df = pd.read_pickle(target_path)

    if df.empty:
        logger.warning("[LOAD] Transformed DataFrame is empty. 0 rows loaded.")
        return 0

    logger.info("[LOAD] Preparing %d rows for PostgreSQL insertion", len(df))
    df_ready = prepare_for_database(df)

    engine = get_db_engine(database_url)
    init_target_table(engine, table_name)

    logger.info("[LOAD] Inserting records into table '%s' in chunks of %d...", table_name, chunksize)
    df_ready.to_sql(
        name=table_name,
        con=engine,
        if_exists=if_exists,
        index=False,
        chunksize=chunksize,
        method="multi",
    )
    logger.info("[LOAD] Successfully loaded %d records into PostgreSQL table '%s'", len(df_ready), table_name)
    return len(df_ready)


if __name__ == "__main__":
    load_data()
