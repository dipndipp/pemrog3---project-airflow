# Data dictionary — Online Retail II

Dataset: https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci. Historical online retail transaction rows, periode 2009–2011. Baseline full dataset project sebelumnya: 1.067.371 baris × 8 kolom. Scope V2: row-level random sample 10% tanpa replacement, seed 42, target 106.737 baris apabila sumber identik. Tidak menjamin setiap invoice lengkap; jangan gunakan sampel ini untuk market basket analysis atau estimasi penjualan populasi tanpa metodologi tambahan.

| Raw column | Makna | Raw read dtype | Kebijakan |
|---|---|---|---|
| Invoice | Identifier invoice; C prefix pembatalan | string | Wajib, pertahankan nol depan |
| StockCode | Identifier produk | string | Wajib, bukan numeric ID |
| Description | Deskripsi produk | string | Nullable |
| Quantity | Jumlah unit, dapat negatif | string → integer | Wajib |
| InvoiceDate | Waktu transaksi tanpa timezone | string → datetime | Wajib, ISO-like |
| Price | Harga satuan | string → float | Wajib, nonnegatif |
| Customer ID | Identifier pelanggan | string | Nullable, invalid → null |
| Country | Negara pelanggan | string | Wajib |

Satu baris adalah line item transaksi, bukan satu invoice unik. Full-row duplicates dicatat, bukan otomatis dihapus. Dataset demo sintetis sengaja berisi variasi kondisi untuk eksperimen terkontrol.
