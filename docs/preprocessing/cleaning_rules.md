# Cleaning rules

| Kondisi | Perlakuan | Justifikasi |
|---|---|---|
| Input bukan DataFrame, kosong, schema tidak tepat, label ganda | Fatal exception | Tidak ada kontrak input yang valid |
| Invoice, StockCode, Country kosong/NUL | Reject row | Identifier dan country wajib |
| Text whitespace | Trim | Standardisasi |
| Description kosong/NUL | Null | Informasi opsional |
| Customer ID kosong, invalid, all-zero | Null | Informasi transaksi lain tetap berguna |
| Customer ID dengan `.0` | Hapus suffix desimal nol | Identifier bukan float; leading zeros dipertahankan |
| Quantity pecahan, overflow int64, nonfinite, invalid | Reject row | Jumlah unit wajib integer |
| Quantity negatif atau nol | Retain | Koreksi/retur atau kondisi sumber, bukan otomatis invalid |
| Price negatif | Reject row | Kebijakan lab; tidak mengklaim alasan bisnis final |
| Price nol | Retain | Tidak otomatis invalid |
| Price invalid/nonfinite | Reject row | Tidak dapat dihitung |
| InvoiceDate invalid, timezone-aware, >6 digit fraksi | Reject row | Kontrak timestamp naive mikrodetik |
| Total amount nonfinite | Reject row | Hindari overflow |
| Full-row duplicates | Audit dan retain | Tidak ada ID unik line item |
| Invoice C prefix | Retain, flag is_cancelled | Informasi pembatalan |
| Semua row ditolak | Fatal exception | Tidak ada output layak |

Counts alasan dapat overlap, `rejected_rows` menghitung row yang ditolak sekali. `is_return` adalah indikator quantity negatif, bukan label retur terverifikasi. `total_amount` bertanda, tidak otomatis sama dengan revenue bersih. `float64` digunakan untuk lab, bukan presisi uang production. Dataset mentah tidak dimodifikasi. CSV menyimpan representasi teks, tipe dipulihkan/validasi saat dibaca.
