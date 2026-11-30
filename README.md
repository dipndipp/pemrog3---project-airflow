# Online Retail II — Airflow Monitoring & Error Handling Lab (V2)

**UAS Pemrograman 3 | Kelompok 4 | Scope monitoring-first**

Project ini menggunakan ETL sederhana untuk mengevaluasi Apache Airflow: status task, dependency, logs, execution history, duration, retry, timeout, failure callback, recovery, scheduling dan trigger antar-DAG. Dataset transaksi retail hanya media eksperimen; output utama akademik adalah bukti monitoring dan penanganan kegagalan. Tidak ada database transaksi retail atau data warehouse. PostgreSQL di Docker hanya digunakan sebagai metadata internal Airflow untuk LocalExecutor.

## 1. Status dan batasan paket

- Implementasi standalone yang mengikuti kontrak 8 kolom raw → 11 kolom clean dari project sebelumnya. Source GitHub upstream tidak dapat diambil ulang pada saat pembuatan paket; kode di sini adalah reimplementasi, bukan salinan persis branch `dev`. Review diff sebelum menggabungkan dengan repo tim.
- CSV asli Kaggle tidak tersedia pada pembuat paket. **Sampel asli 10% tidak disertakan**; script `src/sampling.py` membuatnya dari file asli yang Anda unduh. `demo_retail.csv` adalah 12 baris **sintetis**, bukan data asli atau sampling 10%.
- Pengujian Python lokal dan smoke test demo berhasil; lihat `docs/experiments/local_test_results.md`. Docker/Airflow belum dijalankan di lingkungan pembuat paket (Docker dan Airflow tidak tersedia). Semua hasil UI/DAG live di dokumentasi adalah expected, bukan hasil terverifikasi.
- Airflow 2.10.5 dipilih untuk API yang stabil dan UI Graph/Grid yang familiar; bukan klaim versi terbaru. Stack hanya untuk lab lokal, bukan deployment production.

## 2. Arsitektur

```mermaid
flowchart LR
    A[Original CSV] --> B[Offline random sample 10%]
    B --> E[extract_data]
    E --> T[validate_transform]
    T --> L[load_csv]
    L --> V[verify_output]
    V --> X[trigger_summary]
    X --> S[retail_summary DAG]
    L --> C[Clean CSV per run]
    S --> J[Processing summary JSON]
```

DAG utama `retail_etl_monitoring`: empat task ETL/verification dan satu trigger task. DAG lanjutan `retail_summary`: satu task laporan. Seluruh task dependency normal menggunakan `all_success`. Airflow menyimpan status, log dan riwayat; metadata antar-task dikirim melalui XCom berupa dictionary kecil. DataFrame disimpan sebagai pickle internal pada shared folder, bukan melalui XCom. Seluruh output per run terisolasi berdasarkan hash run ID.

## 3. Struktur dan navigasi

| Lokasi | Fungsi |
|---|---|
| `src/sampling.py` | Sampling offline fixed seed dan manifest checksum |
| `src/extract.py`, `src/explore.py` | Reader, profiling, raw pickle, analisis kualitas |
| `src/validate_transform.py` | Validation, audit, cleaning, transformation |
| `src/load.py`, `src/verify.py` | CSV atomic export dan re-read verification |
| `src/contracts.py`, `src/io_utils.py` | Schema, path, checksum, atomic write |
| `src/pipeline.py` | Task logic dan controlled failure injection |
| `src/monitoring.py` | Failure/retry callbacks |
| `src/run_local.py` | Smoke test tanpa Airflow |
| `dags/` | DAG utama dan summary DAG |
| `tests/` | Unit dan integration-style tests lokal tanpa Airflow |
| `data/` | Dataset, intermediate, processed, reports |
| `docs/` | Panduan arsitektur, pengolahan, eksperimen, laporan dan demo |
| `Dockerfile`, `docker-compose.yml` | Airflow image, LocalExecutor, metadata database, webserver, scheduler |

## 4. Setup lokal (Windows PowerShell)

Ekstrak ZIP, masuk root `retail-airflow-v2` (folder yang berisi README). Python 3.12 atau 3.13 diperlukan untuk pengujian lokal. Airflow hanya berjalan di Docker Linux, tidak perlu dipasang langsung di Windows.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m src.run_local --dataset demo
```

Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt`, `python -m pytest -v`, `python -m src.run_local --dataset demo`.

Demo sintetis: 12 × 8 → 9 × 11, 3 rejected (harga negatif, quantity pecahan, tanggal invalid). Output memuat RUN_KEY dan lokasi CSV. Ini membuktikan logika Python saja, bukan Airflow scheduling/retry.

## 5. Menyiapkan dataset asli 10%

1. Unduh CSV `online_retail_II.csv` dari https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci (gunakan file CSV, bukan XLSX).
2. Letakkan pada `data/raw/online_retail_II.csv`.
3. Jalankan sekali (di luar DAG):

```powershell
.\.venv\Scripts\python.exe -m src.sampling --source data/raw/online_retail_II.csv --fraction 0.10 --seed 42
.\.venv\Scripts\python.exe -m src.explore --source data/raw/online_retail_II_sample.csv
.\.venv\Scripts\python.exe -m src.run_local --dataset sample
```

Script menghasilkan `data/raw/online_retail_II_sample.csv` serta `online_retail_II_sample.manifest.json`. Jika input asli 1.067.371 baris, expected 106.737 baris. Jumlah clean rows, missing values, flags dan rejected rows harus dihitung dari sampel nyata, bukan diasumsikan 10% dari statistik full dataset. Seed yang sama reproducible untuk sumber, versi pandas dan urutan baris yang sama. File original/sampel tidak di-commit; bagikan lewat kanal yang disepakati atau hasilkan ulang dan bandingkan checksum manifest.

**Alternatif sampling melalui Docker:** setelah build/start, jalankan `docker compose exec airflow-scheduler python -m src.sampling --source /opt/airflow/project/data/raw/online_retail_II.csv`. Mount data sama dengan host.

## 6. Setup Airflow Docker

Install Docker Desktop / Docker Engine dan Docker Compose v2. Siapkan setidaknya sekitar 4 GB RAM tersedia untuk Docker (6–8 GB lebih nyaman); ruang disk untuk image dan metadata. Pastikan port 8080 bebas atau ubah `AIRFLOW_PORT`.

Windows:

```powershell
Copy-Item .env.example .env
# Ubah password admin dan secret key di .env jika diperlukan.
docker compose config --quiet
docker compose build
docker compose up airflow-init
docker compose up -d
docker compose ps
docker compose exec airflow-scheduler airflow dags list-import-errors
docker compose exec airflow-scheduler airflow dags list
```

Linux: `cp .env.example .env` lalu ganti `AIRFLOW_UID=50000` dengan UID user dari `id -u`. Pastikan folder `data/` dan `logs/` dapat ditulis user tersebut. Jangan menggunakan chmod 777 sebagai solusi default.

Expected: `airflow-db`, `airflow-webserver`, `airflow-scheduler` healthy setelah startup; `airflow-init` exited (0). Dua DAG muncul dan tidak ada import errors. Buka http://localhost:8080 dengan username/password dari `.env` (template: airflow/airflow, hanya lab lokal). PostgreSQL metadata tidak dipublikasikan ke host.

## 7. Menjalankan skenario melalui UI

1. Unpause `retail_summary` terlebih dahulu. Unpause `retail_etl_monitoring` setelah sampel asli tersedia; untuk demo saja, perhatikan schedule normal menggunakan `sample` sehingga run terjadwal dapat gagal jika sampel belum disiapkan. Bila hanya memakai demo, gunakan manual trigger dengan `dataset=demo` dan abaikan/jangan klaim run terjadwal tanpa sampel sebagai sukses.
2. Buka DAG utama dan klik **Trigger DAG**. Pilih `dataset=demo` untuk smoke test, atau `sample` untuk eksperimen utama. Pilih `scenario=normal`.
3. Periksa Grid, Graph, task logs, task duration, XCom dan status masing-masing task. `trigger_summary` memulai DAG kedua hanya setelah verification sukses.
4. Buka `retail_summary` dan run yang dipicu. Task summary menghasilkan JSON setelah memeriksa hasil verified. Parent tidak menunggu child (`wait_for_completion=False`), jadi status parent success sendiri tidak menjamin summary success; periksa dua DAG.
5. Ulangi dengan parameter scenario dari matriks eksperimen. Jangan mengubah source CSV asli untuk simulasi.

CLI PowerShell (bila quoting JSON bermasalah di Windows, gunakan UI):

```powershell
docker compose exec airflow-scheduler airflow dags unpause retail_summary
docker compose exec airflow-scheduler airflow dags unpause retail_etl_monitoring
docker compose exec airflow-scheduler airflow dags trigger retail_etl_monitoring --conf '{"dataset":"sample","scenario":"normal"}'
```

Schedule: `0 8 * * *` Asia/Jakarta, catchup false, max_active_runs 1. Daily run memakai dataset sample dan scenario normal. Load retry 2 kali (3 attempts total), delay 10 detik, execution_timeout 60 detik. Task lain tidak di-retry karena error input/verifikasi memerlukan investigasi.

## 8. Output per run

```text
data/interim/<run_key>/retail_raw.pkl
data/interim/<run_key>/retail_clean.pkl
data/processed/<run_key>/retail_clean.csv
data/reports/<run_key>/quality_audit.json
data/reports/<run_key>/verification.json
data/reports/<run_key>/processing_summary.json
data/reports/<run_key>/events/*.json
```

Run key = 24 hex pertama SHA-256 dari run ID. Lihat XCom task extract/verify untuk menemukan key. CSV baru dianggap valid jika verification.json ada, lulus, dan checksum sesuai. Scenario invalid_output sengaja menghasilkan candidate CSV terpotong tanpa verification/summary. Callback event files bersifat best-effort; sumber bukti utama tetap Airflow task state dan log. Callback error sendiri dicatat di scheduler logs.

## 9. Troubleshooting & shutdown

- `docker compose logs airflow-init`: jika init tidak exited 0, periksa credential, database health dan permission.
- `docker compose logs -f airflow-scheduler`: import error, callback error, task scheduling.
- `docker compose exec airflow-scheduler airflow dags list-import-errors`: DAG import check.
- FileNotFoundError saat normal: buat sampel asli atau pilih demo. Periksa `docker compose exec airflow-scheduler ls -l /opt/airflow/project/data/raw`.
- `PermissionError`: periksa UID dan izin data/logs host; jangan menghapus volume sembarangan.
- Summary DAG tidak jalan: pastikan unpaused, parent trigger task success, child run terlihat di Grid.
- Jika Load timeout pada run normal di mesin lambat, ukur durasi aktual dan sesuaikan timeout; gunakan timeout scenario dengan sleep lebih panjang daripada timeout yang dipilih.
- `docker compose down` menghentikan stack, named volume metadata tetap ada. Jangan memakai `down -v` kecuali memang ingin menghapus riwayat Airflow. CSV output ada di host dan tidak dipindahkan otomatis melalui GitHub.

## 10. Dokumentasi dan referensi

- `docs/architecture/blueprint.md`: keputusan scope, dependency dan kontrak.
- `docs/preprocessing/`: data dictionary, aturan cleaning, output schema, laporan kualitas, testing.
- `docs/experiments/experiment_plan.md`: skenario, langkah, evidence, metrik dan template hasil.
- `docs/showcase/demo_script.md`: urutan live demo dan storytelling.
- `docs/report/report_outline.md`: template laporan dan refleksi (isi hasil nyata setelah demo).
- Airflow 2.10.5 Docker: https://airflow.apache.org/docs/apache-airflow/2.10.5/howto/docker-compose/index.html
- Params: https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/params.html
- Tasks: https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html
- DAG runs: https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html
