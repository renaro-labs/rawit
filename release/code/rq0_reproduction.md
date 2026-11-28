# RQ0 clean-clone reproduction — hasil dan gap

- **Tanggal**: 2026-11-28
- **Clone**: `git clone --local D:\renaro\rawit` @ `71dc50c`, dataset `dataset_v1` disalin ke `data/processed/dataset_v1`; `split_hash=411aec1a...`
- **Environment**: Windows, Python 3.15.0, LightGBM 4.7.0, pandas 3.1.0
- **Perintah**: `$env:PYTHONPATH="$PWD\src"; python scripts/run_rq0.py`
- **Hasil run**: **51 run, 867 baris** `rq0_results.csv`, 345 baris DM; selesai tanpa error (exit pipeline warning LightGBM hanya deprecation).

## Perbandingan dengan `reports/rq0` committed

Kunci (`run_id`, `split_hash`, `variant`, `origin`, `horizon`, `seed`, `regime`) identik 867/867; jumlah observasi per baris identik. Namun nilai LightGBM berbeda:

| Metrik | Nilai |
|---|---:|
| MAE max abs diff | 4.954,67 |
| MAE max rel diff | 36,18% |
| MAE mean abs diff | 475,93 |
| RMSE max abs diff | 4.871,22 |
| sMAPE max abs diff | 10,21 |

Rata-rata MAE h=10 (regime `all`) per varian:

| Varian | Committed (2026-11-25) | Clone current |
|---|---:|---:|
| `a` | 6.481,95 | 6.664,40 |
| `b` | 7.155,26 | 6.976,50 |
| `c` | 7.094,37 | 6.857,20 |
| `seasonal_naive` | 17.389,27 | 17.389,27 (identik) |
| `naive_last` | 6.782,78 | 6.782,78 (identik) |

Naive identik; hanya LightGBM yang bergeser. Ini bukan variasi seed (seed sama, 5 seed), melainkan perbedaan **snapshot environment/kode** antara run 2026-11-25 dan clean clone saat ini. Penyebab pasti belum diputuskan; kandidat: versi LightGBM/numpy, atau perubahan feature alignment di commit `af96488` yang belum diregenerasi ke `reports/rq0`.

## Dampak ke kesimpulan Gate 1

Secara kualitatif arah RQ0 tetap: varian `(c)` mengalahkan `(b)` pada uji DM h=10. Pada clone current:

- `c_vs_b`, h=10, `all`: DM stat 2,5742; p **0,005110**; mean diff 102,36.
- `c_vs_b`, h=10, `el_nino`: p **0,027134**; mean diff 357,04.
- `c_vs_b`, h=10, `dry`: p **0,004592**; mean diff 169,14.
- `c_vs_b`, h=10, `normal`: p **0,018151**; mean diff 104,13.

Jadi **konklusi “c lebih baik dari b” tetap**, bahkan lebih kuat pada beberapa sel. Yang tidak terpenuhi adalah **kesamaan angka persis** dengan `reports/rq0` lama.

## Status DoD MLE-H7-01

- [x] Paket `release/code/` lengkap: configs (22 YAML), `frozen/manifest.yaml`, `CHECKPOINTS.csv` (50 + SHA), lockfile, README, orkestrator PS/SH, tag `sprint1-final`.
- [x] RQ0 dapat dijalankan dari clone bersih (51 run, 867 baris).
- [ ] **Angka RQ0 identik dengan `reports/rq0` committed** — **GAP**: LightGBM bergeser; perlu keputusan RL/MLE untuk (a) regenerasi `reports/rq0` pada environment ini dan update `rq0_summary.md`, atau (b) pin environment 2026-11-25 dan verifikasi ulang.

**Rekomendasi:** jangan mengubah `reports/rq0` historis secara diam-diam. RL-H3-01/MLE-H3-02 perlu memutuskan regenerasi resmi; setelah itu DoD numerik bisa ditutup. Pipeline dan paket kode sendiri berfungsi.

## Reproduksi perbandingan

```powershell
git clone --local D:\renaro\rawit _rq0_clone
Copy-Item D:\renaro\rawit\data\processed\dataset_v1\* _rq0_clone\data\processed\dataset_v1 -Recurse
cd _rq0_clone
$env:PYTHONPATH="$PWD\src"
python scripts\run_rq0.py
python - <<'PY'
import pandas as pd
m=pd.read_csv(r"D:\renaro\rawit\reports\rq0\rq0_results.csv")
c=pd.read_csv("reports/rq0/rq0_results.csv")
keys=["run_id","variant","origin","horizon","seed","regime"]
x=m.merge(c,on=keys,suffixes=("_committed","_clone"))
print(len(x), (x.mae_clone-x.mae_committed).abs().max())
PY
```
