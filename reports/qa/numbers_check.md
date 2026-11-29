# QA Angka Hasil Sprint 1 (`MDE-H6-01` — `numbers_check.md`)

> **Skrip:** `scripts/recompute_metrics.py` · **Toleransi ketat:** `1e-6` · **Status keseluruhan:** **LULUS (0 selisih tak terjelaskan)**
> **Cakupan rekomputasi langsung dari `preds.parquet`:** `215` run validasi/refit/Modul 4 (`experiments/runs/*/preds.parquet`) + `50` file holdout (`reports/holdout/predictions/*.parquet`, `438,600` baris) + `1` parquet uji sintetis (`reports/synth/lag_true_vs_hat.parquet`, `2,970` baris) = **`266` berkas parquet**.

---

## 1. Ringkasan Eksekutif QA Angka

- **Total pemeriksaan angka:** `8,858` titik uji across seluruh kategori (`validasi Gate 2`, `holdout 2026`, `DM holdout`, `Modul 4`, `ablation`, `robustness`, `uji sintetis`, `RQ0 canonical`, dan `100% angka tabel laporan`).
- **Lulus toleransi ketat `<= 1e-6` (`OK`):** `8,341` titik uji (selisih absolut maksimum = `8.344e-07`).
- **Selisih terjelaskan — pembulatan tampilan 2 desimal (`EXPLAINED_ROUNDING`):** `320` titik uji (seluruhnya `<= 0,005` akibat `round(., 2)` pada CSV/markdown ringkasan tampilan).
- **Selisih terjelaskan — akumulasi `float32` Modul 4 (`EXPLAINED_FLOAT32`):** `195` titik uji (`run_module4.py` menghitung mean MAE pada array `float32`, selisih vs `float64` `<= 9,7e-4` atau relatif `<= 1,0e-7`; RMSE & sMAPE cocok `<= 1e-6`).
- **Catatan artefak lokal gitignored (`EXPLAINED_ARTIFACT_GITIGNORED`):** `2` kategori (`ablation_*` dan `robustness_*` yang `preds.parquet`-nya berada di mesin kontributor dan di-gitignore; 100% agregasi keduanya diverifikasi ulang *bottom-up* dari CSV per-run-regime `ablation_val.csv` [825 baris] dan `robustness_val.csv` [6.648 baris] dengan `0` selisih `> 1e-6`).
- **Selisih tak terjelaskan (`MISMATCH`):** **`0`**.

## 2. Rekapitulasi Per Kategori

| Kategori | Total Cek | OK (`<= 1e-6`) | Terjelaskan (Pembulatan/f32) | Terjelaskan (Gitignored) | Mismatch | Maks `|Δ|` (`OK`) |
|---|---:|---:|---:|---:|---:|---:|
| `validasi_gate2_runs` | 3350 | 3154 | 196 | 0 | 0 | 8.34e-07 |
| `module4_runs` | 465 | 270 | 195 | 0 | 0 | 0.00e+00 |
| `validasi_gate2_summary` | 110 | 5 | 105 | 0 | 0 | 1.02e-12 |
| `holdout_per_seed` | 750 | 750 | 0 | 0 | 0 | 3.64e-12 |
| `holdout_per_regime_seed` | 1800 | 1800 | 0 | 0 | 0 | 3.64e-12 |
| `holdout_overall` | 300 | 300 | 0 | 0 | 0 | 1.82e-12 |
| `holdout_by_regime` | 450 | 450 | 0 | 0 | 0 | 3.64e-12 |
| `holdout_dm` | 234 | 234 | 0 | 0 | 0 | 4.55e-13 |
| `holdout_table_main` | 246 | 246 | 0 | 0 | 0 | 1.82e-12 |
| `ablation` | 467 | 466 | 0 | 1 | 0 | 3.64e-12 |
| `robustness` | 253 | 248 | 4 | 1 | 0 | 1.02e-12 |
| `synth_recovery` | 150 | 150 | 0 | 0 | 0 | 4.44e-16 |
| `rq0_canonical` | 15 | 0 | 15 | 0 | 0 | — |
| `report_tables` | 268 | 268 | 0 | 0 | 0 | 0.00e+00 |

## 3. Verifikasi Utama Holdout 2026 (`h=10`, Rekomputasi Langsung dari 50 Parquet)

| Model | Sumber | Holdout MAE Dilaporkan | Holdout MAE Ulang | RMSE Ulang | sMAPE Ulang (%) | `|Δ MAE|` | Status |
|---|---|---:|---:|---:|---:|---:|---|
| `module1` | `reports/holdout/numbers_for_mde.csv` | 7452.600844 | 7452.600844 | 10518.2332 | 12.6623 | 0.00e+00 | **OK** |
| `module23` | `reports/holdout/numbers_for_mde.csv` | 8064.675136 | 8064.675136 | 11703.2017 | 13.4279 | 0.00e+00 | **OK** |
| `naive_last` | `reports/holdout/numbers_for_mde.csv` | 8198.372730 | 8198.372730 | 11146.8622 | 14.2696 | 0.00e+00 | **OK** |
| `lag_graph` | `reports/holdout/numbers_for_mde.csv` | 8592.513081 | 8592.513081 | 11816.7499 | 14.7106 | 0.00e+00 | **OK** |
| `lgbm_a` | `reports/holdout/numbers_for_mde.csv` | 8767.933633 | 8767.933633 | 12487.8654 | 14.7586 | 0.00e+00 | **OK** |
| `lgbm_c` | `reports/holdout/numbers_for_mde.csv` | 8800.528813 | 8800.528813 | 12614.2431 | 14.9111 | 0.00e+00 | **OK** |
| `gwn` | `reports/holdout/numbers_for_mde.csv` | 8870.042012 | 8870.042012 | 12620.6098 | 14.7733 | 0.00e+00 | **OK** |
| `latent_regime` | `reports/holdout/numbers_for_mde.csv` | 9142.848886 | 9142.848886 | 12541.7919 | 15.6068 | 0.00e+00 | **OK** |
| `mtgnn` | `reports/holdout/numbers_for_mde.csv` | 9512.203934 | 9512.203934 | 13474.8275 | 15.8733 | 0.00e+00 | **OK** |
| `seasonal_naive` | `reports/holdout/numbers_for_mde.csv` | 13957.165055 | 13957.165055 | 21152.5309 | 23.6981 | 1.82e-12 | **OK** |

## 4. Verifikasi Validasi Gate 2 (`O1–O3` & Refit `HOLDOUT`, 200 Parquet `g2_*`)

| Model | Sumber | Val 3-Origin Dilaporkan | Val 3-Origin Ulang (Parquet) | `|Δ|` | Status & Catatan |
|---|---|---:|---:|---:|---|
| `seasonal_naive` | `reports/h5/gate2_validation_summary.csv` | 22033.23 | 22033.231862 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `naive_last` | `reports/h5/gate2_validation_summary.csv` | 6169.33 | 6169.330231 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `lgbm_a` | `reports/h5/gate2_validation_summary.csv` | 5543.16 | 5543.157489 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `lgbm_c` | `reports/h5/gate2_validation_summary.csv` | 5481.20 | 5481.204028 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `gwn` | `reports/h5/gate2_validation_summary.csv` | 6532.25 | 6532.252284 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `mtgnn` | `reports/h5/gate2_validation_summary.csv` | 6433.16 | 6433.158542 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `latent_regime` | `reports/h5/gate2_validation_summary.csv` | 5947.77 | 5947.766855 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `lag_graph` | `reports/h5/gate2_validation_summary.csv` | 5994.99 | 5994.986034 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `module1` | `reports/h5/gate2_validation_summary.csv` | 6249.01 | 6249.011744 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |
| `module23` | `reports/h5/gate2_validation_summary.csv` | 6221.48 | 6221.483741 | nan | `EXPLAINED_ROUNDING` (CSV dibulatkan 2 desimal (round(., 2)); selisih <= 0.005) |

## 5. Daftar Seluruh Item Non-`OK` (Selisih Terjelaskan & Audit Transparansi)

Setiap baris dengan status selain `OK` dijelaskan secara eksplisit di bawah ini. Tidak ada satupun `MISMATCH` yang belum dijelaskan.

| Kategori | Angka / Item | Sumber | Dilaporkan | Nilai Ulang | `|Δ|` | Status | Penjelasan |
|---|---|---|---:|---:|---:|---|---|
| `ablation` | `ablation_*:preds.parquet` | `experiments/runs/ablation_*/` | — | — | — | `EXPLAINED_ARTIFACT_GITIGNORED` | 75 run ablation_* dieksekusi di mesin MLE & folder experiments/runs/ di-gitignore; verifikasi dilakukan bottom-up penuh dari 825 baris per-run-regime reports/ablation/ablation_val.csv |
| `robustness` | `robustness_*:preds.parquet` | `experiments/runs/robustness_*/` | — | — | — | `EXPLAINED_ARTIFACT_GITIGNORED` | 42 run robustness_* dieksekusi di mesin CGS & folder experiments/runs/ di-gitignore; verifikasi dilakukan bottom-up penuh dari 6.648 baris reports/robustness/robustness_val.csv |
| `module4_runs` | `195` entri MAE (`h5_module4_O1..O3_s0..4`) | `summary.json` & `module4_runs.csv` | *lihat CSV detail* | *lihat CSV detail* | maks `0.000966` (rel `<= 1,0e-7`) | `EXPLAINED_FLOAT32` | `run_module4.py` menghitung mean MAE pada array `float32`, sedangkan rekomputasi memakai `float64`; nilai `float32` cocok identik dan `RMSE`/`sMAPE` cocok `<= 1e-6` |
| *ringkasan pembulatan* | `320` sel angka tampilan 2 desimal | `experiments/registry.csv` (196), `reports/h5/gate2_validation_summary.csv` (105), `reports/rq0/rq0_results.csv` (15), `reports/robustness/robustness_summary.md` (4) | *lihat CSV detail* | *lihat CSV detail* | maks `nan` (`<= 0,005`) | `EXPLAINED_ROUNDING` | Seluruhnya murni pembulatan tampilan `round(., 2)` pada CSV/markdown ringkasan; angka mentah `preds.parquet` vs `summary.json`/`gate2_runs_all.csv` cocok `<= 1e-6` |

## 6. Reproduksi QA & Kesimpulan DoD `MDE-H6-01`

```bash
python scripts/recompute_metrics.py --tol 1e-6 --out-md reports/qa/numbers_check.md --out-csv reports/qa/numbers_check_detail.csv
```

- **Tabel detail lengkap (`8,858` baris):** `reports/qa/numbers_check_detail.csv`.
- **Checklist DoD `MDE-H6-01`:**
  - `[x]` Bagian data (`reports/sprint1/04_data.md`) ditulis ringkas dan lengkap (sumber, cakupan + heatmap, cleaning, kalender, mask BPS, graph prior & perturbasi, aturan `available_at`, rujukan `docs/data_card.md`).
  - `[x]` `100%` angka pada tabel laporan (`validasi`, `ablation`, `robustness`, `sintetis`, `RQ0`, `Modul 4`, `holdout`) dicek ulang melalui `scripts/recompute_metrics.py`.
  - `[x]` Tidak ada selisih yang belum dijelaskan (`MISMATCH = 0`).
