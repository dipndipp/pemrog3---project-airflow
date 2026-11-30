# Data quality report — baseline versus V2

Angka historis berikut berasal dari hasil preprocessing project sebelumnya yang dibahas tim (belum dihitung ulang pada paket ini): full dataset 1.067.371 raw, 1.067.366 clean, 5 negative price rows disaring. Pada V2 kita memakai sampel 10%; angka full dataset **bukan** expected jumlah rejected sampel.

| Metric | Demo sintetis aktual | Sampel asli 10% |
|---|---:|---|
| Raw rows | 12 | 106.737 jika original 1.067.371 |
| Raw columns | 8 | 8 |
| Raw missing Customer ID | 2 | Belum diukur |
| Raw missing Description | 1 | Belum diukur |
| Raw duplicate rows | 1 | Belum diukur |
| Negative quantity | 2 | Belum diukur |
| Cancellation rows | 1 | Belum diukur |
| Zero price | 2 | Belum diukur |
| Rejected rows | 3 | Belum diukur |
| Output rows | 9 | Input minus unique rejected rows |
| Output columns | 11 | 11 |

Demo: satu harga negatif, satu quantity pecahan, satu invalid date ditolak. Customer ID invalid menjadi null, sehingga missing customer retained = 3. Duplikat dan retur dipertahankan. Untuk sampel asli, jalankan `python -m src.explore --source data/raw/online_retail_II_sample.csv` dan gunakan audit JSON tiap run sebagai evidence. Simpan actual result, jangan mengisi angka asumsi.
