# Draft struktur laporan UAS (isi berdasarkan hasil aktual)

Mengikuti modul PROJECT UAS, bagian 1–6. Dokumen ini adalah kerangka, bukan laporan final atau klaim hasil Airflow.

## 1. Identitas proyek
Judul: Implementation of Apache Airflow for Retail ETL Monitoring, Error Handling and Recovery. Kelompok 4, Pemrograman 3. Isi nama anggota, kelas, tahun ajaran, tanggal pengumpulan.

## 2. Ringkasan proyek
Masalah: data ETL perlu validasi dan kegagalan proses perlu dideteksi serta ditangani. Solusi: sample 10%, file-based ETL, Airflow monitoring-first. Tools: pandas, Python, Docker, Airflow, pytest. Scope tanpa database retail.

## 3. Desain sistem
Masukkan diagram dari `../architecture/blueprint.md`. Jelaskan task dependencies, file handoff, XCom, retry policy, schedule harian dan trigger child summary. Jelaskan metadata DB internal.

## 4. Implementasi dan kode
Cuplikan sampling, extract, transform, load, verify, callback, DAG Params dan TriggerDagRunOperator. Jelaskan input/output masing-masing. Sertakan data dictionary dan aturan cleaning. Tunjukkan versi aktual runtime.

## 5. Hasil dan monitoring
Masukkan manifest sample asli; actual input/output rows dan audit; screenshot Graph/Grid/Log/XCom; durasi; hasil normal/failure/recovery; child run; CSV output dan report JSON. Gunakan `../experiments/results_template.csv`. Jelaskan metrik, denominator, expected vs actual. Pisahkan hasil pytest lokal dari hasil Airflow runtime. Jangan mengisi hasil belum diuji.

## 6. Evaluasi dan refleksi
Kendala, root cause, perbaikan, keterbatasan, pelajaran, potensi pengembangan. Bandingkan scope awal database dengan scope baru dan alasan feedback dosen. Jelaskan bahwa row sampling tidak menjamin invoice lengkap dan data historis bukan stream real-time.

## Lampiran refleksi individu (satu halaman per anggota)
- Kontribusi aktual dan bukti commit/hasil.
- Tantangan dan cara menyelesaikan.
- Pembelajaran teknis Airflow/ETL.
- Kolaborasi dan perbaikan yang dapat dilakukan.

Tidak ada pembagian tugas baru ditetapkan dalam paket ini. Isi pembagian tim setelah disepakati.
