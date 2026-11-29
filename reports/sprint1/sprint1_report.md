# Laporan Final Sprint 1 (`RL-H7-01`): *Climate-Conditioned Dynamic Graph Learning for Food Price Forecasting Under Extreme Weather and Climate Regime Shifts*

**Tim Renaro Lab, Indonesia**: Muhammad Alim Mustofa (`RL`, `@alim`) · Dio Ramadhany (`MDE`, `@dio`) · Agus Prasetya (`MLE`, `@agus`) · Muhammad Fariq Faqih (`CGS`, `@fariq`)  
**Versi & Tanggal**: `v1.1` — Integrasi Final H7 Lengkap (RL + MDE + MLE + CGS) · Minggu, 29 November 2026  
**Sumber Integrasi**: `reports/sprint1/{01_pendahuluan,02_related_work,03_metode,04_data,05_iklim_dan_regime,06_eksperimen_dan_hasil}.md`, `docs/data_card.md`, `docs/decisions/{ALL-H1-01,GATE1,GATE2}.md`, `docs/protocol_amendments.md`, `docs/protocol_audit.md`, `docs/holdout_seal.md`, `reports/qa/numbers_check.md`, `release/{code,climate,data}/`, `reports/holdout/`, `reports/rq0/`, `reports/synth/`, `reports/ablation/`, `reports/robustness/`, `reports/module4/`

| Metadata Integritas | Nilai Terverifikasi |
| :--- | :--- |
| **Repositori & Commit Dasar Integrasi** | `renaro-labs/rawit` · `main` @ `f8a5b3c` (mencakup `1678336` `MDE-H6-01`, `52a17b5` `ALL-H6-01 MDE`, `f8a5b3c` `MDE-H7-01`) · tag kanonik rilis kode `sprint1-final` @ `ac136a2` |
| **Dataset Beku (`dataset-v1`)** | `data/processed/dataset_v1/` (tag `dataset-v1` @ `27d0b8f`, kode build `62557c9`) · `content_hash.panel = fceeecbf5e9fc59be45274abd448402134b7121cade13c20b234529cd6a1e9de` · `split_hash = 411aec1a05c90fd698b2aa5aee84a03353e69b1e1d08a088ae78311124bd90ea` |
| **Protokol Evaluasi (`protocol-v1`)** | `docs/eval_protocol_v1.md` (tag `protocol-v1` @ `6c2e85e`, SHA-256 `624758fcd6e825e8...`) + Amandemen `A1–A4` (`docs/protocol_amendments.md`, dicatat pra-holdout) |
| **Pembekuan Gate 2 (`gate2-freeze`)** | Tag `gate2-freeze` (`783506f`) -> commit `b0d0ff98e36fdb10d9a9ef05bcf4ab3225cdf439` · `frozen/manifest.yaml` (SHA-256 `3693ab39a37043e5...`, 50/50 `ckpt.pt` terverifikasi, `best_baseline_on_validation = lgbm_c`) |
| **Pembukaan Holdout 1× (`CGS-H6-01`)** | `2026-11-28T21:13:19+07:00` oleh CGS (`@fariq`), commit `ba5cb65` (`reports/holdout/predictions/`, 50 file × 8.772 baris = 438.600 baris, tanpa run ulang) |
| **Status QA Angka (`MDE-H6-01`)** | **LULUS (`0` selisih tak terjelaskan)** — `scripts/recompute_metrics.py` (`tol = 1e-6`, `8.858` cek atas `266` parquet: `8.341 OK <= 1e-6`, `320` pembulatan tampilan `<= 0,005`, `195` float32 Modul 4 `rel <= 1e-7`, `2` gitignored terverifikasi *bottom-up* `<= 1e-6`); laporan di `reports/qa/numbers_check.md` & bagian data di `reports/sprint1/04_data.md`. |
| **Rilis Paket Publik (`H7`)** | `release/code/` (`80daf148...`), `release/climate/` (`4352c0e1...`), dan **`release/data/` (`MDE-H7-01`, `f8a5b3c`, 76 file, `SHA256SUMS ad21b799...`, `0` file harga PIHPS, disetujui RL)**. |

---

## 1. Ringkasan Eksekutif

Sprint 1 telah membangun dan mengaudit secara penuh kerangka benchmark *availability-safe* untuk peramalan harga cabai merah keriting antarprovinsi di Indonesia ($34$ provinsi, `2017-07..2026-10`, $458$ run terdokumentasi di `experiments/registry.csv` ditambah $51$ run canonical RQ0 dan $50$ prediksi holdout beku), lalu membuka segel holdout 2026 (`2026-06-01..2026-10-31`, didominasi `57,6%` rezim kering tanpa episode El Nino resmi) **tepat satu kali** setelah Gate 2.

| Pertanyaan | Jawaban 1 Kalimat | Bukti Utama & Rujukan `run_id` |
| :--- | :--- | :--- |
| **`RQ0`** | Penambahan fitur iklim wilayah asal pemasok berbobot BPS (`varian c`) menghasilkan peningkatan akurasi yang signifikan secara statistik dibandingkan iklim lokal saja (`varian b`) pada rezim `dry`, `el_nino`, `normal`, dan agregat `all`, meskipun tidak universal pada `la_nina`/`extreme_wet` dan tidak memenuhi ambang $\Delta\text{MAE} \ge 3\%$ pada regenerasi canonical. | Canonical `ac136a2` (`51` run `run_rq0.py`, $h=10$): `c` `6.857,20` vs `b` `6.976,50` (`all` $p=0{,}0051$, `dry` $p=0{,}0046$, `el_nino` $p=0{,}0271$); historis Gate 1 `20261125-1200_lgbm_{b,c}_O1..O3_s0..4` (`el_nino` $p=0{,}000117$, `dry` $+3{,}63\%$). |
| **`RQ1`** | Pada holdout 2026 yang didominasi kekeringan, **Modul 1 (`module1`) mencatat MAE terendah di seluruh horizon (`h=10`: `Rp7.452,6 ± 211,4/kg`, `-15,3%` vs `lgbm_c` `Rp8.800,5 ± 71,9/kg`)**, tetapi perbedaan tersebut baru berupa **dukungan arah positif dan belum signifikan secara statistik** (DM 1-sisi median $p = 0{,}0744$, `0/5` seed $< 0{,}05$) serta belum mengungguli `lgbm_c` pada validasi `O1–O3`. | `g2_module1_HOLDOUT_s0..4` vs `g2_lgbm_c_HOLDOUT_s0..4` (`reports/holdout/predictions/preds_{module1,lgbm_c}_s0..4.parquet`; `g2_*_O1..O3_s0..4`); uji sintetis `module1_default` (`MAE lag = 0,526`, `AUROC = 1,000`, `Spearman dry-only = 0,636 < 0,70`). |
| **`RQ2`** | Pada holdout 2026, `module1` menghasilkan *Worst-Regime MAE* terendah di antara model non-naif (`Rp8.065,5` vs `lgbm_c` `Rp9.973,4`) dan kesenjangan `dry − normal` lebih kecil (`+1.495,8` vs `+2.885,2`), sedangkan `module23` justru lebih tinggi MAE-nya di holdout (`Rp8.064,7 ± 467,2`), varians seed model neural masih lebih besar daripada `lgbm_c` (`sd 211,4` vs `71,9`), dan kontras OOD El Nino tidak dapat diuji karena RONI resmi tetap `neutral` (`0` hari `el_nino`). | `g2_{module1,module23,lgbm_c}_HOLDOUT_s0..4` (`reports/holdout/metrics_by_regime.csv`); ablasi `ablation_{full,no_gate,no_lag,no_climate,no_calendar}_O1..O3_s0..4` (75 run, `no_gate` $+6{,}71\%$, `no_calendar` $-5{,}35\%$). |
| **`RQ3`** | Modul 1 lebih tahan daripada `Graph WaveNet` terhadap kesalahan spesifikasi prior graf BPS hingga $p = 50\%$ dan *joint shift* pada uji `O3` (`rewire p50`: $+1{,}06\%$ vs `gwn` `drop p50` $+2{,}29\%$, *joint shift* maks $+2{,}19\%$ vs $+5{,}22\%$), dan ekstensi Modul 4 (`MLE-H5-04`) memangkas lonjakan `rewire p50` sebesar $68\%$ terhadap `module23` dengan kompromi sedikit kenaikan galat pada uji bersih. | `h4_module1_O3_bps_s0..4` (test-mode 47 mask), `robustness_{module1,gwn}_*_s0..2` (42 run retrain), serta `h5_module4_O1..O3_s0..4` (15 run + 47 mask `O3`, dikeluarkan dari holdout Sprint 1). |

- **Keputusan Gate 1 (`docs/decisions/GATE1.md`, 25 Nov 2026)**: **GO penuh** — `34/34` provinsi lolos cakupan $\ge 90\%$ selama 8 tahun penuh (`98,30%` agregat), `10/10` uji anti-kebocoran lulus, dan sinyal RQ0 memenuhi kriteria 5b (`DM p < 0,05`). Pada regenerasi canonical 29 Nov 2026 (`ac136a2`), **keputusan GO tetap sah melalui kriteria 5b**, namun kriteria 5a berubah menjadi tidak lulus (`+1,71%`, `1/3` origin) dan dicatat transparan.
- **Keputusan Gate 2 (`docs/decisions/GATE2.md`, 28 Nov 2026)**: **GO — Pembekuan `gate2-freeze` (`b0d0ff9`)** — `200/200` run `g2_*` selesai pada `split_hash` identik dan `epochs = 10` seragam (`A4`), `50/50` SHA-256 `ckpt.pt` terverifikasi di `frozen/manifest.yaml`, uji kering `scripts/predict.py` `50/50` `O3` identik (`maxdiff = 0,00e+00`), audit protokol `10/10` LULUS, `best_baseline_on_validation = lgbm_c`, serta `module1_none` dan `module4` resmi `dikeluarkan dari holdout`.
- **Rekomendasi Gate 3 (Sprint 2)**: **Jalur B (Benchmark *Availability-Safe* + Bukti Empiris Terkontrol) dengan Backlog Penguatan Metode Terarah**, karena kriteria Jalur A penuh (*RQ1 positif signifikan di validasi dan holdout*) belum terpenuhi (`lgbm_c` unggul di validasi; DM holdout `p = 0,0744 >= 0,05`), sementara bukti arah holdout `module1` (`-15,3%` di $h=10$, `-23,3%` di $h=20$) dan integritas benchmark sangat kuat.

---

## 2. Pendahuluan

Harga eceran pasar tradisional **cabai merah keriting** merupakan salah satu pemicu utama volatilitas inflasi pangan di Indonesia. Struktur produksi yang terkonsentrasi di sentra tertentu (Jawa Timur, Jawa Tengah, Jawa Barat, Sumatera Utara, Sulawesi Selatan) sementara konsumsi tersebar di $34$ provinsi menciptakan ketergantungan harga antarwilayah yang bersifat berarah dan berjeda (*lagged*). Ketika sentra pemasok mengalami kekeringan berkepanjangan (*dry spell*), curah hujan ekstrem 5-harian, atau pergeseran fase ENSO, kekuatan transmisi dan jeda waktu antarprovinsi dapat berubah sehingga model deret waktu konvensional maupun ST-GNN berstruktur statis rentan mengalami lonjakan galat tepat pada rezim iklim yang paling kritis bagi peringatan dini (*early warning*) horizon $5$–$20$ hari kerja.

Di literatur pemodelan graf harga pertanian dan deret waktu multivariat, terdapat celah metodologis yang terukur: (i) model graf dinamis harga pertanian mutakhir seperti **RCSGNet** (Bai & Wang, 2026) dan **MarketDNA** (Zhu dkk., 2026) menyimpulkan rezim pasar secara laten dari histori harga semata (*price-only*) tanpa variabel iklim eksogen dan tanpa distribusi jeda per edge; (ii) model graf peka jeda seperti **MillGNN** (2025) dan **SAMSGL** (2023) tidak mengondisikan distribusi jeda pada iklim fisik wilayah asal dan tidak dievaluasi pada pergeseran rezim iklim OOD; dan (iii) studi yang memasukkan cuaca ke GNN harga pertanian (**CGNN**, 2023; **Min et al.**, 2025) memperlakukannya sebatas fitur lokal node tanpa distribusi jeda terkondisi iklim wilayah asal.

Untuk menguji hipotesis bahwa pengondisian bobot graf berarah dan distribusi jeda per edge pada iklim fisik wilayah asal menghasilkan sinyal dini yang lebih tahan terhadap rezim iklim jarang, Sprint 1 merumuskan empat pertanyaan penelitian yang dapat difalsifikasi: **`RQ0`** (kelayakan sinyal iklim asal pada LightGBM, Gate 1), **`RQ1`** (efektivitas Modul 1 melawan baseline temporal, ST-GNN generik, ala MillGNN, dan ala RCSGNet pada *backbone*, split, dan 5 seed identik, plus uji pemulihan jeda sintetis), **`RQ2`** (ketahanan rezim terburuk, degradasi OOD, dan stabilitas seed pada Modul 2–3), serta **`RQ3`** (ketahanan terhadap kesalahan spesifikasi prior graf BPS $10\%$–$50\%$ dan pergeseran simultan iklim–graf).

Kontribusi Sprint 1 disusun berurutan dari yang paling kokoh menuju metodologis, seluruhnya berkualifikasi *"sepengetahuan kami"*:
1. **Benchmark & Protokol Evaluasi Terstratifikasi Rezim (Kontribusi Utama)**: *Sepengetahuan kami*, kerangka benchmark harga cabai antarprovinsi Indonesia pertama ($34$ provinsi, hari kerja 2018–2026) yang menyatukan aturan *availability-safe* (`available_at <= t`), *rolling-origin* berembargo 20 hari kerja, holdout tersegel dibuka 1×, evaluasi lintas lima rezim iklim fisik dengan `Worst-Regime MAE`, dan uji perturbasi prior graf $10\%$–$50\%$.
2. **Bukti Empiris Terkontrol (Hasil Positif & Negatif)**: *Sepengetahuan kami*, perbandingan *head-to-head* yang adil pada *backbone* GRU dan 5 seed identik antara pengondisian iklim asal, rezim laten berbasis harga, dan lag tanpa iklim—termasuk pelaporan jujur atas pembalikan peringkat validasi vs holdout, ketiadaan signifikansi DM pada holdout 86 hari, serta keterbatasan kalender dan ENSO.
3. **Formulasi Metode (*Climate-Conditioned Directed Lag Graph*)**: *Sepengetahuan kami*, belum ada ST-GNN harga cabai antarprovinsi Indonesia yang mengondisikan distribusi jeda per edge berarah (`n_lags = 6` pentad pada data riil sesuai Amandemen `A1`, `L = 8` pada sintetis, plus slot `null`) pada indikator iklim fisik provinsi asal ($c_{j,\le t}$). Mekanisme *reliability gating* (Modul 2–3) dan regularisasi *robustness* (Modul 4) diposisikan jujur sebagai komponen pendukung, bukan klaim penemuan arsitektur umum baru.

**Ruang Lingkup (*Scope A*) dan Batas Non-Kausal**: Sprint 1 berfokus pada harga eceran pasar tradisional Cabai Merah Keriting (`price_type = 1`, PIHPS; SP2KP sebagai validasi silang) pada $34$ provinsi struktur lama. Seluruh bobot perhatian $A^{(\ell)}_{ij,t}$ diinterpretasikan secara ketat sebagai **dependensi prediktif berarah yang bergantung pada kondisi iklim**, **bukan** bukti kausalitas struktural dan **bukan** estimasi tonase arus pasokan fisik.

---

## 3. Related Work

Penelitian ini berada pada persimpangan empat kelompok literatur utama (`docs/positioning.md`, catatan literatur `docs/lit/{rcsgnet,marketdna,millgnn,sdgf,steve}.tex`, dan `reports/sprint1/02_related_work.md`):
1. **ST-GNN & Graf Harga Pertanian**: **Graph WaveNet** (Wu dkk., 2019) dan **MTGNN** (Wu dkk., 2020) memperkenalkan pembelajaran adjacency adaptif yang statis sepanjang inferensi. Pada harga pertanian, **RCSGNet** (Bai & Wang, 2026) dan **MarketDNA** (Zhu dkk., 2026) memodelkan graf dinamis lewat *state* laten endogen berbasis harga saja (*price-only*, tanpa iklim dan tanpa jeda per edge), sementara **CGNN** (2023) dan **Min et al.** (2025) menyertakan cuaca hanya sebagai fitur lokal node.
2. **Graf Berarah Peka Jeda (*Lag-Aware*)**: **MillGNN** (2025) dengan *decay-aware attention* ($-\lambda\ell$) dan **SAMSGL** (2023) dengan penyelarasan FFT mempelajari jeda antarvariabel dari kemiripan deret input tanpa pengondisian iklim fisik asal; **CRAFormer** (2025/2026) menggabungkan lag dan hujan pada mekanika longsor satu situs geoteknik, bukan jaringan pasar multiregional.
3. **Ketahanan OOD & Fusi Statis-Dinamis**: **DRAN** (2025), **SDGF** (2025), **STEVE** (Ji dkk., 2025), dan **DynaSTar** (Hao dkk., 2026) menunjukkan bahwa *static-dynamic gating* dan pemodelan *confounder* laten sudah mapan di literatur umum, sehingga studi ini tidak mengklaim mekanisme *gating* atau *invariance* sebagai kebaruan umum.
4. **Harga Pangan & Cuaca Wilayah Sumber**: Studi **harga teh Sri Lanka** (2026) membuktikan manfaat fitur cuaca wilayah sumber berjeda 1–3 minggu dalam kerangka regresi deret waktu non-graf, tanpa struktur spasial dinamis ataupun uji perturbasi prior perdagangan.

| Paper | Kel. | Graf Berarah / Dinamis | Jeda per Edge ($\ell$) | Kondisi Pembentuk Graf | Iklim Eksogen | Uji OOD Rezim | Uji Prior Graf Keliru |
| :--- | :---: | :---: | :--- | :--- | :--- | :---: | :---: |
| **RCSGNet** (2026) | 1 | Ya / Ya | Tidak | Laten (state pasar dari harga) | Tidak (*price-only*) | Tidak | Tidak |
| **MarketDNA** (2026) | 1 | Ya / Ya | Tidak | Laten diskret (token harga) | Tidak (*price-only*) | Tidak | Tidak |
| **CGNN** (2023) | 1 | Tidak / Tidak | Tidak | Statis (lokasi) | Ya (fitur node saja) | Tidak | Tidak |
| **Min et al.** (2025) | 1 | Ya / Ya | Tidak | Laten (*self-attention*) | Ya (fitur node saja) | Tidak | Tidak |
| **MillGNN** (2025) | 2 | Ya / Ya | Ya (peluruhan $-\lambda\ell$) | Teramati dari jendela input | Tidak | Tidak | Tidak |
| **SAMSGL** (2023) | 2 | Ya / Ya | Ya (FFT *series-aligned*) | Teramati dari jendela input | Tidak (graf harga) | Tidak | Tidak |
| **CRAFormer** (2025/26) | 2 | Ya / Semi-statis | Ya (DAG lokal longsor) | Peran kausal *d-separation* | Ya (hujan lokal) | Tidak | Tidak |
| **DRAN** (2025) / **SDGF** (2025) | 3 | Ya / Ya | Tidak | Laten / *gate* statis-dinamis | Tidak | Tidak | Tidak |
| **STEVE** (2025) / **DynaSTar** (2026) | 3 | Ya / Ya | Tidak | *Confounder* laten (trafik) | Tidak langsung | OOD trafik | Tidak |
| **Teh Sri Lanka** (2026) | 4 | Tanpa graf | Jeda fitur 1–3 minggu | Tanpa graf | Ya (cuaca sumber) | Tidak | Tidak |
| **Studi ini (Renaro, 2026)** | **1–4** | **Ya / Ya ($j \to i$)** | **Ya (`n_lags=6` riil [A1]; `L=8` sintetis; +`null`)** | **Teramati: iklim fisik provinsi asal ($c_{j,\le t}$)** | **Ya (asal & lokal, `available_at <= t`)** | **Ya (5 rezim + *Worst-Regime MAE*)** | **Ya (perturbasi `bps_mask` 10–50% + `none`)** |

---

## 4. Data

Seluruh komponen data pasar, kalender, prior perdagangan, dan tata kelola rilis diintegrasikan langsung dari bagian data MDE (`reports/sprint1/04_data.md`, `MDE-H6-01` / `ALL-H6-01`, commit `52a17b5`), *Data Card* final (`docs/data_card.md`, `MDE-H5-02`), laporan QA dataset (`reports/qa/dataset_v1.md`, ditandatangani MDE + CGS 25 Nov 2026), uji reproduksi `MDE-H5-01`, dan paket rilis data turunan `MDE-H7-01` (`release/data/`, commit `f8a5b3c`).

### 4.1 Sumber Data, Cakupan Panel, dan Heatmap (`MDE-H1-03`, `MDE-H6-01`)

- **Enam Sumber Resmi & Panel `dataset_v1` (tag `dataset-v1` @ `27d0b8f`, kode build `62557c9`)**: Panel harian memadukan **PIHPS Bank Indonesia** (Cabai Merah Keriting `com_14`: tipe 1 pasar tradisional `2017-07..2026-05` dan tipe 4 produsen `2019..2026-05`), **CHIRPS v3.0** (`final/sat`), **NOAA CPC RONI** (vintage `2026-11-22`), **BPS Poldis 2022 & produksi** (Satudata Pertanian 2024 + BPS WebAPI 2017–2023), **Kalender SKB 3 Menteri & sidang isbat Kemenag**, serta **SP2KP Kemendag** khusus validasi silang. Rentang shared `2017-07-03..2026-05-29` membentuk `2.242` hari kerja PIHPS (tanggal dengan `>= 50%` provinsi melapor) × `34` provinsi struktur lama = **`76.228` baris**, `36` kolom (`dataset_v1/feature_dict.csv`).
- **Cakupan & Target Tanpa Imputasi**: Target harga eceran (`price_type = 1`, Rp/kg) teramati pada **`74.929 / 76.228` baris (`98,30%`)** tanpa imputasi; seluruh **`34 / 34` provinsi** lulus syarat cakupan Gate 1 ($\ge 90\%$ selama **8 / 8 tahun penuh** `2018–2025`, lima sel provinsi-tahun terendah tetap `>= 93,0%`: Jambi 2023 `93,0%`, Sumsel 2023 `94,6%`, Sumbar 2023 `95,7%`, Kaltim 2023 `96,5%`, Kalbar 2024 `96,6%`; `reports/qa/coverage_pihps.csv`). Periode pemanasan Jul–Des 2017 bersifat parsial di DIY (`46,0%`), NTT (`54,8%`), dan Maluku Utara (`62,1%`).
- **Hash Integritas (`dataset_v1/VERSION`)**: `panel = fceeecbf5e9f...`, `target = 82ae4682f0a6...`, `nodes = f09b2776026f...`, `bps_mask = c3719e4e79f1...`, dan `split_hash = 411aec1a05c90fd698b2aa5aee84a03353e69b1e1d08a088ae78311124bd90ea`.
- **Pola Missing yang Diketahui (`reports/qa/dataset_v1_missing.csv`)**: `price` `1,70%` (terburuk Maluku Utara `4,2%`, DIY `3,9%`, NTT `3,6%`); fitur harga *as-of* `0,28%–1,24%`; `prod_price_lag1` `23,78%` (mulai 2019; DKI Jakarta & Bali `100%` kosong, Maluku Utara `82,3%`); `rain_30d_anom` `4,28%` (`1.088` baris NaN seragam di 34 provinsi pada pentad 2–4 setiap awal Januari akibat tepi baseline 2017); fitur iklim lain, RONI, dan 10 fitur kalender `0,00%`.

![Heatmap cakupan PIHPS per provinsi-tahun](../qa/coverage_heatmap.png)

*Gambar 4.1 — Heatmap cakupan harga eceran PIHPS Cabai Merah Keriting tipe 1 per provinsi dan tahun (`2017–2026`, `reports/qa/coverage_heatmap.png`, `MDE-H1-03`/`04_data.md`). Seluruh 34 provinsi melampaui `>= 90%` pada 8/8 tahun penuh 2018–2025.*

### 4.2 Cleaning Harga, Kalender Resmi, Mask BPS, dan Graph Prior (`MDE-H2-01..03`, `MDE-H4-01/02`)

- **Cleaning Harga & Validasi Silang SP2KP (`MDE-H2-01`, `reports/qa/prices_clean.md`)**: `261` baris rusak (`Dum`) dibuang dari `139.265` baris mentah menjadi `139.004` baris (`0` duplikat kunci, `0` nama tak dikenal). Deteksi outlier memakai median bergulir 21 hari kerja terpusat pada `log(price)` dengan ambang $| \log p - \text{median} | > 5 \cdot \text{MAD}$ (lantai `0,02`); hanya *spike-and-revert* ($\le 2$ hari kerja searah di luar jendela Idulfitri..+10 hari) yang di-NaN-kan: **`790` titik (`0,591%`, di bawah ambang `1%`: `779` tipe 1, `11` tipe 4)**, sementara `49` lonjakan Lebaran dipertahankan. Flag non-destruktif (`flag_outlier = 923`, `flag_post_lebaran = 4.435`, `flag_carry_forward` tipe 1 `2,3%` / tipe 4 `95,1%`) tidak masuk `target.parquet`. Validasi silang terhadap **SP2KP Kemendag** (`2024-02..2026-05`, `reports/qa/sp2kp_crosscheck.csv`) menghasilkan korelasi log-harga median **`0,935`** (tertinggi Jabar `0,985`, Aceh `0,984`, Jatim & Sumut `0,983`), dengan `5/34` provinsi mencatat median `|selisih| > 15%` (Maluku Utara `29,6%`, Sumsel `24,8%`, Maluku `23,6%`, Papua Barat `18,4%`, Papua `17,7%`).
- **Kalender Resmi (`MDE-H2-02`, `reports/qa/calendar.md`)**: `3.652` hari penuh (`2017-01-01..2026-12-31`) tanpa celah dengan 10 fitur `known_in_advance` (`is_holiday`, `is_cuti_bersama`, `is_ramadan`, `days_to_lebaran`, `days_to_iduladha`, `is_natal_tahunbaru`, `is_post_lebaran`, `dow`, `month`, `doy`), 69 hari cuti bersama dari SKB 3 Menteri final, dan tanggal Idulfitri/Iduladha dari sidang isbat Kemenag (tiap baris memiliki `source_url`). Aturan hari kerja cocok `98,2%` dengan PIHPS aktual; PIHPS tetap melapor pada `47/62` hari cuti bersama hari kerja sehingga cuti bersama tidak dianggap hari libur PIHPS.
- **Mask BPS & Varian Graph Prior (`MDE-H2-03`, `MDE-H4-01/02`)**: Matriks prior utama `bps_mask.npy` ($34 \times 34$, `A[i, j] = 1` berarti asal $j \to$ tujuan $i$, diagonal `0`) didigitasi dari *BPS Distribusi Perdagangan Komoditas Cabai Merah 2022* (Poldis) dengan audit PyMuPDF **`195/195` cocok (`0,00%` selisih)** dan simetri bilateral `96/99` (`2` typo BPS terkonfirmasi narasi `2,02% < 5%` -> `97` edge bersih; seluruh `99` edge tercetak dimuat literal, densitas **`8,82%`**, biner tanpa bobot tonase; pemasok teratas Jatim `16`, Jateng `15`, Sulsel `9`; Papua `94` berderajat `0` memakai fallback 3 provinsi terdekat untuk RQ0). Tiga varian pembanding dibangun (`graph_priors/meta.json`): `distance` (`170` edge, `15,2%`, $k=5$, $\sigma = 1.337{,}8\text{ km}$), `surplus_deficit` (`115` edge, `10,2%`, produksi 2017 vs SP2020 — hanya `16/115` beririsan dengan `bps`), dan `none` (`1.122` edge, `100%`). Untuk `RQ3`, dibangun `45` matriks perturbasi (`drop`, `add`, `rewire` × $p \in \{10..50\}\%$ × seed `0..2`) dengan Jaccard menurun monoton (`drop` `0,899->0,495`, `add` `0,908->0,664`, `rewire` `0,817->0,329`).

![Perbandingan empat varian graph prior](../figures/graph_priors.png)

*Gambar 4.2 — Perbandingan struktur empat varian graph prior (`bps`, `distance`, `surplus_deficit`, `none`; `reports/figures/graph_priors.png`, `MDE-H4-01`/`04_data.md`).*

### 4.3 Reproduksibilitas (`MDE-H5-01`), QA Angka (`MDE-H6-01`), dan Rilis Data Turunan (`MDE-H7-01`)

- **Reproduksi Lintas Mesin (`MDE-H5-01`)**: Pipeline satu perintah (`scripts/make_dataset.py`) lulus **`REPRODUCED OK`** di dua mesin berbeda: MDE Windows Python 3.14 (`67` test, `4/4` `content_hash` identik), MDE Linux Python 3.10 (`<= 4e-10` numerik saat iklim dihitung ulang), dan **clone bersih CGS** (`6874c0b`, Windows 11 Python 3.15, iklim dihitung ulang dari CHIRPS mentah: **`4/4` `content_hash` bit-exact identik, `52` test lulus**).
- **QA Angka Independen (`MDE-H6-01`, commit `1678336`)**: Skrip `scripts/recompute_metrics.py` menghitung ulang MAE/RMSE/sMAPE secara independen dari **`266` berkas parquet** (`200` run `g2_*` + `15` run `h5_module4_*` + `50` prediksi holdout `438.600` baris + `1` parquet sintetis `lag_true_vs_hat.parquet`) serta agregasi *bottom-up* `ablation_val.csv` (`825` baris), `robustness_val.csv` (`6.648` baris), `rq0_results.csv` (`867` baris), dan 100% angka tabel laporan (`8.858` titik uji total): **`8.341` `OK <= 1e-6`**, `320` pembulatan tampilan 2 desimal (`<= 0,005`), `195` akumulasi `float32` `run_module4.py` (`rel <= 1,0e-7`), `2` kategori lokal gitignored (`ablation_*`, `robustness_*`) yang 100% agregasi CSV-nya lulus `<= 1e-6`, dan **`0` selisih tak terjelaskan** (`reports/qa/numbers_check.md`).
- **Paket Rilis Data Turunan (`MDE-H7-01`, commit `f8a5b3c`)**: Paket `release/data/` (`76` berkas, `SHA256SUMS ad21b799...`) menyediakan panduan unduh ulang PIHPS (`python -m renaro.data.pihps` + parameter `GetGridDataKomoditas` + hash verifikasi di `release/data/README.md`), lisensi & sitasi lengkap per sumber (`release/data/SOURCES.md`), serta data turunan non-harga yang disetujui RL (`bps_mask/`, `graph_priors/`, `45/45` `perturbations/` bit-exact, `calendar/`, `ref/`, `schema/`, `coverage/`). Audit bebas data harga PIHPS lulus (`0` file `.parquet`, `0` harga mentah PIHPS/SP2KP, `0` data holdout).

---

## 5. Iklim dan Regime

Seluruh lapisan iklim, aturan ketersediaan, label regime evaluasi, dan pembukaan holdout disarikan dari laporan CGS (`reports/sprint1/05_iklim_dan_regime.md`, `docs/regime_definitions.md`, `docs/holdout_seal.md`, dan `reports/holdout/QA_predictions.md`; verifikasi `verify_h1.py` `589/589` PASS dan `verify_cgs_h2.py` `39/39` PASS).

### 5.1 Curah Hujan CHIRPS v3, Pembobotan, dan Indeks Pentad

- **CHIRPS v3.0 `final/sat`** (`2017-01-01..2026-05-31`, `113` bulan / `3.438` hari, resolusi $0{,}05^\circ$) diagregasi ke $34$ provinsi (`116.892` baris, `0` nilai `rain_mm` hilang) memakai matriks bobot kab/kota→piksel (`514` kab/kota dari geoBoundaries ADM2, `61.825` sel nonzero, `42` kota kecil memakai *fallback* 9 piksel terdekat). Tahun `2017–2024` memakai bobot luas wilayah; tahun `2025–2026` memakai pangsa produksi cabai 2024 (`1.469.325,119` ton, Satudata Pertanian dataset 392) sesuai aturan `y-1` tanpa fabrikasi angka 2025/2026.
- **Disagregasi Pentad & Baseline 2017**: Karena CHIRPS harian adalah **disagregasi dari akumulasi pentad (5-harian)**, seluruh indeks kekeringan dan ekstrem didefinisikan pada resolusi pentad (`23.052` baris = $34 \times 678$ pentad): `rain_pentad_anom`, `rain_30d_anom`, `dry_spell_days` ($5 \times$ jumlah pentad beruntun $< 5\text{ mm}$), dan `extreme_5d` ($> p_{95}$ baseline). Baseline klimatologi menggunakan **tahun 2017 saja** (aturan pra-2018), yang menghasilkan laju baseline `extreme_5d = 5,56%` serta `1.088` nilai NaN `rain_30d_anom` di pentad 2–4 setiap awal Januari (keterbatasan baseline satu tahun yang diprioritaskan untuk diperpanjang ke 2008–2017 pada Sprint 2).

### 5.2 Aturan Ketersediaan (`available_at <= t`) dan Definisi 5 Regime (*Eval Only*)

Tujuh keluarga fitur diatur ketat di `reports/qa/availability.csv` dan digabung via `merge_asof(..., direction="backward")`: **PIHPS** (`next_workday`, lag 1 hari kerja), **CHIRPS `final/sat`** (Opsi B: `pentad_end + 2` hari kalender; `prelim/sat` lag 5 hari untuk sensitivitas), **NOAA CPC RONI** (`vintage_or_conservative_3m`: awal bulan `center_month + 3`; `915` musim *shared* hingga FMA 2026), **bobot produksi** (`year_plus_1`), dan **kalender** (`known_in_advance`). Uji otomatis `tests/test_no_leakage.py` lulus penuh (`15/15` di mesin lengkap; `12 PASS / 0 FAIL / 3 SKIP` di clone tanpa `data/interim/`).

Label regime (`data/interim/regime_labels.csv`, `116.892` baris, **EVAL ONLY — 0 kolom di panel/fitur**) ditetapkan dengan urutan prioritas **`dry` > `extreme_wet` > `el_nino` > `la_nina` > `normal`**:
- `dry`: `rain_pentad_mm < p20_global` selama $\ge 3$ pentad berturut-turut (`8,4%` *shared*);
- `extreme_wet`: `extreme_5d == 1` (`6,1%` *shared*);
- `el_nino` (`10,9%`) & `la_nina` (`49,9%`): fase episode resmi NOAA RONI ($\pm 0{,}5$ selama $\ge 5$ musim beruntun) secara *as-of*;
- `normal` (`24,8%`): di luar keempat kondisi di atas.
Split evaluasi `CGS-H4-01` (`reports/qa/eval_splits_summary.md`) memenuhi $\ge 200$ observasi pada `5/5` regime di `O1 test` dan `O2 test`, serta `4/5` regime di `O3 test` (tanpa `el_nino`).

### 5.3 Pembukaan Holdout 1× (`CGS-H6-01`) dan Karakterisasi Iklim Holdout (`CGS-H6-02`)

Segel holdout (`D:\renaro_sealed\holdout_v1\panel_v1`, `79.832` baris total; bagian holdout `3.604` baris = `106` hari kerja `2026-06-02..2026-10-30`, prefix `< 2026-06-01` 0 mismatch vs `dataset_v1`) dibuka **satu kali** oleh CGS pada **`2026-11-28T21:13:19+07:00`** (`docs/holdout_seal.md`, commit `ba5cb65`). Verifikasi pra-inferensi lulus penuh (`50/50` SHA-256 `ckpt.pt` dari `frozen_holdout_checkpoints_50runs.zip` cocok `frozen/manifest.yaml`, `196/196` file sealed, `6/6` panel), menghasilkan `50` berkas prediksi (`8.772` baris/file = `438.600` baris, *decision date* `2026-06-02..2026-10-02`, *target date* maks `2026-10-29`, 0 model luar manifest).

**Karakterisasi iklim holdout (`reports/holdout/regime_labels_holdout.csv`, `5.202` baris harian, divalidasi `0` mismatch pada `116.892` baris *shared*)**:
- **Dominasi kekeringan ekstrem**: `dry` **`2.995` hari (`57,6%`)**, `normal` `2.176` (`41,8%`), `extreme_wet` hanya **`31` hari (`0,6%`, atau `13` observasi/horizon pada panel kerja — `CI lebar`)**, **`el_nino = 0`**, dan **`la_nina = 0`**.
- **Catatan Kritis ENSO**: Meskipun RONI mentah (`raw_phase`) telah melampaui $+0{,}5$ sejak MJJ hingga ASO 2026 (`+0,97` s.d. `+1,97`), aturan resmi 5 musim beruntun belum menetapkan episode El Nino hingga ASO 2026 sehingga seluruh label resmi berstatus `enso_phase = neutral`. Oleh karena itu, holdout 2026 **tidak boleh disebut "El Nino holdout" secara label resmi**, melainkan *holdout dominan kering pada fase pemanasan RONI positif*. Anomali hujan paling kering tercatat di Sulawesi Selatan (`-2,83`, `148/153` hari kering), Papua Barat (`-2,76`), Maluku (`-2,65`), dan Papua (`-2,49`), sementara hanya Sumatera Utara (`+0,35`), NTB (`+0,38`), dan Bali (`+0,07`) yang positif (`reports/holdout/fig_rain_anom_holdout.png`).

![Peta anomali hujan pentad holdout](../holdout/fig_rain_anom_holdout.png)

*Gambar 5.1 — Anomali curah hujan pentad per provinsi pada periode holdout Juni–Oktober 2026 (`reports/holdout/fig_rain_anom_holdout.png`, CGS-H6-02).*

---

## 6. Metode

Rincian formulasi lengkap tersedia pada `reports/sprint1/03_metode.md` (diperbarui H6, commit `064f948`). Secara ringkas:
- **Backbone & Ruang Masalah**: Untuk $N = 34$ node pada jendela input $W = 60$ hari kerja dan horizon $h \in \{5, 10, 20\}$ (utama $h = 10$), seluruh model graf neural berbagi *encoder* GRU 1 lapis ($d_h = 64$), normalisasi hanya dari data latih, pelatihan pada skala `log(price)` dengan MAE ter-mask (`y_mask == True`), dan evaluasi pada skala Rp/kg setelah `exp`.
- **Modul 1 (*Metode Inti*, `src/renaro/models/module1.py`)**: Mempelajari bobot perhatian berarah sekaligus distribusi bin jeda pentad yang dikondisikan pada iklim fisik provinsi asal ($c_{j,\le t}$ pada 8 pentad terakhir):
  $$A^{(\ell)}_{ij,t} = \operatorname{softmax}_{j,\ell}\!\Big[\phi_\theta\!\big(h_{i,\le t},\, h_{j,\le t},\, e_{j,t},\, s_{ij},\, \ell\big)\Big], \qquad \ell \in \{1, \dots, n_{\text{lags}}\},$$
  dilengkapi *candidate mask* prior BPS dan opsi slot `null` (pesan nol). Sesuai **Amandemen `A1`**, seluruh model graf berjeda data riil (`module1`, `lag_graph`, `module23`, `module4`) memakai **`n_lags = 6`** bin pentad (berdasarkan tuning validasi `O1`, `h4_module1_tuning.csv`), sedangkan generator uji sintetis mempertahankan **`L = 8`** bin.
- **Modul 2–3 (`src/renaro/models/module23.py`)**: Memadukan pesan adaptif Modul 1 ($H^{\mathrm{adapt}}_{t,i}$) dan cabang graf statis bebas iklim ($H^{\mathrm{stable}}_{t,i}$) lewat *reliability gate* $z_{t,i} = g_{t,i}\odot H^{\mathrm{adapt}}_{t,i} + (1 - g_{t,i})\odot H^{\mathrm{stable}}_{t,i}$ dari sinyal `shock`, `rel`, dan `shift` yang seluruhnya *as-of* $\le t$.
- **Modul 4 (*Stretch*, `src/renaro/models/module4.py`, `MLE-H5-04`)**: Menambahkan tiga penalti di atas Modul 2–3 (`prior: soft_bps`): sensitivitas perturbasi graf $\lambda_{\mathrm{pert}}\|f(X,A)-f(X,\tilde{A})\|_1$ (`0,15`), varians risiko lintas-kelompok kausal V-REx $\lambda_{\mathrm{vrex}}\operatorname{Var}_g(\mathcal{R}_g)$ (`5,0`, 3 kuantil `rain_30d_anom` asal $\le t$, 0 akses `regime_labels.csv`), dan prior lunak $\lambda_{\mathrm{prior}}\|A\odot(1-M_{\mathrm{bps}})\|_1$ (`0,05`). Dieksekusi pada `O1–O3` (`15` run + `47` mask `O3`) dan **dikeluarkan dari holdout Sprint 1** sesuai Gate 2.
- **10 Model Beku Gate 2 & Protokol**: Delapan model wajib (`seasonal_naive`, `lgbm_c`, `gwn`, `mtgnn`, `latent_regime` ala RCSGNet, `lag_graph` ala MillGNN, `module1` prior `bps`, `module23`) plus 2 pendamping (`naive_last`, `lgbm_a`) dijalankan pada split identik (`O1`: uji 2023; `O2`: uji 2024; `O3`: uji 2025–Mei 2026; `HOLDOUT` refit: latih $\le$ 2025-12-31, val Jan–Mei 2026, embargo 20 hari kerja), 5 seed (`0..4`), dan anggaran seragam **`epochs = 10, patience = 10`** untuk seluruh 6 model neural (**Amandemen `A4`**). Keempat amandemen (`A1` `n_lags=6`, `A2` subset retrain `CGS-H5-01`, `A3` 1-epoch ablasi `MLE-H5-02` + fix `ANOM-07`, `A4` seragam 10 epoch Gate 2) dicatat di `docs/protocol_amendments.md` **sebelum holdout dibuka**.

---

## 7. Eksperimen dan Hasil

Seluruh angka di bagian ini terverifikasi langsung terhadap berkas CSV/parquet sumber dan dipetakan lengkap ke `run_id` pada **Lampiran A**.

### 7.1 Uji Sinyal `RQ0` dan Gate 1 (`MLE-H3-02` & Regenerasi Canonical `MLE-H7-01`)

Pada 29 November 2026 (`ac136a2`, tag `sprint1-final`), uji reproduksi *clean-clone* menemukan bahwa angka LightGBM RQ0 tanggal 25 Nov 2026 tidak dapat direproduksi ulang secara identik dari *environment lock*, sehingga `reports/rq0/` diregenerasi resmi sebagai angka **canonical** sementara hasil historis 25 Nov diarsipkan di `reports/rq0/archive_2026-11-25/` (`reports/rq0/REGENERATED_2026-11-29.md`). Keduanya disajikan secara transparan:

| Origin / Rezim ($h=10$) | `seasonal_naive` | `naive_last` | `(a)` Canonical [Arsip] | `(b)` Canonical [Arsip] | `(c)` Canonical [Arsip] | $\Delta\%\ (c\text{ vs }b)$ Canonical [Arsip] | DM $p$ 1-sisi Canonical [Arsip] | Rujukan `run_id` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`O1` (`all`)** | 19.444,69 | 6.114,37 | 6.027,00 [6.156,92] | 6.957,60 [7.319,38] | 6.576,01 [7.178,59] | **+5,48%** [+1,92%] | **< 0,01** [0,0017] | `run_rq0.py@ac136a2` / `20261125-1200_lgbm_*_O1_s0..4` |
| **`O2` (`all`)** | 16.723,75 | 6.762,44 | 6.701,77 [6.032,23] | 6.705,79 [6.638,81] | 6.725,62 [6.567,58] | −0,30% [+1,07%] | — [0,0591] | `run_rq0.py@ac136a2` / `20261125-1200_lgbm_*_O2_s0..4` |
| **`O3` (`all`)** | 15.999,39 | 7.471,51 | 7.264,44 [7.256,71] | 7.266,12 [7.507,59] | 7.269,99 [7.536,94] | −0,05% [−0,39%] | — [0,8242] | `run_rq0.py@ac136a2` / `20261125-1200_lgbm_*_O3_s0..4` |
| **Rata-rata (`all`, $n=828$)** | **17.389,27** | **6.782,78** | **6.664,40** [6.481,95] | **6.976,50** [7.155,26] | **6.857,20** [7.094,37] | **+1,71%** [+0,85%] | **`0,0051`** [0,0314] | `reports/rq0/rq0_dm.csv` |
| **Gabungan `dry` ($n=424$)** | — | — | — | 6.506,29 [7.302,12] | 6.262,65 [7.037,08] | **+3,74%** [+3,63%] | **`0,0046`** [0,0796] | `reports/rq0/rq0_dm.csv` |
| **Gabungan `el_nino` ($n=153$)** | — | — | — | 12.018,94 [11.000,60] | 11.256,02 [10.770,44] | **+6,35%** [+2,09%] | **`0,0271`** [0,000117] | `reports/rq0/rq0_dm.csv` |
| **Gabungan `normal` ($n=240$)** | — | — | — | 5.992,71 [5.978,50] | 5.855,13 [5.976,99] | **+2,30%** [+0,03%] | **`0,0182`** [0,4235] | `reports/rq0/rq0_dm.csv` |
| **Gabungan `extreme_wet` ($n=552$)** | — | — | — | 7.805,69 [7.923,39] | 7.812,84 [7.949,49] | −0,09% [−0,33%] | 0,6772 [0,9106] | `reports/rq0/rq0_dm.csv` |
| **Gabungan `la_nina` ($n=435$)** | — | — | — | 5.161,37 [6.512,25] | 5.162,14 [6.520,09] | −0,01% [−0,12%] | 0,4734 [0,5764] | `reports/rq0/rq0_dm.csv` |

**Kesimpulan RQ0**: Keputusan **Gate 1 tetap GO** melalui kriteria 5b (`DM p < 0,05` pada `all`, `dry`, `el_nino`, dan `normal`; sanity `(a) < naive` lulus `9/9`; `3` fitur `origin_*` di Top-20 canonical: `#12 origin_rain_30d_anom`, `#16 origin_rain_pentad_anom_lag7`, `#19 origin_dry_spell_days`). **Catatan negatif**: kriteria 5a tidak lulus pada canonical (`+1,71%`, hanya `1/3` origin), `(a)` tetap lebih rendah secara agregat daripada `(b)/(c)` karena pohon keputusan tabular *overfit* fitur iklim harian pada periode non-kering, dan tidak ada peningkatan pada `la_nina` maupun `extreme_wet`.

### 7.2 Validasi `O1–O3` dan Refit `HOLDOUT` (`MLE-H5-03`, 200 Run `g2_*`)

Pada konfigurasi beku seragam `configs/models/gate2/*.yaml` (`epochs = 10` bagi 6 model neural, Amandemen `A4`, commit `6f317be`, `reports/h5/gate2_validation_summary.csv`):

| Model (`g2_*`) | `Val O1` | `Val O2` | `Val O3` | **`Val 3-Origin`** | `Val Max CV` | `Test 3-Origin` | `HOLDOUT Val Refit ± SD` | Rujukan `run_id` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `seasonal_naive` | 24.422,56 | 23.880,92 | 17.796,22 | 22.033,23 | 0,00% | 17.389,27 | 15.289,29 ± 0,00 | `g2_seasonal_naive_{O1..O3,HOLDOUT}_s0..4` |
| `naive_last` | 7.988,33 | 6.541,76 | 3.977,90 | 6.169,33 | 0,00% | 6.782,78 | 7.050,58 ± 0,00 | `g2_naive_last_{O1..O3,HOLDOUT}_s0..4` |
| `lgbm_a` | 6.279,71 | 6.543,17 | 3.806,59 | 5.543,16 | 0,63% | 6.667,56 | 5.861,57 ± 20,14 | `g2_lgbm_a_{O1..O3,HOLDOUT}_s0..4` |
| **`lgbm_c`** *(baseline)* | 6.091,26 | 6.553,97 | 3.798,37 | **5.481,20** | 1,12% | 6.914,47 | 6.042,09 ± 49,54 | `g2_lgbm_c_{O1..O3,HOLDOUT}_s0..4` |
| `gwn` | 7.393,35 | 8.095,18 | 4.108,22 | 6.532,25 | 13,33% | 7.622,41 | 5.965,67 ± 264,06 | `g2_gwn_{O1..O3,HOLDOUT}_s0..4` |
| `mtgnn` | 7.211,26 | 7.837,36 | 4.250,86 | 6.433,16 | 7,68% | 7.419,48 | 5.878,79 ± 222,87 | `g2_mtgnn_{O1..O3,HOLDOUT}_s0..4` |
| `latent_regime` | 6.825,06 | 7.121,88 | 3.896,37 | 5.947,77 | 2,37% | 7.029,15 | 6.353,22 ± 93,03 | `g2_latent_regime_{O1..O3,HOLDOUT}_s0..4` |
| `lag_graph` | 6.869,25 | 7.235,84 | 3.879,87 | 5.994,99 | 4,01% | 7.100,21 | 6.240,28 ± 26,96 | `g2_lag_graph_{O1..O3,HOLDOUT}_s0..4` |
| `module1` (`bps`) | 7.085,61 | 7.774,84 | 3.886,58 | 6.249,01 | 9,79% | 7.396,89 | 6.431,12 ± 169,01 | `g2_module1_{O1..O3,HOLDOUT}_s0..4` |
| `module23` | 7.013,81 | 7.767,62 | 3.883,02 | 6.221,48 | 5,25% | 7.285,14 | 6.370,09 ± 143,58 | `g2_module23_{O1..O3,HOLDOUT}_s0..4` |

**Temuan Validasi**: Sebelum holdout dibuka, **`lgbm_c`** mencatat MAE validasi 3-origin terendah (`Rp5.481,20/kg`, CV `1,12%`) sehingga ditetapkan resmi sebagai `best_baseline_on_validation` pada `frozen/manifest.yaml`. Pada validasi dan uji `O1–O3`, `module1` (`6.249,01` / `7.396,89`) dan `module23` (`6.221,48` / `7.285,14`) **belum mengalahkan** `lgbm_c`, `lgbm_a`, `latent_regime`, maupun `lag_graph`, meskipun keduanya mengungguli `gwn` (`6.532,25` / `7.622,41`) dan `mtgnn` (`6.433,16` / `7.419,48`).

### 7.3 Uji Mekanisme Sintetis (`MLE-H3-01` & `RL-H5-01`)

Pada generator sintetis terkontrol (`N=34, T=2400, L=8`, pergeseran jeda benar $\Delta\ell = +2{,}0$ saat kering, `reports/synth/recovery_metrics.csv`, 5 seed `0..4`):

| Data | Varian Model | Rezim | `lag_acc` | `MAE lag` ($\le 1{,}0$) | `Spearman` ($> 0{,}70$) | `AUROC` ($> 0{,}85$) | $\Delta\ell$ (Benar `2,0` / Kontrol `0`) | Sumber |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `default` | `module1_default` | `normal` | 0,826 | 0,408 | **0,854** | 1,000 | +0,813 | `reports/synth/recovery_metrics.csv` (`s0..4`) |
| `default` | `module1_default` | `dry` | 0,616 | 0,644 | **0,636** *(di bawah 0,70)* | 1,000 | +0,813 | idem |
| `default` | `module1_default` | **Rata-rata** | **0,721** | **0,526** | **0,745** | **1,000** | **+0,813** | idem |
| `default` | `module1_no_climate` | `normal / dry` | 0,085 / 0,640 | 2,313 / 0,628 | 0,752 / 0,759 | 1,000 | **+0,011** | kontrol negatif $e_j = 0$ |
| `unconditioned` | `module1_unconditioned` | `normal / dry` | 0,810 / 0,814 | 0,505 / 0,493 | 0,730 / 0,734 | 1,000 | **−0,041** | kontrol negatif tanpa pergeseran |

**Temuan**: Secara agregat Modul 1 **lulus** ambang protokol (`MAE lag = 0,526`, `Spearman = 0,745`, `AUROC = 1,000`) dengan kedua kontrol negatif tepat mendekati nol (`|Δlag| = 0,026`). **Hasil negatif wajib dicatat**: pada sub-rezim **`dry-only`**, `Spearman = 0,636 < 0,70`, `lag_acc = 0,616`, dan besaran pergeseran terpelajari `Δlag = +0,813` masih di bawah pergeseran DGP `2,0` (figur publikasi: `reports/figures/synth_lag_recovery.png` dan `synth_edge_heatmap.png`).

![Uji pemulihan jeda sintetis](../figures/synth_lag_recovery.png)

*Gambar 7.1 — Pemulihan jeda per edge dan kontras $\Delta\ell$ Modul 1 vs kontrol negatif pada data sintetis (`reports/figures/synth_lag_recovery.png`, RL-H5-01).*

### 7.4 Studi Ablasi (`MLE-H5-02`, Amandemen `A3`)

Lima varian `module23` × 3 origin × 5 seed = `75` run (`ablation_*_O1..O3_s0..4`, `val`-only, anggaran seragam **1 epoch *matched-budget***, bug agregasi `ANOM-07` telah diperbaiki pada commit `21a2367`, `reports/ablation/ablation_summary.md`):

| Varian (`75` run, 1 epoch) | `Val h=10 MAE ± SD` (`Rp/kg`) | $\Delta$ vs `full` | $\Delta\%$ | Catatan |
| :--- | ---: | ---: | ---: | :--- |
| `full` (`ablation_full_*`) | 8.168,40 ± 2.683,90 | +0,00 | +0,00% | Baseline *matched-budget* (bukan pengganti H5-01 2-ep `6.864,81`) |
| `no_climate` (`ablation_no_climate_*`) | 8.265,19 ± 3.373,56 | +96,78 | +1,18% | Kontribusi iklim kecil pada 1 epoch (`dry` `+331,91`, `el_nino` `-2.166,04`) |
| `no_lag` (`ablation_no_lag_*`) | 8.561,19 ± 3.112,47 | +392,79 | +4,81% | Menghapus distribusi jeda ($L=1$) menaikkan galat konsisten di semua rezim |
| `no_gate` (`ablation_no_gate_*`) | 8.716,22 ± 3.510,60 | +547,81 | +6,71% | Menghapus *gate* ($g=1$) menaikkan galat terbesar pada 1 epoch |
| **`no_calendar` (`ablation_no_calendar_*`)** | **7.731,32 ± 2.600,13** | **−437,08** | **−5,35%** | **Hasil negatif**: membuang fitur kalender justru menurunkan MAE pada 1 epoch |

### 7.5 Ketahanan Prior Graf, *Joint Shift* (`CGS-H5-01`), dan Ekstensi Modul 4 (`MLE-H5-04`)

1. **Uji Perturbasi `CGS-H5-01` (`O3`, `reports/robustness/robustness_summary.md`)**:
   - *Test-mode* (tanpa retrain, `5` checkpoint `h4_module1_O3_bps_s0..4` × `47` mask = `5.640` baris): MAE `clean` test $h=10$ `7.819,27 ± 207,38` -> `p=50%` `7.852,12` ($\Delta = +32{,}85\text{ Rp/kg}$).
   - *Train-mode / Retrain* subset (`42` run `robustness_{module1,gwn}_*_s0..2`, 2 epoch, $p \in \{10\%, 50\%\}$, Amandemen `A2`): pada `p=50%`, **`module1`** (`clean = 7.805,10 ± 33,82`) mencatat degradasi lebih kecil (`drop`: `+23,28` / `+0,30%`; `add`: `+67,07` / `+0,86%`; `rewire`: `+83,01` / `+1,06%`) dibandingkan **`gwn`** (`clean = 8.552,62 ± 252,60`; `drop`: `+196,17` / `+2,29%`; `add`: `+89,53` / `+1,05%`; `rewire`: `+106,26` / `+1,24%`). Pada *joint shift* `p=50%`, degradasi terbesar terjadi pada `gwn` (`normal drop`: `+440,33` / `+5,22%`; `extreme_wet drop`: `+279,15` / `+3,22%`), sedangkan `module1` tertahan pada maks `+165,09` (`+2,19%` `normal add`) dan `+40,61` (`+0,64%` `dry add`).
2. **Ekstensi Modul 4 (`MLE-H5-04`, commit `886f635`, `h5_module4_O1..O3_s0..4`, `reports/module4/module4_summary.md`)**:
   - Dijalankan pada `O1–O3 × 5 seed` (`epochs = 10`, `prior: soft_bps`, VRAM puncak `0,637 GB`, **dikeluarkan dari holdout Sprint 1**).
   - Pada uji ketahanan `47` mask `O3` *head-to-head* melawan `g2_module23_O3_s0..4`: `module4` memangkas lonjakan degradasi `rewire p=50%` sebesar **`68%`** (`+54,22` -> `7.932,40` vs `module23` `+167,11` -> `8.006,94`, unggul absolut `Rp74,54/kg`), membuat kurva `add`/`drop` nyaris datar (`-1,46` dan `-5,42`), dan menurunkan rata-rata `|delta|` `p=10..50%` dari `101,08` ke **`90,10 Rp/kg` (`-10,9%`)**.
   - **Trade-off jujur**: pada validasi `O1–O3`, `module4` setara `module23` (`6.221,76` vs `6.221,48`), tetapi pada uji bersih `O1–O3` lebih tinggi (`7.480,99` vs `7.285,14`) karena 2 seed `O2` berhenti dini di epoch 1 akibat penalti `lambda_prior` penuh sejak epoch 1.

![Kurva gabungan robustness CGS-H5-01](../holdout/fig_robustness_combined.png)

*Gambar 7.2 — Kurva degradasi MAE terhadap perturbasi prior BPS per rezim (atas) dan joint shift pada $p = 50\%$ (bawah) untuk Modul 1 vs GWN (`reports/holdout/fig_robustness_combined.png`).*

### 7.6 Evaluasi Holdout 2026 (`CGS-H6-01` & `MLE-H6-01` — Dibuka 1×)

#### A. Tabel Utama Holdout ($h = 10$, 5 Seed `0..4`, `n = 2.919` observasi/seed, `n_days = 86` untuk DM)

Sumber: `reports/holdout/table_main.md`, `numbers_for_mde.csv`, `dm_summary.csv`, `dm_tests.csv`, dan 50 berkas `reports/holdout/predictions/preds_<model>_s<0..4>.parquet` (dari checkpoint `g2_<model>_HOLDOUT_s<0..4>`).

| Model | Val 3-Origin | Val Refit | **Holdout MAE ± SD** (`Rp/kg`) | RMSE | sMAPE | Cov. | **Worst-Regime** (`n>=200`) | $\Delta$ `dry−normal` | $\Delta$ `holdout−val` | DM median $p$ vs `lgbm_c` | Sig. $p<0{,}05$ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **`module1`** | 6.249,0 | 6.431,1 | **7.452,6 ± 211,4** | **10.518,2** | **12,66%** | 100,00% | **8.065,5** (`8.065,5`) | +1.495,8 | **+1.203,6** | **0,0744** | 0/5 |
| `module23` | 6.221,5 | 6.370,1 | 8.064,7 ± 467,2 | 11.703,2 | 13,43% | 100,00% | 9.505,9 (`8.843,0`) | +1.924,5 | +1.843,2 | 0,1595 | 0/5 |
| `naive_last` | 6.169,3 | 7.050,6 | 8.198,4 ± 0,0 | 11.146,9 | 14,27% | 100,00% | 8.630,8 (`8.358,4`) | +397,2 | +2.029,0 | 0,2215 | 0/5 |
| `lag_graph` | 5.995,0 | 6.240,3 | 8.592,5 ± 332,2 | 11.816,7 | 14,71% | 100,00% | 9.206,5 (`9.206,5`) | +1.506,1 | +2.597,5 | 0,3737 | 0/5 |
| `lgbm_a` | 5.543,2 | 5.861,6 | 8.767,9 ± 39,0 | 12.487,9 | 14,76% | 100,00% | 10.387,3 (`9.871,5`) | +2.724,1 | +3.224,8 | 0,4426 | 0/5 |
| **`lgbm_c`** *(baseline)* | **5.481,2** | 6.042,1 | 8.800,5 ± 71,9 | 12.614,2 | 14,91% | 100,00% | 9.973,4 (`9.973,4`) | +2.885,2 | +3.319,3 | — | — |
| `gwn` | 6.532,2 | 5.965,7 | 8.870,0 ± 978,6 | 12.620,6 | 14,77% | 100,00% | 10.114,1 (`9.879,8`) | +2.489,9 | +2.337,8 | 0,2272 | 0/5 |
| `latent_regime` | 5.947,8 | 6.353,2 | 9.142,8 ± 406,5 | 12.541,8 | 15,61% | 100,00% | 9.962,0 (`9.962,0`) | +2.015,3 | +3.195,1 | 0,7523 | 0/5 |
| `mtgnn` | 6.433,2 | 5.878,8 | 9.512,2 ± 1.417,7 | 13.474,8 | 15,87% | 100,00% | 10.673,0 (`10.673,0`) | +2.857,0 | +3.079,0 | 0,7092 | 0/5 |
| `seasonal_naive` | 22.033,2 | 15.289,3 | 13.957,2 ± 0,0 | 21.152,5 | 23,70% | 99,21% | 16.516,4 (`16.516,4`) | +6.324,0 | −8.076,1 | 1,0000 | 0/5 |

#### B. Konsistensi Lintas Horizon (`h = 5, 10, 20`) dan Rincian Per Rezim Holdout (`h = 10`)

Sumber: `reports/holdout/table_by_horizon.csv` & `reports/holdout/metrics_by_regime.csv`.

| Model | `h=5` MAE ± SD (`n=2.921`) | `h=10` MAE ± SD (`n=2.919`) | `h=20` MAE ± SD (`n=2.914`) | `h=10` `dry` (`n=1.721`) | `h=10` `normal` (`n=1.185`) | `h=10` `extreme_wet` (`n=13`, CI lebar) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **`module1`** | **4.903,1 ± 208,7** (`-3,7%`) | **7.452,6 ± 211,4** (`-15,3%`) | **10.858,5 ± 320,1** (`-23,3%`) | **8.065,5 ± 345,0** | **6.569,7 ± 193,2** | 6.790,7 ± 1.410,5 |
| `module23` | 5.097,9 ± 226,6 | 8.064,7 ± 467,2 | 11.735,6 ± 432,4 | 8.843,0 ± 660,9 | 6.918,5 ± 210,5 | 9.505,9 ± 1.212,5 |
| `naive_last` | 4.907,4 ± 0,0 | 8.198,4 ± 0,0 | 12.723,6 ± 0,0 | 8.358,4 ± 0,0 | 7.961,2 ± 0,0 | 8.630,8 ± 0,0 |
| `lag_graph` | 5.091,5 ± 174,6 | 8.592,5 ± 332,2 | 14.069,4 ± 593,1 | 9.206,5 ± 448,3 | 7.700,3 ± 192,9 | 8.642,1 ± 456,5 |
| `lgbm_a` | 4.915,8 ± 35,1 | 8.767,9 ± 39,0 | 14.575,3 ± 190,8 | 9.871,5 ± 51,5 | 7.147,4 ± 23,0 | 10.387,3 ± 323,1 |
| `lgbm_c` *(baseline)* | 5.093,1 ± 170,0 | 8.800,5 ± 71,9 | 14.161,0 ± 519,4 | 9.973,4 ± 97,0 | 7.088,1 ± 87,7 | 9.628,6 ± 213,0 |
| `gwn` | 5.889,6 ± 565,5 | 8.870,0 ± 978,6 | 13.899,7 ± 1.777,2 | 9.879,8 ± 1.314,4 | 7.389,9 ± 617,4 | 10.114,1 ± 1.913,2 |
| `latent_regime` | 5.370,4 ± 260,1 | 9.142,8 ± 406,5 | 15.012,5 ± 428,9 | 9.962,0 ± 574,6 | 7.946,7 ± 170,3 | 9.734,3 ± 505,4 |
| `mtgnn` | 6.358,5 ± 1.124,5 | 9.512,2 ± 1.417,7 | 14.257,0 ± 2.152,3 | 10.673,0 ± 1.722,6 | 7.816,0 ± 980,3 | 10.454,2 ± 2.259,9 |
| `seasonal_naive` | 12.834,0 ± 0,0 | 13.957,2 ± 0,0 | 16.500,6 ± 0,0 | 16.516,4 ± 0,0 | 10.192,4 ± 0,0 | 15.065,4 ± 0,0 |

**Analisis Kritis Holdout**:
1. **Keunggulan Arah yang Semakin Lebar pada Horizon Menengah–Panjang**: `module1` menempati peringkat #1 pada ketiga horizon (`h=5`: `-3,7%`, `h=10`: **`-15,3%`**, `h=20`: **`-23,3%`** vs `lgbm_c`), dan mengungguli pembanding *head-to-head* `lag_graph` (`8.592,5`, selisih `-13,3%`) maupun `latent_regime` (`9.142,8`, selisih `-18,5%`) di `h=10`. Seluruh 5/5 seed `module1` menghasilkan statistik DM negatif konsisten (`stat in [-1,488; -1,272]`, `p in [0,0702; 0,1034]`, `median p = 0,0744`), namun **0/5 seed mencapai $p < 0{,}05$** karena panjang jendela holdout terbatas (`86` hari keputusan dengan koreksi autokorelasi HAC lag 9).
2. **Pembalikan Peringkat Validasi vs Holdout**: `lgbm_c` yang mendominasi validasi `O1–O3` (`5.481,2`) mengalami degradasi terbesar pada holdout kering (`+3.319,3` menjadi `8.800,5`), sedangkan `module1` mengalami degradasi terkecil (`+1.203,6`). Ini menunjukkan nilai praktis benchmark terstratifikasi rezim: evaluasi rata-rata validasi yang didominasi `la_nina`/`normal` menyembunyikan kerapuhan model tabular dan *latent-regime* saat kekeringan luas terjadi.
3. **Analisis Massa Perhatian Asal (`reports/holdout/attention_origin_dry_normal.csv`, `fig_A_dry_vs_normal.png`)**: Pada validasi `O1–O3` (15 run `g2_module1_O1..O3_s0..4`), provinsi asal yang sedang mengalami `dry` menerima **massa perhatian lebih rendah** daripada asal `normal` di seluruh 6 lag—terutama lag 1 (`0,426` vs `0,616`), lag 2 (`0,032` vs `0,044`), dan lag 3 (`0,049` vs `0,070`). Temuan ini dilaporkan semata sebagai **pola dependensi prediktif** (model menurunkan bobot pesan dari asal kering atau mengalihkan massa ke slot `null`), **bukan** bukti fisik berkurangnya tonase pengiriman.

![Error harian holdout](../holdout/fig_error_timeline.png)

*Gambar 7.3 — MAE harian lintas provinsi pada holdout 2026 ($h=10$, mean 5 seed) dengan arsir rezim dominan (`reports/holdout/fig_error_timeline.png`).*

![MAE per rezim holdout](../holdout/fig_per_regime.png)

*Gambar 7.4 — Perbandingan MAE holdout per rezim iklim ($h=10$, `reports/holdout/fig_per_regime.png`; `extreme_wet` hanya $n=13$ / CI lebar).*

![Massa perhatian Modul 1 asal dry vs normal](../holdout/fig_A_dry_vs_normal.png)

*Gambar 7.5 — Massa perhatian Modul 1 dari provinsi asal saat `dry` vs `normal` pada validasi `O1–O3` (`reports/holdout/fig_A_dry_vs_normal.png`; dependensi prediktif, bukan arus pasokan).*

### 7.7 Daftar Eksplisit Hasil Negatif dan Keterbatasan Empiris (Wajib DoD)

Sesuai komitmen keterbukaan ilmiah Protokol v1 §11, seluruh **sembilan hasil negatif dan keterbatasan empiris** berikut dicatat secara eksplisit tanpa penghalusan:

1. **Tidak ada signifikansi statistik Diebold–Mariano pada holdout (`0/5` seed $p < 0{,}05$)**: Meskipun `module1` menurunkan MAE holdout `-15,3%` dibanding `lgbm_c`, uji DM 1-sisi menghasilkan median $p = 0{,}0744$ (`module23` $p = 0{,}1595$; `naive_last` $p = 0{,}2215$). Tidak ada klaim keunggulan statistik mutlak.
2. **Peringkat validasi `O1–O3` tidak dimenangkan metode yang diusulkan**: Pada rata-rata validasi `O1–O3`, `module1` (`6.249,01`) dan `module23` (`6.221,48`) kalah dari `lgbm_c` (`5.481,20`), `lgbm_a` (`5.543,16`), `latent_regime` (`5.947,77`), dan `lag_graph` (`5.994,99`).
3. **`module23` (*reliability gate*) tidak mengungguli `module1` pada holdout**: Di holdout, `module23` (`8.064,7 ± 467,2`, `Worst-Regime = 9.505,9` / `8.843,0` pada $n \ge 200$) tertinggal `Rp612,1/kg` (`+8,2%`) dan lebih bervarians 2,2× dibandingkan `module1` (`7.452,6 ± 211,4`).
4. **Rencana uji OOD El Nino pada holdout tidak dapat dijalankan**: RONI resmi berstatus `neutral` hingga ASO 2026 (`0` hari `el_nino` / `la_nina`), sementara `extreme_wet` hanya memuat `13` observasi/horizon (`CI` sangat lebar).
5. **Hasil negatif studi ablasi pada fitur kalender (`MLE-H5-02`)**: Menghapus fitur kalender (`no_calendar`) pada anggaran 1 epoch justru menurunkan MAE validasi sebesar `−5,35%` (`7.731,32` vs `full` `8.168,40`), sehingga fitur kalender tidak boleh diklaim berkontribusi positif tanpa uji konvergensi penuh.
6. **Sub-rezim `dry-only` sintetis di bawah ambang Spearman**: Pada uji sintetis (`MLE-H3-01`), `Spearman dry-only = 0,636 < 0,70` dan `Δlag = +0,813` lebih kecil dari pergeseran DGP `+2,0` (hanya rata-rata gabungan `0,745` yang lulus).
7. **Perubahan bukti RQ0 pada regenerasi canonical (`ac136a2`)**: Angka RQ0 25 Nov 2026 tidak dapat direproduksi ulang; pada regenerasi canonical 29 Nov 2026, kriteria 5a berubah menjadi tidak lulus (`+1,71%`, hanya `1/3` origin), dan tidak ada manfaat fitur asal pada `la_nina` (`p=0,473`) maupun `extreme_wet` (`p=0,677`).
8. **Varians antar-seed model neural lebih besar daripada LightGBM & kualitas `seasonal_naive`**: Pada holdout, `mtgnn` (`sd = 1.417,7`), `gwn` (`978,6`), `module23` (`467,2`), dan `module1` (`211,4`) kurang stabil dibanding `lgbm_c` (`71,9`) dan `lgbm_a` (`39,0`). Sementara `seasonal_naive` memiliki `75/8.772` (`0,86%`) `y_pred` NaN per seed (`coverage = 99,21%`) akibat ketiadaan harga lag 364 hari.
9. **Trade-off Modul 4 (`MLE-H5-04`)**: Walau memotong degradasi `rewire p=50%` sebesar `68%`, `module4` menaikkan galat uji bersih `O1–O3` (`7.480,99` vs `module23` `7.285,14`) karena 2 seed `O2` berhenti dini pada epoch 1 akibat bobot `lambda_prior` tanpa *warmup*.

---

## 8. Batas Klaim (Diperbarui Berdasarkan Hasil Aktual Sprint 1)

Tabel berikut memperbarui matriks batas klaim Brief v2 §6 dan `docs/positioning.md` secara ketat mengikuti bukti akhir validasi, sintetis, robustness, dan holdout:

| Kategori | Rumusan Klaim | Status Bukti Sprint 1 | Rujukan Bukti / `run_id` |
| :--- | :--- | :--- | :--- |
| **AMAN** | *"Sepengetahuan kami"*, benchmark harga cabai antarprovinsi Indonesia pertama yang menyatukan kontrak *availability-safe* (`available_at <= t`, `REPRODUCED OK`), holdout tersegel dibuka 1×, evaluasi 5 rezim iklim dengan `Worst-Regime MAE`, dan uji perturbasi prior BPS $10\%$–$50\%$. | **TERBUKTI PENUH** | `dataset-v1` (`27d0b8f`), `MDE-H5-01` (`6874c0b`), `docs/protocol_audit.md` (10/10), `docs/holdout_seal.md` (`ba5cb65`) |
| **AMAN** | *"Sepengetahuan kami"*, formulasi pengondisian distribusi jeda per edge berarah (`n_lags = 6` data riil [A1], `L = 8` sintetis, + slot `null`) pada iklim fisik teramati provinsi asal ($c_{j,\le t}$) untuk ST-GNN harga cabai $34$ provinsi Indonesia, dengan perbandingan *head-to-head* terhadap baseline rezim laten (ala RCSGNet) dan lag tanpa iklim (ala MillGNN) pada *backbone* identik. | **TERBUKTI PENUH** (desain & implementasi) | `src/renaro/models/module1.py`, `gate2-freeze` (`b0d0ff9`), `200` run `g2_*`, `docs/positioning.md` |
| **AMAN** | Sinyal iklim wilayah asal bersifat **spesifik-rezim**: meningkatkan akurasi LightGBM secara signifikan pada `dry`, `el_nino`, dan `all` (canonical RQ0), tetapi tidak pada `la_nina`/`extreme_wet`, dan peringkat validasi `O1–O3` dapat berbalik tajam pada holdout dominan kering. | **TERBUKTI PENUH** | `reports/rq0/rq0_dm.csv` (`ac136a2`), `reports/holdout/table_main.md` (`g2_*_HOLDOUT_s0..4`) |
| **BERISIKO** *(Terkualifikasi ketat)* | Modul 1 mengungguli `lgbm_c`, `latent_regime`, dan `lag_graph` pada holdout dominan kering (`-15,3%` di $h=10$, `-23,3%` di $h=20$, `Worst-Regime` terendah `8.065,5`). | **DUKUNGAN ARAH — BELUM SIGNIFIKAN** (DM median $p = 0{,}0744$, `0/5` seed $< 0{,}05$; kalah di validasi `O1–O3`) | `g2_module1_HOLDOUT_s0..4` vs `g2_lgbm_c_HOLDOUT_s0..4`, `reports/holdout/dm_tests.csv` |
| **BERISIKO** *(Terkualifikasi ketat)* | Modul 1 memulihkan jeda per edge terkondisi iklim pada data sintetis dan lebih tahan daripada GWN terhadap perturbasi prior BPS hingga $p=50\%$ pada `O3`. | **TERBUKTI PARSIAL** (sintetis lulus agregat tetapi `dry-only Spearman = 0,636 < 0,70`; robustness retrain subset 3 seed 2 epoch di `O3`, belum di holdout) | `reports/synth/recovery_metrics.csv`, `robustness_{module1,gwn}_*_s0..2` |
| **BERISIKO** *(Negatif / Tidak Didukung)* | *Reliability gate* (Modul 2–3) memperbaiki *Worst-Regime MAE* holdout dibandingkan Modul 1, dan Modul 4 meningkatkan kinerja menyeluruh di luar perturbasi graf. | **TIDAK DIDUKUNG / NEGATIF DI SPRINT 1** (`module23` `8.064,7` kalah dari `module1` `7.452,6` di holdout; `module4` unggul di `rewire p50` namun kalah di uji bersih `O1–O3`) | `g2_module23_HOLDOUT_s0..4`, `h5_module4_O1..O3_s0..4`, `ablation_*` |
| **JANGAN DIKLAIM** *(Dilarang Mutlak)* | (1) Keunggulan statistik mutlak atas `lgbm_c` pada holdout; (2) bukti kinerja "El Nino holdout" (`el_nino = 0` hari resmi); (3) klaim atas `extreme_wet` holdout ($n = 13$); (4) graf adaptif, *gating*, atau *invariance* sebagai kebaruan arsitektur umum; (5) studi pertama yang memakai cuaca/rezim di GNN harga pertanian; (6) bobot perhatian $A^{(\ell)}_{ij,t}$ sebagai bukti kausalitas atau arus pasokan fisik. | **DILARANG MUTLAK** | `docs/positioning.md`, `reports/holdout/findings.md`, `docs/holdout_seal.md` |

---

## 9. Rekomendasi Jalur Sprint 2 (Input Keputusan Gate 3 `ALL-H7-01`)

### 9.1 Evaluasi Kriteria Gate 3 (`docs/playbook/00_README.md` §5)

- **Jalur C (Pivot data)** — **DITOLAK**: Kualitas data sangat layak (`34/34` provinsi × 8 tahun, `98,30%`, `REPRODUCED OK`, 0 kebocoran).
- **Jalur A Penuh (Klaim metode dominan)** — **BELUM MEMENUHI SYARAT KETAT**: Meskipun `module1` meraih MAE holdout terbaik di semua horizon (`-15,3%` di $h=10$, `-23,3%` di $h=20$), `module1` belum mengungguli `lgbm_c` pada validasi `O1–O3`, DM holdout belum menembus $p < 0{,}05$ (`median p = 0,0744`), `module23` kalah dari `module1` di holdout, dan sintetis `dry-only Spearman = 0,636 < 0,70`.
- **Rekomendasi Resmi RL untuk Gate 3: Jalur B — *Benchmark + Bukti Empiris Terkontrol* dengan Backlog Penguatan Metode Terarah (Jalur B+)**. Kontribusi utama naskah diarahkan pada (i) benchmark *availability-safe* terstratifikasi rezim + protokol audit kebocoran, (ii) temuan empiris pembalikan peringkat validasi–holdout dan ketahanan rezim kering Modul 1 (dengan pelaporan jujur hasil negatif), serta (iii) iterasi metode Sprint 2 untuk menguji signifikansi statistik lintas jendela dan komoditas yang lebih panjang.

### 9.2 Backlog Prioritas Sprint 2 (7 Item Terukur)

| Pri. | Area | Item Backlog Sprint 2 | Alasan Empiris dari Sprint 1 | PIC | Sumber Daya |
| :-: | :--- | :--- | :--- | :---: | :--- |
| **P1** | **Iklim & Data** | Perpanjang baseline klimatologi CHIRPS ke **`2008–2017`** (`dataset_v1.1`) | Menghapus seluruh `1.088` NaN `rain_30d_anom` awal Januari dan menstabilkan ambang `p20`/`p95` (`05_iklim_dan_regime.md` §5.8) | CGS + MDE | Unduh CHIRPS 2008–2016 (~8 GB), 1–2 hari |
| **P2** | **Metode (Modul 1–4)** | Latih ulang dengan anggaran konvergensi penuh (`epochs = 30–50`, *cosine LR*, `seed = 0..9`) + audit fitur kalender + *warmup* `lambda_prior` untuk `module4` | Menekan varians seed neural (`sd 211–467` vs `lgbm_c 72`), menyelidiki temuan negatif `no_calendar` (`-5,35%`), dan mencegah *early stop* epoch 1 pada `module4` | MLE | GPU $\ge 8$ GB (RTX 4050/cloud), ~12–18 jam |
| **P3** | **Evaluasi & Kuasa Statistik** | Uji perluasan komoditas pembanding (**bawang merah**, **cabai rawit**, **beras**) dan perluasan holdout pasca-Okt 2026 (saat episode El Nino 2026–27 terkonfirmasi resmi) | Menambah kuasa uji DM (holdout 86 hari membuat `-15,3%` tertahan di `p = 0,0744`) dan menguji OOD El Nino yang kosong di holdout Sprint 1 | MDE + CGS + MLE | Pipeline `make_dataset.py` siap pakai, 3–4 hari |
| **P4** | **Metode (`module23`)** | Diagnostik dan penyederhanaan *reliability gate* (`module23`) serta pengujian terhadap `TFT/TCN`, `DRAN/SDGF`, `STEVE` | Menjelaskan mengapa `module23` unggul di validasi `O1–O3` tetapi kalah `Rp612/kg` dari `module1` di holdout kering | MLE + RL | GPU $\ge 8$ GB, 3–4 hari |
| **P5** | **Robustness (`RQ3`)** | Evaluasi perturbasi graf penuh $p \in \{10..50\}\%$ × 5 seed memakai paket resmi `MDE-H4-02` (`perturbations/index.csv`) termasuk varian prior `distance` dan `surplus_deficit` | Menutup limitasi `A2` (`masks.npz` lokal, 3 seed, 2 epoch) | CGS + MLE | GPU ~4–6 jam |
| **P6** | **Data & Kualitas** | Uji sensitivitas `flag_carry_forward` / `flag_post_lebaran`, CHIRPS `prelim/sat` (Opsi A lag 5 hari), dan eksplorasi harga produsen (`price_type = 4`) / level kab/kota | Menutup pertanyaan terbuka #2 pada `docs/data_card.md` §9 | MDE + CGS | CPU, 2 hari |
| **P7** | **Publikasi & Rilis** | Tutup `TODO.md` (`T01–T10`) pada manuskrip LaTeX `paper/` (isi angka holdout terverifikasi `numbers_check.md`, verifikasi metadata `references.bib` `T05–T07`, konfirmasi lisensi Zenodo & DOI) | Menyiapkan pracetak Zenodo & pengiriman jurnal/konferensi berbasis bukti `sprint1-final` + `release/{code,climate,data}/` | RL + Semua | Overleaf / Zenodo, 2–3 hari |

---

## Lampiran A. Peta Lengkap Angka Laporan ke `run_id`, Commit, dan Berkas Bukti

Setiap angka empiris pada laporan ini tertaut ke `run_id` resmi di `experiments/registry.csv` (`458` baris, 1 `split_hash = 411aec1a05c9...`), paket holdout `reports/holdout/predictions/`, atau output canonical `sprint1-final`:

| Bagian / Tabel | Deskripsi Angka | Rujukan `run_id` / Berkas Prediksi | Jumlah Run / Seed | Commit / Tag Sumber | Berkas Tabel Sumber |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **§4 & §5 (Data & Iklim)** | `76.228` baris, `98,30%` cakupan, `99` edge BPS, `116.892` label shared, `REPRODUCED OK` | Pipeline deterministik `make_dataset.py` (`dataset-v1`, `CGS-H1/H2/H4`) | — | `27d0b8f`, `6874c0b` | `docs/data_card.md`, `reports/qa/{dataset_v1.md,coverage_pihps.csv,sp2kp_crosscheck.csv}` |
| **§7.1 (RQ0 Canonical)** | LightGBM `(a)/(b)/(c)` + naive canonical (`all` $p=0{,}0051$, `dry` $p=0{,}0046$, `el_nino` $p=0{,}0271$) | `scripts/run_rq0.py` (`51` run canonical: `6` naive + `45` LGBM `s0..4`) | 51 (`s0..4`) | `ac136a2` (`sprint1-final`) | `reports/rq0/{rq0_results.csv,rq0_dm.csv,rq0_feature_importance.csv,rq0_summary.md}` |
| **§7.1 (RQ0 Arsip Gate 1)** | Angka historis Gate 1 (`el_nino` $p=0{,}000117$, `dry` $+3{,}63\%$) | `20261125-1130_{seasonal_naive,naive_last}_O1..O3_s0`, `20261125-1200_lgbm_{a,b,c}_O1..O3_s0..4` | 51 (`s0..4`) | `98d0ee1` (`rq0-2026-11-25`) | `reports/rq0/archive_2026-11-25/`, `docs/decisions/GATE1.md` |
| **§7.2 (Validasi Gate 2)** | 10 model × `O1, O2, O3` (`Val 3-origin`, `Test 3-origin`, `Max CV`, `best_baseline = lgbm_c`) | `g2_{seasonal_naive,naive_last,lgbm_a,lgbm_c,gwn,mtgnn,latent_regime,lag_graph,module1,module23}_{O1,O2,O3}_s0..4` | 150 (`s0..4`) | `6f317be` -> `b0d0ff9` (`gate2-freeze`) | `reports/h5/{gate2_validation_summary.csv,gate2_runs_all.csv,pa04_maxdate_audit.csv}` |
| **§7.2 (Refit HOLDOUT)** | 10 model × `HOLDOUT` val Jan–Mei 2026 (`50/50` `ckpt.pt` SHA-256) | `g2_{seasonal_naive,naive_last,lgbm_a,lgbm_c,gwn,mtgnn,latent_regime,lag_graph,module1,module23}_HOLDOUT_s0..4` | 50 (`s0..4`) | `6f317be` -> `b0d0ff9` (`gate2-freeze`) | `frozen/manifest.yaml`, `reports/h5/{gate2_validation_summary.csv,gate2_dryrun_report.md}` |
| **§7.3 (Uji Sintetis)** | `lag_acc`, `MAE lag`, `Spearman`, `AUROC`, `Δlag` (`default`, `no_climate`, `unconditioned`) | `module1_{default,no_climate,unconditioned}_s0..4` (dataset sintetis `8a551a68...`) | 15 (`s0..4`) | `527ca2a` (`RL-H5-01`) | `reports/synth/{recovery_metrics.csv,recovery_summary.md}`, `reports/figures/captions.md` |
| **§7.4 (Ablasi)** | 5 varian `module23` 1-epoch (`full = 8.168,40`, `no_gate +6,71%`, `no_calendar −5,35%`) | `ablation_{full,no_climate,no_lag,no_gate,no_calendar}_{O1,O2,O3}_s0..4` | 75 (`s0..4`) | `28b9add`, fix `21a2367` | `reports/ablation/{ablation_val.csv,ablation_summary.md}` |
| **§7.5 (Robustness CGS)** | Test-mode 47 mask `module1` + Train-mode 42 run `module1` vs `gwn` | `h4_module1_O3_bps_s0..4` (test-mode); `robustness_{module1,gwn}_{clean,add_10_s0,add_50_s0,drop_10_s0,drop_50_s0,rewire_10_s0,rewire_50_s0}_s0..2` | 5 + 42 | `28b9add`, `75363fd` | `reports/robustness/{robustness_val.csv,robustness_retrain_h10.csv,robustness_summary.md}` |
| **§7.5 (Ekstensi Modul 4)** | `module4` 15 run `O1–O3` + 47 mask `O3` vs `g2_module23_O3_s0..4` | `h5_module4_{O1,O2,O3}_s0..4` | 15 (`s0..4`) | `886f635` (`job/MLE-H5-04`) | `reports/module4/{module4_runs.csv,module4_per_regime.csv,module4_robustness.csv,module4_summary.md}` |
| **§7.6 (Holdout 2026)** | 10 model × 5 seed (`h=5,10,20`, per rezim, DM vs `lgbm_c`, `n=438.600` baris) | `preds_<model>_s<0..4>.parquet` (inferensi beku dari `g2_<model>_HOLDOUT_s<0..4>/ckpt.pt`) | 50 (`s0..4`) | `ba5cb65` & `bd82e6b` | `reports/holdout/{table_main.md,table_by_horizon.csv,metrics_by_seed.csv,metrics_by_regime.csv,dm_tests.csv,numbers_for_mde.csv}` |
| **§7.6 (Attention Asal)** | Massa perhatian asal `dry` vs `normal` lag 1–6 (`0,426` vs `0,616` di lag 1) | `g2_module1_{O1,O2,O3}_s0..4` (15 run `dry`, 10 run `normal`) | 15 (`s0..4`) | `bd82e6b` | `reports/holdout/{attention_origin_dry_normal.csv,attention_origin_by_run.csv,fig_A_dry_vs_normal.png}` |
| **Historis H4–H5 Awal** | Eksperimen pengembangan awal (digantikan `g2_*` untuk Gate 2) | `h4_module1_{O1..O3}_{bps,none}_s0..4` (30), `h4_{latent_regime,lag_graph}_O1..O3_s0..4` (30), `h5_module23_O1..O3_s0..4` (15) | 75 (`s0..4`) | `54791ba` | `experiments/registry.csv`, `reports/mle/h4_runs_summary.csv`, `reports/h5/module23_runs_summary.csv` |

---

## Lampiran B. Register Artefak, Checksum Integritas, dan Status QA (`MDE-H6-01`)

### B.1 Register Artefak Utama & Hash

| Artefak | Path / Tag | Hash / Checksum Terverifikasi |
| :--- | :--- | :--- |
| **Dataset v1 (beku)** | `data/processed/dataset_v1/` (tag `dataset-v1` @ `27d0b8f`) | `content_hash.panel = fceeecbf5e9fc59be45274abd448402134b7121cade13c20b234529cd6a1e9de` · `split_hash = 411aec1a...` |
| **Protokol v1 (terkunci)** | `docs/eval_protocol_v1.md` (tag `protocol-v1` @ `6c2e85e`) | SHA-256 `624758fcd6e825e881215abcfcfe2521ee86dafd25f7b3c8f05bcaf615c2c9f6` |
| **Manifest Beku Gate 2** | `frozen/manifest.yaml` (tag `gate2-freeze` @ `b0d0ff9`) | SHA-256 `3693ab39a37043e5e9304d2e967c630acaa604e3c3c757db4f24d8094187be0d` (`50/50` `ckpt.pt` OK) |
| **Arsip Checkpoint Holdout** | `frozen_holdout_checkpoints_50runs.zip` (internal tim) | SHA-256 `7b4179571ee0d238fb70274336ce2c80967a88aa448257ce57716df0e9b69312` (`19.612.823` B) |
| **Prediksi & QA Holdout** | `reports/holdout/predictions/` & `reports/holdout/SHA256SUMS` (`ba5cb65`) | `50` parquet (`438.600` baris); `numbers_for_mde.csv` SHA-256 `c6840f4a4cac6118...` |
| **Paket Rilis Kode** | `release/code/` (tag `sprint1-final` @ `ac136a2`, `05087e8`) | `release/code/SHA256SUMS` SHA-256 `80daf1486d63545d...` (tanpa data PIHPS mentah) |
| **Paket Rilis Iklim** | `release/climate/` (`6738bd7`) | `release/climate/SHA256SUMS` SHA-256 `4352c0e1578b073f...` (tanpa data PIHPS mentah & holdout) |
| **Paket Rilis Data Turunan (`MDE-H7-01`)** | `release/data/` (`f8a5b3c`, 76 file, disetujui RL) | `release/data/SHA256SUMS` SHA-256 `ad21b799c64f3333...` (`75/75` `sha256sum -c` OK, `5/5` `meta.json` OK, `45/45` perturbasi bit-exact, `0` file harga PIHPS) |

### B.2 Status Audit & QA Angka (`MDE-H6-01` & `MDE-H7-01`)

| Pemeriksaan QA | Lingkup | Status | Bukti |
| :--- | :--- | :---: | :--- |
| **QA Dataset & Kebocoran (`MDE-H3-01`, `MDE-H5-01`)** | `dataset_v1`, `tests/test_no_leakage.py`, reproduksi clone bersih 2 mesin | **LULUS (MDE + CGS)** | `reports/qa/dataset_v1.md`, `docs/data_card.md`, `6874c0b` |
| **QA Prediksi & Label Holdout (`CGS-H6-01/02`)** | `50/50` SHA-256, `438.600` baris, `0` mismatch label shared | **LULUS (CGS)** | `reports/holdout/QA_predictions.md`, `docs/holdout_seal.md` |
| **QA Angka Independen & Bagian Data (`MDE-H6-01`, `ALL-H6-01`)** | Rekomputasi `MAE`/`RMSE`/`sMAPE` langsung dari `266` parquet via `scripts/recompute_metrics.py` (`tol = 1e-6`, `8.858` cek: `8.341 OK`, `320` pembulatan, `195` float32 Modul 4, `2` gitignored terverifikasi *bottom-up*) + `reports/sprint1/04_data.md` | **LULUS (`0` MISMATCH)** | `reports/qa/numbers_check.md`, `reports/qa/numbers_check_detail.csv`, `reports/sprint1/04_data.md` (`1678336`, `52a17b5`) |
| **Audit Paket Rilis Data Turunan (`MDE-H7-01`)** | Audit bebas harga PIHPS (`bad_files = []`, `0` `.parquet`), `README.md`, `SOURCES.md`, persetujuan RL | **LULUS (MDE + RL)** | `release/data/{README.md,SOURCES.md,SHA256SUMS}` (`f8a5b3c`) |
