# Ringkasan RQ0 — canonical (regenerasi 2026-11-29)

> **Status:** Canonical RQ0 setelah regenerasi resmi 2026-11-29. Angka 2026-11-25 diarsipkan di `archive_2026-11-25/` karena tidak reproducible dari snapshot kode/data/env yang tersedia.
>
> **Kode:** `sprint1-final` (`ac136a2`), `scripts/run_rq0.py` · **Dataset:** `dataset_v1` (`content_hash.panel = fceeecbf…`, `split_hash = 411aec1a…`) · **Protokol:** `protocol-v1`
> **Environment:** Python 3.12.16, LightGBM 4.7.0, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1, pyarrow 26.0.1
> **Run:** 51 run (6 naive + 45 LightGBM) · **Seed:** 0–4 · **Horizon:** 5/10/20 · **Horizon utama:** 10

## 1. Fitur dan varian

| Varian | Jumlah fitur | Isi |
|---|---:|---|
| `(a)` | **19** | Harga as-of + kalender |
| `(b)` | **34** | `(a)` + 15 fitur iklim lokal |
| `(c)` | **45** | `(b)` + 11 fitur iklim wilayah asal pemasok (BPS mask) |

## 2. Hasil `h=10`, regime `all`

| Origin | `seasonal_naive` | `naive_last` | `(a)` | `(b)` | `(c)` | Δ (c vs b) |
|---|---:|---:|---:|---:|---:|---:|
| O1 | 19.444,69 | 6.114,37 | 6.027,00 ± 18,56 | 6.957,60 ± 56,01 | 6.576,01 ± 85,63 | **+5,48%** |
| O2 | 16.723,75 | 6.762,44 | 6.701,77 ± 23,08 | 6.705,79 ± 35,57 | 6.725,62 ± 19,31 | −0,30% |
| O3 | 15.999,39 | 7.471,51 | 7.264,44 ± 16,18 | 7.266,12 ± 21,77 | 7.269,99 ± 21,21 | −0,05% |
| **Rata-rata** | **17.389,27** | **6.782,78** | **6.664,40** | **6.976,50** | **6.857,20** | **+1,71%** |

Varian `(a)` mengalahkan `seasonal_naive` dan `naive_last` di **3/3 origin** pada semua horizon (h5/h10/h20). Varian `(c)` mengalahkan `(b)` hanya di **1/3 origin** (O1) pada h10; rata-rata Δ +1,71% (<3%).

## 3. DM `c vs b` (`h=10`, gabungan 3 origin)

| Regime | MAE `(b)` | MAE `(c)` | Δ MAE (b−c) | DM stat | p (1-sided) | n hari |
|---|---:|---:|---:|---:|---:|---:|
| `all` | 6.976,50 | 6.857,20 | +119,30 | +2,5742 | **0,005110** | 828 |
| `dry` | 6.506,29 | 6.262,65 | +243,64 | +2,6172 | **0,004592** | 424 |
| `el_nino` | 12.018,94 | 11.256,02 | +762,92 | +1,9397 | **0,027134** | 153 |
| `normal` | 5.992,71 | 5.855,13 | +137,58 | +2,1054 | **0,018151** | 240 |
| `extreme_wet` | 7.805,69 | 7.812,84 | −7,14 | −0,4602 | 0,677238 | 552 |
| `la_nina` | 5.161,37 | 5.162,14 | −0,77 | +0,0666 | 0,473448 | 435 |

**Positif:** c lebih baik dari b pada `all`, `dry`, `el_nino`, dan `normal` (p<0,05). **Negatif:** c tidak lebih baik pada `extreme_wet` dan `la_nina`.

## 4. Cek kriteria Gate 1 (canonical)

| Kriteria | Ambang | Nilai canonical | Status |
|---|---|---|---|
| Sanity `(a)` vs `seasonal_naive`/`naive_last` | `(a)` lebih kecil di semua origin/horizon | 9/9 vs seasonal; 9/9 vs naive_last | **LULUS** |
| 5a: ΔMAE `(c vs b)` ≥3% **dan** c<b di ≥2/3 origin | ≥3%; ≥2/3 | **+1,71%**; **1/3** origin | **TIDAK LULUS** (berubah dari historis) |
| 5b: DM `c vs b` p<0,05 pada ≥1 rezim | p<0,05 | `all` 0,0051; `dry` 0,0046; `el_nino` 0,0271; `normal` 0,0182 | **LULUS** |
| Feature importance `origin_*` di Top-20 | ≥1 fitur | **3 fitur**: #12 `origin_rain_30d_anom`, #16 `origin_rain_pentad_anom_lag7`, #19 `origin_dry_spell_days` | **LULUS** |

**Keputusan Gate 1 tetap GO** karena jalur **5b** terpenuhi (p<0,05 pada beberapa rezim). Namun **5a berubah menjadi tidak lulus** pada regenerasi ini (hanya 1/3 origin, Δ rata-rata 1,71%); ini harus dicatat sebagai perubahan bukti, bukan dihapus. Dokumen `docs/decisions/GATE1.md` adalah catatan historis 2026-11-25; lihat `REGENERATED_2026-11-29.md` untuk delta.

## 5. Reproduksi

```powershell
git clone --branch sprint1-final https://github.com/renaro-labs/rawit.git
# salin dataset_v1 ke data/processed/dataset_v1
$env:PYTHONPATH="$PWD\src"
python scripts\run_rq0.py
```

Environment lock portabel: `requirements.lock.txt` (UTF-8, 18 paket, tanpa path build lokal). Hasil canonical harus sama dengan `rq0_results.csv`/`rq0_dm.csv` di folder ini (toleransi floating-point kecil; bukan perbedaan ranking).

## 6. Arsip

- `archive_2026-11-25/rq0_results.csv`, `rq0_dm.csv`, `rq0_feature_importance.csv`, `rq0_summary.md` — angka historis 2026-11-25.
- Angka historis **tidak reproducible** dari kode `98d0ee1`/`rq0-2026-11-25` + lock + Python 3.12/3.15; lihat `release/code/rq0_pinned.md`.
