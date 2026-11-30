# Data Dictionary - Online Retail II

Sumber: `online_retail_II.csv` (hasil perhitungan langsung dari file, bukan estimasi).

- Jumlah baris: 1,067,371
- Jumlah kolom: 8
- Periode: 2009-12-01 07:45:00 sampai 2011-12-09 12:50:00

| Kolom | Tipe (pandas) | Keterangan | Missing | Nilai unik |
|---|---|---|---|---|
| Invoice | str | Nomor invoice; diawali "C" berarti pembatalan | 0 | 53,628 |
| StockCode | str | Kode produk | 0 | 5,305 |
| Description | str | Nama produk | 4,382 | 5,698 |
| Quantity | int64 | Jumlah barang per baris | 0 | 1,057 |
| InvoiceDate | str | Waktu transaksi | 0 | 47,635 |
| Price | float64 | Harga satuan | 0 | 2,807 |
| Customer ID | float64 | ID pelanggan | 243,007 | 5,942 |
| Country | str | Negara pelanggan | 0 | 43 |

## Catatan kualitas data (untuk Validate/Transform)

- Baris duplikat penuh: 34,335
- Invoice pembatalan (diawali "C"): 19,494 baris
- Quantity <= 0: 22,950 baris
- Price <= 0: 6,207 baris
- Customer ID kosong: 243,007 baris (22.8%)


## Data sampel yang dipakai pipeline

Pipeline tidak memakai seluruh data. `src/extract.py` mengambil sekitar 10% **invoice**
(bukan 10% baris), sehingga tiap invoice tetap utuh. Invoice dipilih lewat hash MD5 nomor
invoice, jadi hasilnya sama di laptop mana pun. Proporsi bisa diubah lewat env var
`SAMPLE_FRAC` (1.0 = data penuh). Angka di bawah dihitung dari `data/interim/retail_raw.pkl`.

- Jumlah baris: 112,455
- Jumlah invoice: 5,363
- Pelanggan unik: 2,249
- Negara: 30
- Periode: 2009-12-01 07:45:00 sampai 2011-12-09 12:20:00
- Missing `Description`: 407
- Missing `Customer ID`: 28,119 baris (25.0%)
- Baris duplikat penuh: 3,472
- Invoice pembatalan (diawali "C"): 1,972 baris
- Quantity <= 0: 2,314 baris
- Price <= 0: 662 baris

Catatan: angka absolut (total penjualan, jumlah baris) sekitar 10% dari data penuh. Gunakan
sampel untuk melihat pola (porsi per negara, tren bulanan), bukan untuk klaim angka toko
yang sebenarnya. Peringkat produk terlaris kurang stabil pada sampel.
