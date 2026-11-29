# Rencana Sprint 2 (`ALL-H7-01`)

> **Tanggal:** Minggu, 29 November 2026 (`H7`, 15.45–16.30 WIB) · **Basis Keputusan:** Gate 3 (`docs/decisions/GATE3.md`) — **Jalur B (Benchmark + Temuan Empiris Terkontrol dengan Backlog Penguatan Metode Terarah)**  
> **Durasi Target:** 4 Minggu (Sprint 2A Minggu 1–2: Penguatan Data v1.1, Publikasi Pracetak & Kuasa Statistik; Sprint 2B Minggu 3–4: Pembanding Baru, Modul 4 Penuh & Evaluasi Akhir Gate 4–5)

---

## 1. Tujuan Strategis Sprint 2 (Selaras Jalur B+)

1. **Mengunci luaran publikasi utama Jalur B:** Menyelesaikan manuskrip pracetak bahasa Inggris pada `paper/` (`TODO.md` `T01–T10`) dan menerbitkan artefak rilis (`release/{code,climate,data}/`) dengan DOI Zenodo.
2. **Menjawab akar penyebab hasil negatif Sprint 1:** Menghapus 1.088 NaN `rain_30d_anom` (`dataset_v1.1`), menekan varians seed neural lewat konvergensi penuh (`30–50` epoch × `10` seed), mengaudit fitur kalender (`no_calendar -5,35%`), dan menguji kuasa statistik DM pada jendela holdout lebih panjang serta komoditas pembanding.
3. **Menutup backlog "di luar cakupan" Sprint 1 secara terprioritas:** Memasukkan pembanding mutakhir (**TFT/TCN**, **DRAN/SDGF**, **STEVE**, **DynaSTar**), **komoditas pembanding**, **Modul 4 penuh**, **harga produsen**, dan studi kelayakan **node kota/kabupaten**.

---

## 2. Backlog Terprioritas Sprint 2

| Pri. | ID | Item Backlog (Termasuk "Di Luar Cakupan" Sprint 1) | Alasan Empiris / Keterkaitan Jalur B | PIC | Estimasi & Prasyarat |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **P0** | `S2-01` | **Dataset `v1.1`: Perpanjangan baseline klimatologi CHIRPS `2008–2017`** | Menghapus `1.088` NaN `rain_30d_anom` awal Januari (`4,28%`) & menstabilkan ambang `p20`/`p95` (`05_iklim_dan_regime.md` §5.8) | CGS + MDE | 2 hari; unduh CHIRPS 2008–2016 (~8 GB), tag `dataset-v1.1` |
| **P0** | `S2-02` | **Finalisasi manuskrip pracetak `paper/` (`T01–T10`) & rilis Zenodo DOI** | Mengunci luaran Jalur B (benchmark + temuan empiris terkontrol + 9 hasil negatif) memakai angka terverifikasi `numbers_check.md` & `release/{code,climate,data}/` | RL + Semua | 3 hari; `paper/TODO.md` 10/10 tuntas, cek lisensi & bibtex |
| **P1** | `S2-03` | **Konvergensi penuh (`epochs = 30–50`, cosine LR, `10` seed `0..9`), audit fitur kalender, & diagnostik `module23`** | Menekan varians seed neural (`sd 211–1.418` vs `lgbm_c 72`), menjelaskan hasil negatif `no_calendar` (`-5,35%`), dan memahami mengapa `module23` kalah Rp612/kg dari `module1` di holdout | MLE + RL | 4 hari; GPU `>= 8 GB` (cloud/lokal), `float64` metrics |
| **P1** | `S2-04` | **Komoditas pembanding (bawang merah, cabai rawit, beras) + perluasan holdout pasca-Okt 2026 (episode El Nino terkonfirmasi)** | Mengatasi kuasa uji DM terbatas (`n_days = 86` membuat `-15,3%` tertahan di `p = 0,0744`) dan menguji OOD El Nino resmi yang kosong di holdout Sprint 1 (`el_nino = 0`) | MDE + CGS + MLE | 5 hari; memakai `make_dataset.py` multi-komoditas + segel holdout v2 |
| **P1** | `S2-05` | **Pembanding arsitektur baru: `TFT` / `TCN`, `DRAN` / `SDGF`, `STEVE`, dan `DynaSTar`** | Menutup celah pembanding literatur (§3 *Related Work*): menguji apakah keunggulan arah `module1` di rezim kering bertahan terhadap forecaster non-graf modern (`TFT`/`TCN`), fusi statis-dinamis (`DRAN`/`SDGF`), dan model OOD *confounder* laten (`STEVE`/`DynaSTar`) | MLE + RL | 6 hari; kontrak input & `split_hash` identik, 5–10 seed |
| **P2** | `S2-06` | **Modul 4 penuh (jadwal *warmup* `lambda_prior` + tuning `lambda_pert`/`lambda_vrex` + uji holdout Sprint 2)** | Menyelesaikan keterbatasan `MLE-H5-04` (2 seed `O2` berhenti epoch 1 akibat bobot `lambda_prior` tanpa *warmup*) agar penurunan degradasi `rewire p50` (`-68%`) tidak mengorbankan akurasi uji bersih | MLE | 3 hari; prasyarat `S2-03` |
| **P2** | `S2-07` | **Evaluasi robustness perturbasi penuh `5` seed memakai paket resmi `MDE-H4-02` (`distance`, `surplus_deficit`, `bps`) + evaluasi holdout** | Menutup Amandemen `A2` (`masks.npz` stopgap lokal, 3 seed, 2 epoch, `O3` saja) dan melengkapi bukti `RQ3` di seluruh rezim & holdout | CGS + MLE | 3 hari; memakai `release/data/perturbations/` (`45/45` resmi) |
| **P2** | `S2-08` | **Eksperimen harga produsen (`price_type = 4`) & uji sensitivitas `flag_carry_forward`/`flag_post_lebaran` serta `CHIRPS prelim/sat` (Opsi A lag 5 hari)** | Menutup pertanyaan terbuka #2 `docs/data_card.md` §9, menilai dampak imputasi/filtering carry-forward (`95,1%` tipe 4), dan menguji realisme operasional lag rilis satelit 5 hari | MDE + CGS + MLE | 3 hari; `dataset_v1.1` |
| **P3** | `S2-09` | **Studi kelayakan node kota/kabupaten (`PIHPS showKota=true` & SP2KP level pasar/kabupaten)** | Eksplorasi granularitas sub-provinsi (sentra Jawa–Sumatera) bila cakupan harian `>= 85%` dan peta distribusi perdagangan level kabupaten tersedia | MDE + CGS | 4 hari (Stretch); tidak memblokir publikasi utama |

---

## 3. Peta Jalan Eksekusi & Gate Sprint 2

| Minggu | Fokus Utama | Job Aktif | Deliverable & Gate |
| :---: | :--- | :--- | :--- |
| **M1** | Fondasi data `v1.1` & pracetak Zenodo Jalur B | `S2-01`, `S2-02` | Tag `dataset-v1.1` (`0` NaN `rain_30d_anom`), manuskrip `paper/` v1 lengkap (`0` TODO), rilis DOI Zenodo |
| **M2** | Konvergensi penuh, diagnostik, & perluasan data multi-komoditas | `S2-03`, `S2-04` (data), `S2-08` | Tabel konvergensi 30–50 epoch × 10 seed, audit kalender, panel bawang merah/cabai rawit/beras + uji sensitivitas |
| **M3** | Implementasi & validasi pembanding baru + Modul 4 penuh + robustness 5 seed | `S2-05`, `S2-06`, `S2-07` | **Gate 4 (Pembekuan Sprint 2):** `frozen/manifest_s2.yaml` + tag `gate4-freeze` (semua baseline baru + Modul 4 penuh) |
| **M4** | Holdout Sprint 2 (1×, multi-komoditas + El Nino), QA independen, & eksplorasi node kota | `S2-04` (holdout), `S2-09` (stretch), QA `recompute_metrics.py` | **Gate 5 (Keputusan Publikasi Jurnal/Konferensi):** laporan Sprint 2 + evaluasi naik kelas Jalur B -> Jalur A bila DM `p < 0,05` |

---

## 4. Kriteria Kelulusan Sprint 2 (Evaluasi Kenaikan Jalur B -> Jalur A)

Sprint 2 tetap mengamankan publikasi **Jalur B** pada Minggu 1–2, dan hanya mengklaim kenaikan ke **Jalur A (keunggulan metode dominan)** pada Gate 5 apabila seluruh ambang berikut terpenuhi tanpa melanggar aturan holdout 1×:

1. **Kuasa statistik DM:** `module1` atau `module23`/`module4` mengalahkan `best_baseline_on_validation` (termasuk `TFT/TCN`, `DRAN/SDGF`, `STEVE`, `DynaSTar`, `lgbm_c`) dengan DM satu sisi **`p < 0,05` pada `>= 4/5` (atau `>= 7/10`) seed** pada holdout cabai merah keriting **dan** minimal 1 komoditas pembanding.
2. **Konsistensi validasi–holdout:** Metode yang diusulkan minimal setara (selisih `<= 2%`) pada validasi `O1–O3` sekaligus mempertahankan keunggulan *Worst-Regime MAE* pada rezim kering/El Nino resmi.
3. **Pemulihan sintetis lengkap:** `Spearman > 0,70` terpenuhi baik pada rata-rata maupun sub-rezim `dry-only`.
4. **Integritas & QA:** `scripts/recompute_metrics.py --tol 1e-6` (`0` MISMATCH), `tests/test_no_leakage.py` 100% lulus, dan `sha256sum -c SHA256SUMS` 100% lulus lintas OS.
