# RQ0 pinned historical snapshot (2026-11-25) — hasil verifikasi

- **Tag kode**: `rq0-2026-11-25` → commit `98d0ee1`
- **Dataset**: `dataset-v1` (tag `dataset-v1` = `27d0b8f`; `split_hash=411aec1a...`, `content_hash` panel `fceeecbf...`)
- **Environment uji**: Python 3.12.16 + lock portabel (`lightgbm 4.7.0`, `numpy 2.5.5`, `pandas 3.1.1`); juga diuji Python 3.15.0 (`numpy 2.5.4`, `pandas 3.1.0`).
- **Perintah**:
  ```powershell
  git clone --branch rq0-2026-11-25 https://github.com/renaro-labs/rawit.git
  cd rawit
  # salin dataset_v1 ke data/processed/dataset_v1
  $env:PYTHONPATH="$PWD\src"
  python scripts/run_rq0.py
  ```

## Hasil

Kode lama menghasilkan **fitur 20/35/46** (termasuk `log_price_t`) dan angka:

| Varian h=10 all | Historical `reports/rq0` | Pin `98d0ee1` | Clean clone `sprint1-final` |
|---|---:|---:|---:|
| `a` | 6.481,95 | 6.660,84 | 6.664,40 |
| `b` | 7.155,26 | 6.918,67 | 6.976,50 |
| `c` | 7.094,37 | 6.874,41 | 6.857,20 |
| `seasonal_naive` | 17.389,27 | 17.389,27 | 17.389,27 |
| `naive_last` | 6.782,78 | 6.782,78 | 6.782,78 |

**Kesimpulan: angka `reports/rq0` 2026-11-25 TIDAK dapat direproduksi** dari snapshot kode yang tersedia (termasuk commit `98d0ee1` dan environment lock), maupun dari `sprint1-final`. Naive identik; LightGBM berbeda. Kandidat penyebab: snapshot data/hardware/untracked state saat run 2026-11-25, bukan sekadar environment.

Karena itu:
- **Jangan** memakai tag ini untuk mengklaim angka historis identik; tag ini hanya merekam kode lama.
- DoD numerik MLE-H7-01 tetap **GAP** sampai RL/MLE memutuskan:
  1. **Regenerasi resmi** `reports/rq0` + `rq0_summary.md` dengan kode/env saat ini (angka yang reproducible), atau
  2. Menyatakan angka 2026-11-25 sebagai **historis non-reproducible** dan memakai angka regenerasi sebagai canonical.
- Arah Gate 1 tetap: `c` mengalahkan `b` pada DM h=10 (p≈0,005 all; 0,027 el_nino; 0,005 dry pada run current).
