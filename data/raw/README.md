# Data input

- `demo_retail.csv`: fixture sintetis 12 baris untuk smoke test. Tidak berasal dari Kaggle.
- `online_retail_II.csv`: unduh sendiri dari https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci. Tidak disertakan.
- `online_retail_II_sample.csv`: dibuat oleh `python -m src.sampling --source data/raw/online_retail_II.csv --fraction 0.10 --seed 42`. Tidak disertakan karena sumber asli tidak tersedia.
- `online_retail_II_sample.manifest.json`: checksum, jumlah, seed, versi pandas. Bandingkan manifest antaranggota.

Jangan menamai data sintetis sebagai data sampel asli. Jangan commit dataset besar atau pickle. Hanya baca pickle yang dibuat sendiri dari pipeline internal.
