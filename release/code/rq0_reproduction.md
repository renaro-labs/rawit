# RQ0 reproducibility — canonical 2026-11-29

## Status: PASS untuk canonical

`reports/rq0` sekarang berisi hasil **regenerasi resmi 2026-11-29** yang reproducible dari clean clone `sprint1-final` + environment lock:

- **Kode**: tag `sprint1-final` (commit final setelah regenerasi) / `scripts/run_rq0.py`
- **Dataset**: `dataset_v1` (`content_hash.panel=fceeecbf…`, `split_hash=411aec1a…`)
- **Environment**: Python **3.12.16**, LightGBM **4.7.0**, numpy **2.5.5**, pandas **3.1.1**, scipy **1.18.1**, scikit-learn **1.9.1**, pyarrow **26.0.1**
- **Output canonical**: 51 run, 867 baris `rq0_results.csv`, 345 baris `rq0_dm.csv`, 45 baris `rq0_feature_importance.csv` (45 fitur varian c)
- **Verifikasi**: hasil clean clone = canonical. Gate 1 tetap GO melalui kriteria 5b; 5a berubah menjadi tidak lulus (lihat `reports/rq0/REGENERATED_2026-11-29.md`).

## Cara reproduksi

```powershell
git clone --branch sprint1-final https://github.com/renaro-labs/rawit.git
cd rawit
# salin dataset_v1 ke data/processed/dataset_v1
python -m venv .venv
# Windows: .venv\Scripts\activate ; Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.lock.txt
$env:PYTHONPATH="$PWD\src"   # Windows PowerShell
python scripts\run_rq0.py
```

Bandingkan dengan `reports/rq0/rq0_results.csv` pada kunci `run_id/split_hash/variant/origin/horizon/seed/regime`. Angka canonical harus sama (toleransi floating-point kecil; ranking tidak berubah).

`requirements.lock.txt` adalah lock UTF-8 portabel: 18 paket, tanpa path build lokal. Sudah diuji di venv bersih Python 3.12.16 (`pip check` → no broken requirements). Untuk jalur penuh (torch/geopandas/rasterio), gunakan conda `environment.lock.yml` — pip lock sengaja hanya memuat core RQ0.

## Mengapa ada arsip 2026-11-25

`reports/rq0/archive_2026-11-25/` menyimpan angka historis. Angka itu **tidak reproducible**:

- Environment lock persis (Python 3.12.16/LightGBM 4.7.0/numpy 2.5.5/pandas 3.1.1) tetap berbeda.
- Pin kode lama `98d0ee1` (tag `rq0-2026-11-25`) + lock + Python 3.15 juga berbeda.
- Naive identik; LightGBM bergeser. Kandidat: snapshot data/hardware/untracked state 2026-11-25.

Perbandingan h=10 `all`:

| Varian | 2026-11-25 (arsip) | Pin `98d0ee1` | Canonical 2026-11-29 |
|---|---:|---:|---:|
| `a` | 6.481,95 | 6.660,84 | 6.664,40 |
| `b` | 7.155,26 | 6.918,67 | 6.976,50 |
| `c` | 7.094,37 | 6.874,41 | 6.857,20 |
| `naive_last` | 6.782,78 | 6.782,78 | 6.782,78 |
| `seasonal_naive` | 17.389,27 | 17.389,27 | 17.389,27 |

Detail pin: `release/code/rq0_pinned.md`. **Jangan** memakai arsip untuk klaim angka reproduce; gunakan canonical.

## Dampak Gate 1

- **5a** (ΔMAE ≥3%, c<b ≥2/3 origin): canonical **tidak lulus** (+1,71%; 1/3 origin). Arsip juga parsial (+0,85%; 2/3).
- **5b** (DM p<0,05 pada ≥1 rezim): **lulus** — `all` 0,0051; `dry` 0,0046; `el_nino` 0,0271; `normal` 0,0182.
- **Sanity `(a)`**: lulus 9/9 vs seasonal, 9/9 vs naive_last.
- **Feature importance**: 3 fitur `origin_*` di Top-20 (rank 12, 16, 19).

Gate 1 tetap **GO** melalui 5b; perubahan 5a dicatat di `reports/rq0/REGENERATED_2026-11-29.md` dan `reports/sprint1/06_eksperimen_dan_hasil.md`.
