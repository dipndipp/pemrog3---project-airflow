# Output schema (CSV storage)

CSV header mengikuti urutan berikut. Tipe di bawah adalah tipe DataFrame sebelum export; CSV sendiri tidak menyimpan tipe data intrinsik.

| Column | Pandas dtype | Nullable | Makna |
|---|---|---|---|
| invoice_no | string | No | Invoice identifier |
| stock_code | string | No | Product identifier |
| description | string | Yes | Product description |
| quantity | int64 | No | Signed units |
| invoice_date | datetime64[us] | No | Naive timestamp |
| unit_price | float64 | No | Nonnegative unit price |
| customer_id | string | Yes | Customer identifier |
| country | string | No | Country |
| total_amount | float64 | No | quantity × unit_price |
| is_cancelled | bool | No | Invoice prefix C, case insensitive |
| is_return | bool | No | quantity < 0 |

Export UTF-8, no index, null optional fields = empty field, date format `%Y-%m-%d %H:%M:%S.%f`, boolean `True`/`False`. Re-read verification checks order, row count, required fields, numeric/datetime compatibility, nonnegative price, signed total formula with tolerance and flags. `sha256` checks file unchanged between tasks. No DB metadata columns required.

Illustrative synthetic row:
```csv
invoice_no,stock_code,description,quantity,invoice_date,unit_price,customer_id,country,total_amount,is_cancelled,is_return
C000102,0007A,GLASS MUG,-2,2009-12-01 08:00:00.000000,2.5,,United Kingdom,-5.0,True,True
```
