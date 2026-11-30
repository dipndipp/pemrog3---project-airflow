# Live showcase — Airflow Monitoring & Error Handling

## Storytelling (opening)
Dataset Online Retail II memiliki data historis transaksi dengan berbagai kondisi kualitas data. Kami mengambil 10% data agar mini project ringan dan eksperimen dapat diulang. ETL kami membaca CSV, memvalidasi dan mentransformasi data, menyimpan clean CSV dan memverifikasinya. Namun masalah utama yang ingin diselesaikan bukan kompleksitas penyimpanan: kami ingin mengetahui bagaimana pipeline berjalan, task mana yang gagal, penyebabnya, dan apakah gangguan sementara dapat dipulihkan. Karena itu kami fokus pada Airflow monitoring, logging, retry, timeout dan recovery.

## Urutan live demo (target 7–10 menit, siapkan run sebelumnya)
| Tahap | Apa yang ditunjukkan | Narasi |
|---|---|---|
| 1 | Dataset manifest, README, architecture | Sample 10%, tanpa retail DB; Airflow metadata DB hanya internal |
| 2 | `src/validate_transform.py`, output_schema | 8 raw → 11 clean columns; nullable, retain duplicates, flag retur/cancellation |
| 3 | DAG Graph dan source `dags/retail_etl_dag.py` | PythonOperator, dependency, params, retry config, trigger |
| 4 | E01 normal run, Grid, XCom, CSV | Bukti output dan jumlah record aktual |
| 5 | E03 invalid_schema | Task gagal; buka log dan jelaskan root cause serta downstream |
| 6 | E05 temporary_failure | Tunjukkan attempt pertama gagal, up_for_retry, attempt berikutnya sukses |
| 7 | E06 atau E07 pre-run | Failure callback atau verification failed meski file sudah ada |
| 8 | Summary DAG, processing_summary.json, evaluation | Inter-DAG trigger, bukti monitoring, evaluasi skenario |

Jangan live trigger seluruh eksperimen jika waktu singkat; jalankan sebelumnya, tampilkan Grid history. Normal dan temporary failure cocok live; timeout dapat ditunjukkan dari run sebelumnya.

## Expected evidence (belum hasil Airflow aktual)
- Screenshot DAG graph normal; output row count dan checksum.
- Grid perbandingan beberapa run success/failed.
- Task log exception untuk schema mismatch.
- Log attempt 1 dan 2 untuk recovery, callback event.
- Task duration, DAG duration, XCom metadata.
- Child DAG run dan JSON report.

## FAQ
- **Kenapa tanpa retail DB?** Modul membolehkan output CSV; fokus penilaian monitoring. Airflow tetap menggunakan metadata database internal.
- **Kenapa 10%?** Mengurangi volume, mempercepat iterasi; bukan penelitian representativitas populasi.
- **Kenapa dua DAG?** Memenuhi trigger antar-DAG dengan report sederhana, tanpa mengulang ETL.
- **Kenapa task fail dianggap eksperimen sukses?** Jika error sengaja diberikan, indikator keberhasilan eksperimen adalah deteksi dan state sesuai expected.
- **Kenapa retry tidak untuk semua task?** Kesalahan schema bersifat permanen sampai input diperbaiki; retry Load cocok untuk transient failure.
- **Apakah hasil final hanya CSV?** Tidak, CSV adalah data output; Airflow observability dan bukti eksperimen adalah deliverable utama.
