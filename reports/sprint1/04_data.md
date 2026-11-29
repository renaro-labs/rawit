# 4. Data

> **Status Dokumen**: Final Sprint 1 (`ALL-H6-01` / `MDE-H6-01`) · **Peran**: MDE (*Market Data Engineer*, `@dio`) · **Jadwal/Tanggal**: `H6` · Sabtu, 28 November 2026 (integrasi & QA final 29 Nov 2026)
> **Rujukan**: `docs/data_card.md` (`MDE-H5-02`, tag `dataset-v1` @ `27d0b8f`, kode build `62557c9`), `reports/qa/dataset_v1.md`, `reports/qa/coverage_pihps.md`, `reports/qa/prices_clean.md`, `reports/qa/calendar.md`, `reports/qa/bps_mask.md`, `reports/qa/numbers_check.md`, `scripts/recompute_metrics.py`.

Ringkasan bagian ini merangkum komposisi, cakupan, pembersihan, kalender, prior graf BPS, variasi prior & perturbasi, serta tata kelola ketersediaan (*availability-safe*) pada `dataset_v1`. Spesifikasi penuh kolom per kolom, skrip reproduksi, dan lisensi rinci tersedia pada `docs/data_card.md`.

---

## 4.1 Sumber Data

Seluruh masukan panel harian dibangun dari enam sumber resmi dengan pemisahan ketat antara data pelatihan/validasi (`2017-07-03..2026-05-29`) dan jendela holdout tersegel (`>= 2026-06-01`, `docs/holdout_seal.md`):

| Sumber | Edisi / Ruang Lingkup | Peran pada Panel | Lisensi & Batasan Redistribusi |
|---|---|---|---|
| **PIHPS (Bank Indonesia)** | Cabai Merah Keriting (`com_14`): tipe 1 (pasar tradisional, `2017-07..2026-05`) & tipe 4 (produsen, `2019..2026-05`), 34 provinsi | Target (`price` tipe 1, Rp/kg) + 6 fitur harga *as-of* + 1 fitur harga produsen | Hak Cipta Bank Indonesia; **data mentah & panel harga tidak diredistribusi** (`data/raw`, `data/processed` di-gitignore) |
| **SP2KP (Kemendag)** | `variant_ids=2`, harian tingkat provinsi (`2024-02..2026-05`, 114 file) | Validasi silang eksternal saja (**tidak masuk panel**) | Tidak diredistribusi; kode Papua pemekaran diagregasi ke 34 provinsi lama |
| **CHIRPS v3.0 (CHC UCSB)** | Harian `final/sat` 0,05° (`2017-01..2026-05`); `prelim/sat` untuk uji sensitivitas rilis | 6 fitur iklim provinsi berbobot produksi (`rain_mm`, `rain_pentad_mm`, `rain_pentad_anom`, `rain_30d_anom`, `dry_spell_days`, `extreme_5d`) | Sitasi wajib CHC UCSB; variasi intraminggu adalah disagregasi pentad |
| **NOAA CPC RONI** | ERSSTv6 (base 1991–2020), vintage `2026-11-22` (915 musim s.d. FMA 2026 di shared) | 2 fitur makro ENSO (`roni`, `roni_delta`); kolom fase/episode dibuang dari panel | Atribusi NOAA CPC; tanpa arsip vintage historis → lag konservatif +3 bulan |
| **BPS Poldis 2022 & Produksi** | *Distribusi Perdagangan Cabai Merah 2022* (kat. `8201019`) + Satudata Pertanian 2024 & BPS WebAPI 2017–2023 | Mask prior graf biner (`bps_mask.npy`) + bobot agregasi hujan (`year_plus_1`) | Atribusi wajib BPS; mask biner satu tahun survei tanpa persentase volume |
| **Kalender Resmi** | SKB 3 Menteri (69 hari cuti bersama 2017–2026), sidang isbat Kemenag, `holidays==0.109` | 10 fitur kalender (`is_holiday`, `is_ramadan`, `days_to_lebaran`, dll.) | Setiap tanggal Idulfitri terdokumentasi `source_url` (`data/ref/religious_dates.csv`) |

---

## 4.2 Cakupan Panel dan Heatmap

- **Dimensi & unit observasi:** Panel `data/processed/dataset_v1/panel.parquet` memuat **76.228 baris** (`2.242` hari kerja PIHPS × `34` provinsi kode BPS 2-digit struktur lama) dan **36 kolom** (terdaftar di `dataset_v1/feature_dict.csv`). Hari kerja PIHPS didefinisikan secara empiris sebagai tanggal dengan laporan harga valid dari `>= 50%` provinsi (`>= 17` dari 34).
- **Target tanpa imputasi:** Sebanyak **74.929 / 76.228 baris (98,30%)** target harga eceran tipe 1 teramati; sisa 1,70% (`1.299` baris) dibiarkan `NaN` (`is_observed=False`) dan dikecualikan dari fungsi loss maupun metrik evaluasi.
- **Kelulusan Gate 1 (cakupan):** Seluruh **34/34 provinsi** melampaui ambang `>= 90%` cakupan tahunan pada **8/8 tahun penuh (2018–2025)** (ambang minimum Gate 1: 20 provinsi pada `>= 5` tahun). Lima sel provinsi-tahun terendah tetap `>= 93,0%` (Jambi 2023: `93,0%`, Sumsel 2023: `94,6%`, Sumbar 2023: `95,7%`, Kaltim 2023: `96,5%`, Kalbar 2024: `96,6%`). Periode pemanasan Jul–Des 2017 memiliki cakupan parsial pada DIY (`46,0%`), NTT (`54,8%`), dan Maluku Utara (`62,1%`) karena pelaporan awal PIHPS.
- **Pola missing fitur (tercatat di `reports/qa/dataset_v1_missing.csv`):**
  - `price` (`1,70%`, tertinggi Maluku Utara `4,2%`, DIY `3,9%`, NTT `3,6%`); fitur lag harga *as-of* `0,28%–1,24%`.
  - `prod_price_lag1` (`23,78%`): baru terbit sejak 2019; DKI Jakarta & Bali `100%` missing, Maluku Utara `82,3%`.
  - `rain_30d_anom` (`4,28%` seragam di 34 provinsi, `1.088` baris NaN): terjadi setiap pentad 2–4 Januari akibat baseline klimatologi CHIRPS 2017 yang belum mencakup Desember 2016 (masuk backlog `dataset_v1.1`).
  - Fitur iklim lainnya, RONI, dan seluruh 10 fitur kalender: **`0,00%` missing**.

![Heatmap cakupan PIHPS per provinsi-tahun](../qa/coverage_heatmap.png)

*Gambar 4.1 — Heatmap cakupan harga eceran PIHPS Cabai Merah Keriting (tipe 1) per provinsi dan tahun (`2017–2026`, `reports/qa/coverage_heatmap.png`). Seluruh 34 provinsi memenuhi cakupan `>= 90%` pada 8/8 tahun penuh 2018–2025.*

---

## 4.3 Cleaning Harga dan Validasi Silang SP2KP

Pembersihan harga (`src/renaro/data/cleaning.py`, parameter `configs/data/v1.yaml`, laporan `reports/qa/prices_clean.md`) menerapkan prinsip **intervensi minimal** agar lonjakan harga riil saat krisis cuaca dan hari besar tetap terjaga:

1. **Standardisasi & penghapusan baris rusak:** Pemetaan nama provinsi ke `prov_code` (`data/ref/provinces.csv`) menghasilkan `0` nama tak dikenal dan `0` duplikat kunci; `261` baris rusak (`Dum`) dibuang dari `139.265` baris mentah menjadi `139.004` baris bersih (tipe 1 & tipe 4).
2. **Deteksi *spike-and-revert* (yang di-NaN-kan):** Menggunakan median bergulir 21 hari kerja terpusat pada `log(price)` per `(prov_code, price_type)` dengan ambang deviasi `|log p - median| > 5 * MAD` (lantai MAD `0,02`). Hanya deviasi searah berdurasi `<= 2` hari kerja yang diapit observasi normal **di luar jendela Idulfitri s.d. +10 hari** yang di-NaN-kan: total **790 titik (`0,591%`, di bawah ambang `1%`)**, terdiri atas `779` titik tipe 1 dan `11` titik tipe 4. Sebanyak `49` lonjakan pada jendela pasca-Lebaran dipertahankan.
3. **Flag non-destruktif (tidak menghapus target):** Rentang level `[5.000, 250.000]` Rp/kg (`133` baris tipe 4, `0` tipe 1; total `flag_outlier = 923`), `flag_post_lebaran` (`4.435` baris), dan `flag_carry_forward` (`>= 10` nilai identik beruntun: `2,3%` pada tipe 1, tertinggi Maluku Utara `60,3%`; `95,1%` pada tipe 4 sebagai sifat pembaruan lambat sumber). Seluruh flag dicatat untuk audit tetapi tidak dimasukkan ke `target.parquet`.
4. **Validasi silang SP2KP (`2024-02..2026-05`, `reports/qa/sp2kp_crosscheck.csv`):** Median korelasi `log(price)` antar 34 provinsi mencapai **`0,935`** (tertinggi Jabar `0,985`, Aceh `0,984`, Jatim & Sumut `0,983`). Lima provinsi mencatat median `|selisih| > 15%` — Maluku Utara (`29,6%`, r=`0,530`), Sumsel (`24,8%`), Maluku (`23,6%`), Papua Barat (`18,4%`, agregat pemekaran), dan Papua (`17,7%`, agregat pemekaran) — yang dicatat sebagai keterbatasan pengukuran, bukan diubah targetnya.

---

## 4.4 Kalender

Tabel `data/interim/calendar.csv` (`MDE-H2-02`, `reports/qa/calendar.md`) mencakup **3.652 hari kalender penuh (`2017-01-01..2026-12-31`)** tanpa celah dengan 10 fitur model (`is_holiday`, `is_cuti_bersama`, `is_ramadan`, `days_to_lebaran`, `days_to_iduladha`, `is_natal_tahunbaru`, `is_post_lebaran`, `dow`, `month`, `doy`). Tanggal Ramadan, Idulfitri, dan Iduladha bersumber dari sidang isbat Kemenag (mengalahkan library bila berbeda, mis. Iduladha 2022 pada 10 Juli bukan 9 Juli), ditambah `69` hari cuti bersama dari SKB 3 Menteri final. Penentuan hari kerja PIHPS menggunakan data aktual (`3.253` hari) di dalam rentang data dan aturan Senin–Jumat non-libur nasional (`399` hari; kecocokan `98,2%`) di luar rentang data. PIHPS tetap melapor pada `47/62` hari cuti bersama hari kerja sehingga cuti bersama tidak diperlakukan sebagai hari libur PIHPS.

---

## 4.5 Mask BPS (Poldis 2022)

Prior graf antarprovinsi didigitasi dari bab provinsi hal. 45–177 publikasi BPS Poldis Cabai Merah 2022 (`MDE-H2-03`, `reports/qa/bps_mask.md`):

- **Struktur & konvensi:** Matriks `bps_mask.npy` berukuran `34×34` (`uint8`), diagonal `0`, urutan node identik `nodes.csv`, dengan konvensi **`A[i, j] = 1` jika provinsi asal `j` memasok tujuan `i` (`j -> i`)**. Mask bersifat **biner** (tanpa bobot tonase karena Poldis 2022 tidak memuat persentase per pasangan provinsi) dan membuang relasi luar negeri/lainnya.
- **Statistik jaringan:** Sebanyak **99 edge berarah unik** dari `1.122` pasangan (densitas **`8,82%`**). Pemasok utama (*out-degree*): Jawa Timur (`16`), Jawa Tengah (`15`), Sulawesi Selatan (`9`), Sumatera Utara (`6`), DKI Jakarta (`5`). Penerima utama (*in-degree*): Kep. Bangka Belitung (`9`), Sumatera Barat (`8`), Sumatera Selatan (`6`), Bengkulu (`6`), DKI Jakarta (`5`). Papua (`94`) memiliki in-degree `0` dan out-degree `0` (diagram BPS tanpa arus antarprovinsi; untuk fitur asal RQ0 dipakai rata-rata 3 provinsi terdekat: `91`, `81`, `82`).
- **Audit verifikasi ganda:** Verifikasi teks PyMuPDF vs entri cocok **`195/195` (`0,00%` selisih)**. Verifikasi bilateral dua kotak menunjukkan `96/99` simetris dan `3` entri satu kotak (`3,03%`), dengan `2` salah cetak BPS terkonfirmasi narasi (`52->35` dan `74->64`, `2,02% < 5%` ambang DoD; `97` edge bersih bila difilter `n_confirmations == 2`). Sesuai aturan literal, seluruh `99` edge tercetak dipertahankan pada `bps_mask.npy`.

---

## 4.6 Varian Graph Prior dan Set Perturbasi

Untuk uji sensitivitas struktur dan eksperimen *robustness* (`MDE-H4-01`, `MDE-H4-02`), disediakan empat varian prior `34×34` berdiagonal `0` pada `data/processed/graph_priors/` dan 45 matriks perturbasi pada `data/processed/perturbations/`:

| Varian Prior | Edge | Densitas | Konstruksi & Catatan |
|---|---:|---:|---|
| `bps` | 99 | 8,8% | Salinan `dataset_v1/bps_mask.npy` (prior standar Modul 1 & Modul 2–3) |
| `distance` | 170 | 15,2% | `w = exp(-(d/sigma)^2)`, `sigma = 1.337,8 km` (median jarak haversine centroid produksi kab 2024), `k = 5` asal terdekat per tujuan |
| `surplus_deficit` | 115 | 10,2% | `j -> i` bila `j` surplus (pangsa produksi 2017 > pangsa penduduk SP2020; 11 provinsi) ke `i` defisit (5 terdekat); hanya 16/115 tumpang tindih dengan `bps` |
| `none` | 1.122 | 100,0% | Kandidat penuh tanpa prior (`off-diagonal = 1`) |

Set perturbasi resmi (`renaro.graph.perturb`, `perturbations/index.csv`) membentuk `3` operasi (`drop`, `add`, `rewire` in-degree tetap) × `5` tingkat `p ∈ {10, 20, 30, 40, 50}%` × `3` seed (`0..2`) = **45 matriks**, dengan kemiripan Jaccard vs `bps` menurun monoton: `drop` `0,899 -> 0,495`, `add` `0,908 -> 0,664`, dan `rewire` `0,817 -> 0,329`.

![Perbandingan empat varian graph prior](../figures/graph_priors.png)

*Gambar 4.2 — Visualisasi perbandingan struktur empat varian graph prior (`bps`, `distance`, `surplus_deficit`, `none`; `reports/figures/graph_priors.png`).*

---

## 4.7 Aturan Ketersediaan (`available_at`), Uji Kebocoran, dan Reproduksi

Seluruh penggabungan fitur ke grid hari kerja menggunakan `merge_asof(date <- available_at, direction="backward")` per provinsi (RONI nasional) sesuai kontrak `reports/qa/availability.csv`:

| Famili Fitur | Aturan `available_at` | Lag Efektif | Audit Kolom |
|---|---|---:|---|
| Harga PIHPS (t1, t4) | `next_workday` (dipakai mulai hari kerja PIHPS berikutnya) | 1 hari kerja | `price_lag__avail`, `prod_price__avail` |
| CHIRPS `final/sat` | `pentad_end_plus_lag` (akhir pentad + 2 hari, Opsi B) | 2 hari kalender | `climate__avail` (maks lag 5 hari) |
| CHIRPS `prelim/sat` | `release_timestamp` (uji sensitivitas) | 5 hari kalender | — |
| NOAA CPC RONI | `vintage_or_conservative_3m` (awal bulan `center_month + 3`) | ±3 bulan | `roni__avail` (maks lag 30 hari) |
| Bobot produksi | `year_plus_1` (produksi tahun `y` dipakai mulai `y+1`) | 1 tahun | `meta.json` |
| Kalender | `known_in_advance` (join langsung pada `date`) | 0 | — |

**Integritas & reproduksi (`MDE-H3-01`, `MDE-H5-01`):**
- **Uji kebocoran (`tests/test_no_leakage.py`):** `10/10` uji dataset (`*__avail <= date`, `max(date) = 2026-05-29 < 2026-06-01`, `0` kolom regime/label, dan `4/4` uji *truncation* bit-identik pada 4 tanggal acak `T`) lulus penuh; verifikasi CGS memastikan `0/76.228` mismatch pada join 6 fitur iklim dan RONI.
- **Hash beku:** `content_hash.panel = fceeecbf5e9fc59be45274abd448402134b7121cade13c20b234529cd6a1e9de`, `content_hash.target = 82ae4682f0a68e6f3b13446774c1e0e9c947b243544fbc902f91443c3f64c624`, `sha256(bps_mask) = c3719e4e...`, `split_hash = 411aec1a05c90fd698b2aa5aee84a03353e69b1e1d08a088ae78311124bd90ea`.
- **Reproduksi dua mesin:** `python scripts/make_dataset.py --config configs/data/v1.yaml --skip-download` menghasilkan **`REPRODUCED OK`** (4/4 `content_hash` identik) baik di mesin MDE (Windows Python 3.14 & Linux Python 3.10) maupun di *clean clone* mesin CGS (Windows 11 Python 3.15, 28 Nov 2026).
- **Keterbatasan inti (detail di `docs/data_card.md` §8):** struktur 34 provinsi lama (pemekaran Papua diagregasi), hanya hari kerja PIHPS, CHIRPS disagregasi pentad dengan baseline klimatologi 2017 (`rain_30d_anom` NaN awal Januari), mask BPS biner satu tahun survei 2022 (`edge != arus pasokan`), dan label regime khusus evaluasi (*eval-only*).
