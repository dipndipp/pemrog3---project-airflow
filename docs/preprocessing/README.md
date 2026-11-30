# Preprocessing contract

Core ETL bebas dependency Airflow. Urutan: `read_csv` → `check_structure` → `extract_data` (raw pickle path) → `transform_with_report` (clean DataFrame, audit dict) → `load_data` (atomic CSV) → `verify_output` (read-back verification).

```python
import pandas as pd
from src.extract import extract_data
from src.validate_transform import transform_with_report
from src.load import load_data
from src.verify import verify_output
raw_path = extract_data('data/raw/demo_retail.csv', 'data/interim/local_demo.pkl')
clean, audit = transform_with_report(pd.read_pickle(raw_path))
result = load_data(clean, 'data/processed/local_demo.csv')
verification = verify_output(result['output_path'], len(clean))
print(audit, verification)
```

Gunakan `python -m src.run_local --dataset demo` untuk pipeline lengkap dan isolasi run otomatis. `validate_and_transform(df)` tetap menyediakan interface DataFrame → DataFrame; `assess_data_quality(df)` memberi dictionary audit. Lihat `cleaning_rules.md`, `output_schema.md` dan `data_quality_report.md` untuk detail.
