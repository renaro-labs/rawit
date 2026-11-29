# Retrospektif Sprint 1 (`ALL-H7-01`)

> **Tanggal:** Minggu, 29 November 2026 (`H7`, 15.15–15.45 WIB) · **Peserta:** RL (`@alim`), MDE (`@dio`), MLE (`@agus`), CGS (`@fariq`)  
> **Cakupan:** Evaluasi pelaksanaan H1–H7 (`23–29 November 2026`) pada `renaro-labs/rawit` (`main` @ `b5ac44a`)

---

## 1. Apa yang Berjalan Baik

1. **Disiplin anti-kebocoran & segel holdout 100% terjaga:** Seluruh fitur digabung dengan `merge_asof(..., direction="backward")` berbasis `available_at <= t`, `tests/test_no_leakage.py` lulus penuh (`0 FAIL`), `200/200` run `g2_*` teraudit `max(date) <= 2026-05-29` (`PA-04`), dan segel holdout dibuka **tepat satu kali** oleh CGS pada `2026-11-28T21:13:19+07:00` (`ba5cb65`) tanpa pelatihan ulang pasca-holdout.
2. **Reproduksibilitas data lintas mesin & OS (`REPRODUCED OK`):** Pipeline satu perintah `scripts/make_dataset.py` (`MDE-H5-01`) menghasilkan `4/4` `content_hash` bit-exact identik antara mesin MDE (Windows/Linux) dan *clean clone* mesin CGS (`6874c0b`).
3. **Audit protokol & QA angka independen sangat ketat:** Audit pra-holdout `docs/protocol_audit.md` (10/10 LULUS), pencatatan transparan Amandemen `A1–A4` (`docs/protocol_amendments.md`), serta skrip rekomputasi `scripts/recompute_metrics.py` (`MDE-H6-01`, `1678336`) berhasil memverifikasi **`8.858` titik uji atas `266` berkas parquet dengan `0` mismatch tak terjelaskan**.
4. **Kepatuhan lisensi & paket rilis publik lengkap:** Ketiga paket rilis (`release/code/`, `release/climate/`, `release/data/`) tuntas, bebas dari data mentah PIHPS/SP2KP dan data holdout, dengan verifikasi checksum `SHA256SUMS` lintas OS (`75/75 OK` pada `release/data/`).
5. **Keterbukaan ilmiah pada hasil negatif:** Tim konsisten melaporkan 9 hasil negatif tanpa *cherry-picking* (termasuk DM holdout tidak signifikan `p = 0,0744`, kalahnya `module1`/`module23` di validasi `O1–O3`, `no_calendar -5,35%` di ablasi, dan `Spearman dry-only = 0,636` di uji sintetis).

---

## 2. Apa yang Macet / Hambatan Utama

1. **Ketidakreproduksian angka RQ0 historis (25 Nov 2026):** Uji *clean clone* pada H7 menemukan bahwa angka LightGBM RQ0 tanggal 25 Nov tidak dapat direproduksi ulang identik dengan *environment lock* baru (`MLE-H7-01`). Dampaknya: angka RQ0 harus diregenerasi resmi sebagai angka canonical (`ac136a2`, `51` run) dan kriteria 5a berubah menjadi tidak lulus (`+1,71%`, `1/3` origin), meskipun Gate 1 tetap sah melalui 5b.
2. **Kemacetan sekuensial Gate 2 (`MLE-H5-03` & handoff checkpoint):** Menjelang tenggat H5 16.00, `gwn` belum lengkap, `mtgnn` masih 0 run, dan `frozen/manifest.yaml` belum terbentuk sehingga audit awal H5 berstatus `BLOCKED`. Hambatan teratasi setelah RL mengambil alih eksekusi 200 run `g2_*` seragam 10 epoch (`A4`) di mesin lokal RTX 4050 (`b0d0ff9`) dan mengirim arsip `frozen_holdout_checkpoints_50runs.zip` ke CGS pada H6 pagi.
3. **Keterbatasan GPU lokal & kompromi anggaran pelatihan (`A2`, `A3`, `A4`):** VRAM GPU 4–6 GB memaksa subset retrain robustness `CGS-H5-01` pada `p={10,50}` × 3 seed (`A2`), ablasi 1-epoch (`A3`), serta batas 10 epoch seragam pada Gate 2 (`A4`). Dampaknya: varians antar-seed model neural masih tinggi (`module1 sd 211`, `gwn 979`, `mtgnn 1.418`) dan 2 seed `O2` pada `module4` berhenti dini di epoch 1.
4. **Bug agregasi ablasi (`ANOM-07`) & perbedaan `float32` Modul 4:** Bug perataan metrik ablasi sempat memicu selisih sanity check sebelum diperbaiki di `21a2367`; sementara `run_module4.py` menghitung mean MAE pada `float32` yang memicu selisih `<= 9,7e-4` (`rel <= 1e-7`) terhadap rekomputasi `float64`.
5. **Konflik akhir baris Windows CRLF vs Linux LF (`SHA256SUMS`):** Pengaturan `core.autocrlf=true` di Windows menyebabkan 11/74 hash teks di `release/data/SHA256SUMS` gagal di audit Linux sebelum diperbaiki dengan normalisasi LF dan penambahan `release/data/** -text` di `.gitattributes` (`b5ac44a`).
6. **Ketimpangan rezim iklim pada holdout & baseline CHIRPS 2017:** RONI resmi tetap `neutral` hingga ASO 2026 (`0` hari `el_nino`/`la_nina` di holdout) dan `extreme_wet` hanya 13 observasi/horizon, sehingga rencana evaluasi OOD El Nino di holdout tidak dapat dijalankan. Baseline CHIRPS 1 tahun (2017) juga menyisakan `1.088` NaN `rain_30d_anom` di awal Januari.

---

## 3. Estimasi vs Aktual Per Job (H1–H7)

| Kode Job | Peran | Jadwal Rencana | Aktual Selesai | Status | Catatan Deviasi / Penyebab |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `ALL-H1-01` | ALL | H1 09.00–11.00 | H1 (23 Nov) | **Selesai** | Sesuai jadwal; kontrak data & `global.yaml` dikunci |
| `RL-H1-01/02`, `RL-H2-01/02` | RL | H1–H2 17.00 | H2 (24 Nov) | **Selesai** | Sesuai jadwal; `protocol-v1` ditag di `6c2e85e` |
| `MDE-H1-01..03`, `MDE-H2-01..03` | MDE | H1–H2 17.00 | H2 (24 Nov) | **Selesai** | Sesuai jadwal; `34/34` provinsi lolos, mask BPS `195/195` cocok |
| `CGS-H1-01..03`, `CGS-H2-01..04` | CGS | H1–H2 17.00 | H2 (24 Nov) | **Selesai** | Sesuai jadwal; `verify_h1` 589/589 & `verify_cgs_h2` 39/39 PASS |
| `MDE-H3-01`, `CGS-H3-02` | MDE/CGS | H3 09.15–13.00 | H3 (25 Nov) | **Selesai** | Sesuai jadwal; tag `dataset-v1` (`27d0b8f`) & segel holdout |
| `MLE-H3-01/02`, `RL-H3-02` (Gate 1) | MLE/RL | H3 11.00–17.00 | H3 (25 Nov) + regen H7 | **Selesai (Revisi H7)** | Gate 1 GO tepat waktu; RQ0 diregenerasi canonical di H7 (`ac136a2`) |
| `RL-H4-01`, `MDE-H4-01/02`, `CGS-H4-01` | RL/MDE/CGS | H4 09.15–17.00 | H4 (26 Nov) | **Selesai** | Sesuai jadwal; `masks.npz` stopgap dipakai `CGS-H5-01` sebelum `MDE-H4-02` mendarat |
| `MLE-H4-01..03`, `MLE-H5-01/02` | MLE | H4–H5 16.00 | H5 (27 Nov) | **Selesai (`A1`, `A3`)** | Tuning menghasilkan `n_lags=6` (`A1`); ablasi 1-epoch (`A3`) + fix `ANOM-07` (`21a2367`) |
| `CGS-H5-01` (Robustness) | CGS | H5 09.15–16.00 | H5 (27 Nov) | **Selesai (`A2`)** | Subset `p={10,50}` × 3 seed karena keterbatasan GPU 4 GB |
| `MDE-H5-01/02` (Repro & Data Card) | MDE | H5 09.15–17.00 | H5–H6 (27–28 Nov) | **Selesai** | Repro clone bersih oleh CGS selesai H6 pagi (`6874c0b`, `REPRODUCED OK`) |
| `MLE-H5-03`, `ALL-H5-01` (Gate 2) | MLE/ALL | H5 16.00–17.00 | **H6 pagi (28 Nov 11.15)** | **Mundur ~18 jam (`A4`)** | Audit H5 sempat `BLOCKED`; selesai setelah ambil-alih 200 run `g2_*` (`b0d0ff9`, tag `gate2-freeze`) |
| `MLE-H5-04` (Modul 4 Stretch) | MLE/RL | H5 (Stretch) | H6 siang (28 Nov) | **Selesai (Excluded)** | 15 run O1–O3 + 47 mask O3 (`886f635`); dikeluarkan dari holdout sesuai Gate 2 |
| `CGS-H6-01/02` (Holdout 1×) | CGS | H6 09.00–12.00 | H6 malam (28 Nov 21.13) | **Mundur ~9 jam** | Menunggu handoff `frozen_holdout_checkpoints_50runs.zip`; eksekusi 1× bersih (`ba5cb65`) |
| `MLE-H6-01`, `ALL-H6-01` (RL/CGS/MLE) | ALL | H6 12.00–17.00 | H6 malam – H7 pagi | **Selesai** | Analisis DM/regime/attention & draf `01..03, 05, 06` tuntas (`064f948`, `bd82e6b`) |
| `MDE-H6-01` & `ALL-H6-01` (MDE) | MDE/RL | H6 12.00–17.00 | **H7 siang (29 Nov)** | **Mundur ~18 jam** | `04_data.md`, `recompute_metrics.py`, `numbers_check.md` selesai (`1678336`, `52a17b5`, `0` mismatch) |
| `MLE-H7-01`, `CGS-H7-01`, `MDE-H7-01` | MLE/CGS/MDE | H7 09.00–16.30 | H7 (29 Nov) | **Selesai** | 3 paket `release/{code,climate,data}/` lulus audit (`6738bd7`, `05087e8`, `b5ac44a`) |
| `RL-H7-01` & `ALL-H7-01` (Gate 3) | RL/ALL | H7 09.00–16.30 | H7 (29 Nov) | **Selesai** | Laporan final v1.1 (`cc6c8e9`->`b5ac44a`), `GATE3.md`, `retro_sprint1.md`, `sprint2_plan.md` |

---

## 4. Aksi Perbaikan Proses untuk Sprint 2

1. **Kunci `.gitattributes` (`-text` / `eol=lf`) sejak hari pertama** untuk seluruh direktori rilis dan manifest checksum agar `sha256sum -c` tidak pernah gagal antar Windows dan Linux.
2. **Wajib uji *clean-clone* dengan lockfile sebelum Gate:** Eksperimen kunci (RQ0, validasi, holdout) dijalankan dari `requirements.lock.txt` / `environment.lock.yml` terkunci sejak awal agar tidak terjadi regenerasi di hari terakhir.
3. **Gunakan `float64` untuk seluruh pencatatan metrik akhir** di semua skrip pelatihan (termasuk `run_module4.py`) dan jalankan `scripts/recompute_metrics.py --tol 1e-6` otomatis sebelum setiap Gate.
4. **Alokasikan buffer komputasi GPU & handoff checkpoint H-1 sebelum Gate:** Hindari antrean sekuensial 200 run neural pada sore hari sebelum pembekuan; siapkan arsip checkpoint terverifikasi SHA-256 secara otomatis lewat skrip handoff.
5. **Sinkronkan paket artefak MDE (`graph_priors/`, `perturbations/`) ke kanal bersama sebelum eksperimen CGS/MLE dimulai** sehingga tidak diperlukan skrip stopgap lokal (`masks.npz`).
6. **Selesaikan perpanjangan baseline klimatologi (`2008–2017`) sebelum pembekuan `dataset_v1.1`** agar `0` NaN tersisa pada `rain_30d_anom` di seluruh tahun.
