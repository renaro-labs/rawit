# RQ0 regeneration — 2026-11-29

## Mengapa

`reports/rq0` versi 2026-11-25 tidak dapat direproduksi:

- Environment lock persis (Python 3.12.16, LightGBM 4.7.0, numpy 2.5.5, pandas 3.1.1) → tetap berbeda.
- Pin kode lama `98d0ee1` (tag `rq0-2026-11-25`) + environment lock + Python 3.15 → tetap berbeda.
- Naive identik; hanya LightGBM yang bergeser. Kandidat: snapshot data/hardware/untracked state 2026-11-25.

Karena DoD MLE-H7-01 membutuhkan angka yang reproducible, RQ0 **diregenerasi resmi** memakai kode `sprint1-final` + environment lock. Angka lama **diarsipkan**, bukan dihapus.

## Perubahan angka (h=10, regime all)

| Varian | 2026-11-25 (arsip) | 2026-11-29 (canonical) |
|---|---:|---:|
| `a` | 6.481,95 | 6.664,40 |
| `b` | 7.155,26 | 6.976,50 |
| `c` | 7.094,37 | 6.857,20 |
| `naive_last` | 6.782,78 | 6.782,78 |
| `seasonal_naive` | 17.389,27 | 17.389,27 |

## Dampak Gate 1

- **5a** (ΔMAE ≥3% dan c<b di ≥2/3 origin): **tidak lulus** pada canonical — Δ +1,71%, c<b hanya 1/3 origin (O1). Pada arsip: 2/3 origin, Δ +0,85% (5a juga parsial).
- **5b** (DM p<0,05 pada ≥1 rezim): **lulus** — `all` p=0,0051; `dry` p=0,0046; `el_nino` p=0,0271; `normal` p=0,0182.
- **Sanity `(a)` vs naive**: lulus 9/9 vs seasonal dan 9/9 vs naive_last.
- **Feature importance `origin_*` Top-20**: 3 fitur (rank 12, 16, 19) — lulus.

**Keputusan Gate 1 tetap GO** melalui kriteria 5b. Namun 5a berubah dari parsial (2/3) menjadi tidak lulus (1/3); ini dicatat sebagai perubahan bukti. `docs/decisions/GATE1.md` tetap catatan historis 2026-11-25 dan tidak diubah.

## Integritas

- `reports/rq0/rq0_results.csv`, `rq0_dm.csv`, `rq0_feature_importance.csv` = output run canonical (51 run, 867/345/45 baris; 45 fitur varian c).
- Arsip: `reports/rq0/archive_2026-11-25/` (4 file).
- Environment: `requirements.lock.txt` portabel (18 paket; `pip check` bersih di venv Python 3.12.16).
- Kode: tag `sprint1-final` (commit final setelah regenerasi).
- Reproduksi: lihat `rq0_summary.md` §5; hasil harus sama dengan canonical (bukan arsip).
