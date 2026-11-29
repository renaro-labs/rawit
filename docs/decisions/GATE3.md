# GATE 3: 2026-11-29, 14.00–15.15 WIB

Hadir: RL (`@alim`), MDE (`@dio`), MLE (`@agus`), CGS (`@fariq`)  
Commit yang dinilai: `b5ac44a` (`origin/main`, mencakup `RL-H7-01` `cc6c8e9`, `MDE-H7-01` `f8a5b3c`/`b5ac44a`, `MDE-H6-01` `1678336`, `ALL-H6-01` `52a17b5`/`bd82e6b`/`064f948`, `CGS-H6-01/02` `ba5cb65`, dan tag `sprint1-final` @ `ac136a2`)  
Dataset: `dataset_v1` `fceeecbf5e9fc59be45274abd448402134b7121cade13c20b234529cd6a1e9de` (`split_hash = 411aec1a05c90fd698b2aa5aee84a03353e69b1e1d08a088ae78311124bd90ea`)

---

## Kriteria dan bukti

| Kriteria | Ambang | Nilai | Sumber (`path` / `run_id`) | Lolos? |
| :--- | :--- | :--- | :--- | :---: |
| **1. Kelayakan data & integritas benchmark (Anti-Jalur C)** | Cakupan `>= 20` provinsi, `0` kebocoran waktu, holdout dibuka `1x`, reproduksi `REPRODUCED OK` | **34/34 provinsi** lolos 8/8 tahun (`98,30%`); `test_no_leakage.py` 0 FAIL; holdout dibuka **1×** (`2026-11-28T21:13:19+07:00`); reproduksi 2 mesin **REPRODUCED OK** (`6874c0b`) | `docs/data_card.md`, `reports/qa/dataset_v1.md`, `docs/holdout_seal.md`, `reports/sprint1/04_data.md` | **LULUS** |
| **2. RQ0 — Sinyal iklim wilayah asal (Canonical Gate 1)** | Kriteria 5b `DM p < 0,05` pada `>= 1` rezim; catatan transparan 5a (`>= 3%`) | Canonical `ac136a2` (51 run, `h=10`): `c` (`6.857,20`) vs `b` (`6.976,50`, `+1,71%`), DM 1-sisi `all p=0,0051`, `dry p=0,0046`, `el_nino p=0,0271`, `normal p=0,0182` (**5b LULUS**; 5a gagal `1/3` origin) | `reports/rq0/{rq0_summary.md,rq0_dm.csv,REGENERATED_2026-11-29.md}`, `run_rq0.py@ac136a2` | **LULUS (5b)** |
| **3. RQ1 — Keunggulan metode di validasi `O1–O3` (Syarat Jalur A)** | Metode inti (`module1`/`module23`) mengungguli baseline terbaik `lgbm_c` di validasi `O1–O3` | `module1` (`6.249,01`) dan `module23` (`6.221,48`) **kalah** dari `lgbm_c` (`5.481,20`, `best_baseline_on_validation`), `lgbm_a` (`5.543,16`), `latent_regime` (`5.947,77`), dan `lag_graph` (`5.994,99`) | `reports/h5/gate2_validation_summary.csv`, `g2_*_O1..O3_s0..4` | **TIDAK LOLOS** |
| **4. RQ1 & RQ2 — Kinerja & signifikansi holdout 2026 (Syarat Jalur A)** | Unggul pada holdout `h=10` dengan DM 1-sisi `p < 0,05` vs `lgbm_c` & ketahanan rezim | `module1` meraih MAE #1 di seluruh horizon (`h=5`: `-3,7%`, `h=10`: **`7.452,6 ± 211,4`** `-15,3%`, `h=20`: `-23,3%`; Worst-Regime `8.065,5` vs `9.973,4`), **tetapi DM tidak signifikan** (median `p = 0,0744`, **`0/5` seed `< 0,05`**); `module23` kalah (`8.064,7 ± 467,2`); `el_nino = 0` hari resmi | `reports/holdout/{table_main.md,dm_summary.csv,metrics_by_regime.csv}`, `g2_*_HOLDOUT_s0..4` | **PARSIAL (Arah +, belum sig.)** |
| **5. Uji pemulihan jeda sintetis (Syarat Jalur A)** | `Spearman > 0,70`, `MAE lag <= 1,0`, `AUROC > 0,85`, kontrol `|Δlag| ~ 0` | Agregat lulus (`MAE lag = 0,526`, `Spearman = 0,745`, `AUROC = 1,000`, `Δlag = +0,813`, kontrol `0,026`), **tetapi `Spearman dry-only = 0,636 < 0,70`** | `reports/synth/recovery_summary.md`, `module1_{default,no_climate,unconditioned}_s0..4` | **PARSIAL (`dry-only` gagal)** |
| **6. RQ3 — Robustness perturbasi graf & Modul 4** | Lebih tahan dari baseline GWN pada perturbasi `p = 10..50%` | `module1` lebih tahan dari `gwn` di `O3` (`rewire p50 +1,06%` vs `gwn drop p50 +2,29%`; *joint shift* maks `+2,19%` vs `+5,22%`); `module4` memangkas degradasi `rewire p50` `68%` (uji bersih O1–O3 lebih tinggi `7.480,99` vs `7.285,14`, dikeluarkan dari holdout) | `reports/robustness/robustness_summary.md`, `reports/module4/module4_summary.md`, `robustness_*`, `h5_module4_*` | **LULUS (O3 validasi/uji)** |
| **7. QA angka independen (`MDE-H6-01`), laporan final (`RL-H7-01`), & paket rilis (`H7`)** | 100% angka dicek `tol = 1e-6`, 0 selisih tak terjelaskan, 0 data PIHPS mentah di `release/` | `scripts/recompute_metrics.py`: **`8.858` cek atas `266` parquet -> `0` MISMATCH**; `sprint1_report.{md,tex,pdf}` v1.1 lengkap (8 figur, 9 hasil negatif eksplisit); `release/{code,climate,data}/` lulus audit bebas harga (`release/data/SHA256SUMS` `75/75 OK`, `5/5` `meta.json` OK) | `reports/qa/numbers_check.md`, `reports/sprint1/sprint1_report.{md,pdf}`, `release/data/{README.md,SHA256SUMS}` | **LULUS** |

---

## Keputusan

**Jalur B — Benchmark + Temuan Empiris Terkontrol (dengan Backlog Penguatan Metode Terarah untuk Sprint 2)**

- **Jalur C (Pivot data) DITOLAK:** Data dan pipeline terbukti sangat layak (`34/34` provinsi, `98,30%` teramati, `0` kebocoran, `REPRODUCED OK` di 2 mesin).
- **Jalur A Penuh (Klaim metode dominan) BELUM MEMENUHI SYARAT KETAT:** Syarat Jalur A mewajibkan `RQ1` positif di validasi **dan** holdout serta lulus penuh uji sintetis; aktualnya `module1` kalah dari `lgbm_c` di validasi `O1–O3`, DM holdout belum menembus `p < 0,05` (`median p = 0,0744`, `0/5` seed), dan `Spearman dry-only` sintetis `0,636 < 0,70`.
- **Jalur B DIPILIH:** Kontribusi utama diposisikan pada (i) benchmark *availability-safe* terstratifikasi rezim iklim + uji perturbasi prior graf + protokol audit anti-kebocoran, serta (ii) temuan empiris terkontrol termasuk pembalikan peringkat validasi–holdout dan pelaporan jujur 9 hasil negatif, sambil menjalankan backlog penguatan metode di Sprint 2 untuk menguji ulang signifikansi statistik secara konklusif.

## Alasan (<= 5 kalimat)

1. Infrastruktur data dan benchmark Sprint 1 telah memenuhi seluruh standar integritas ilmiah (`34/34` provinsi, `0` kebocoran waktu, pembukaan holdout tepat 1×, `8.858` cek QA angka independen dengan `0` mismatch, dan tiga paket rilis publik bebas data harga mentah), sehingga Jalur C (pivot data) gugur sepenuhnya.
2. Pada holdout 2026 yang didominasi kekeringan (`57,6%` hari `dry`), `module1` mencatat MAE terendah di seluruh horizon (`-15,3%` pada `h=10`, `-23,3%` pada `h=20`, dan *Worst-Regime MAE* terendah Rp8.065,5/kg), menunjukkan dukungan arah yang kuat terhadap formulasi jeda terkondisi iklim asal.
3. Namun, syarat ketat Jalur A tidak terpenuhi karena `module1` kalah dari `lgbm_c` pada validasi `O1–O3`, uji Diebold–Mariano satu sisi pada holdout 86 hari baru mencapai median `p = 0,0744` (`0/5` seed `< 0,05`), `module23` tertinggal dari `module1` di holdout, dan sub-rezim `dry-only` sintetis mencatat `Spearman = 0,636 < 0,70`.
4. Memilih Jalur B melindungi kredibilitas ilmiah dari *overclaiming* sekaligus mengunci kontribusi benchmark, protokol audit, dan temuan pembalikan peringkat validasi–holdout yang langsung siap masuk manuskrip pracetak Zenodo (`paper/`).
5. Melalui backlog Sprint 2 terarah (`docs/sprint2_plan.md`) — perpanjangan baseline CHIRPS 2008–2017, pelatihan konvergensi penuh 30–50 epoch × 10 seed, penambahan komoditas pembanding & holdout El Nino resmi, serta baseline `TFT/TCN`, `DRAN/SDGF`, `STEVE`, `DynaSTar` — tim tetap membuka peluang kenaikan klaim metode apabila bukti statistik konklusif tercapai pada Sprint 2.

---

## Ringkasan Penguncian Batas Klaim Pasca-Gate 3 (Rujukan `sprint1_report.md` §8)

- **AMAN:** Benchmark *availability-safe* 34 provinsi + protokol audit anti-kebocoran + holdout 1× + uji perturbasi 10–50%; formulasi jeda berarah terkondisi iklim asal (`n_lags=6` riil [A1], `L=8` sintetis); sinyal iklim asal spesifik-rezim (`RQ0` 5b); fenomena pembalikan peringkat validasi vs holdout kering.
- **BERISIKO (Wajib Berkualifikasi Ketat):** Keunggulan titik `module1` di holdout kering (`-15,3%` `h=10`, `-23,3%` `h=20`, *Worst-Regime* `8.065,5` — **hanya arah positif, DM `p = 0,0744` tidak signifikan**); pemulihan sintetis (lulus agregat, gagal `dry-only`); keunggulan robustness `module1` vs `gwn` (hanya subset 3 seed di `O3`).
- **BERISIKO (Negatif / Tidak Didukung di Sprint 1):** Keunggulan *reliability gate* (`module23`) di holdout; keunggulan `module4` di luar perturbasi graf; manfaat fitur kalender pada ablasi 1-epoch (`no_calendar -5,35%`).
- **JANGAN DIKLAIM (Dilarang Mutlak):** Keunggulan statistik mutlak atas `lgbm_c`; klaim "El Nino holdout" (`el_nino = 0` hari resmi); klaim atas `extreme_wet` holdout (`n = 13`); graf adaptif/gating/invariance sebagai kebaruan arsitektur umum; "pertama memakai cuaca di GNN pertanian"; bobot perhatian $A^{(\ell)}_{ij,t}$ sebagai bukti kausalitas atau tonase arus pasokan fisik.

---

## Dampak ke rencana

- **Job yang berubah / ditutup:**
  - Seluruh rangkaian Sprint 1 (`H1–H7`: `ALL-H1-01` s.d. `ALL-H7-01`, `RL-H7-01`, `MDE-H6-01`, `MDE-H7-01`, `MLE-H7-01`, `CGS-H7-01`) resmi **DITUTUP**.
  - Arah manuskrip `paper/` (Draft #01 Zenodo) dikunci pada bingkai **Jalur B (Benchmark + Bukti Empiris Terkontrol)** dengan penekanan kuat pada protokol anti-kebocoran, karakterisasi rezim, pembalikan peringkat validasi–holdout, dan transparansi hasil negatif.
- **Job baru (Sprint 2, rinci di `docs/sprint2_plan.md`):**
  - `S2-01` (`dataset_v1.1`): perpanjangan baseline CHIRPS 2008–2017 (menghapus 1.088 NaN `rain_30d_anom`).
  - `S2-02`: penyelesaian manuskrip pracetak `paper/` (`T01–T10`) & penerbitan DOI Zenodo atas `release/{code,climate,data}/`.
  - `S2-03` s.d. `S2-09`: pelatihan konvergensi penuh 30–50 epoch × 10 seed + audit kalender + diagnostik `module23`, perluasan komoditas pembanding (bawang merah, cabai rawit, beras) & jendela holdout El Nino resmi, penambahan baseline `TFT/TCN`, `DRAN/SDGF`, `STEVE`, `DynaSTar`, `Modul 4 penuh` dengan *warmup*, evaluasi perturbasi penuh 5 seed `MDE-H4-02`, uji harga produsen (`price_type=4`) & sensitivitas flag cleaning/`prelim_sat`, serta eksplorasi node kota/kabupaten.

## Risiko yang diterima

- **Kuasa uji DM holdout terbatas (`n_days = 86`):** Penurunan MAE `-15,3%` pada `module1` tertahan di median `p = 0,0744` (`0/5` seed `< 0,05`); tim menerima status bukti *directional* pada Sprint 1 tanpa mengulang atau memodifikasi holdout.
- **Ketiadaan episode resmi `el_nino` pada holdout 2026:** RONI resmi berstatus `neutral` hingga ASO 2026 walau `raw_phase` MJJ–ASO sudah positif; pengujian OOD El Nino penuh ditunda ke perluasan holdout pasca-Oktober 2026 di Sprint 2.
- **Varians antar-seed model neural pada anggaran 10 epoch (`A4`):** `module1` (`sd 211,4`), `module23` (`467,2`), `gwn` (`978,6`), dan `mtgnn` (`1.417,7`) masih lebih bervarians dibanding `lgbm_c` (`71,9`); seluruh deviasi standar dilaporkan terbuka dan dijadwalkan ditekan pada `S2-03`.
- **Baseline klimatologi 1 tahun (2017) & mask BPS satu tahun (2022):** Keterbatasan `1.088` NaN `rain_30d_anom` awal Januari dan sifat statis biner `bps_mask` diterima untuk rilis `v1` dan dijadwalkan untuk perbaikan pada `dataset_v1.1` (`S2-01`).
