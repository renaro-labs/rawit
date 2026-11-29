# RENARO RAWIT — Data Pipeline & Derived Artifacts Release (`MDE-H7-01`)

> **Status:** Rilis Publik Terbatas Data Turunan (Sprint 1, `MDE-H7-01`) · **Peran:** MDE (`@dio`) · **Persetujuan Daftar File RL:** Disetujui RL (`@alim`, 29 Nov 2026)  
> **Tag Kanonik Kode:** `sprint1-final` (`renaro-labs/rawit`) · **Tag Dataset:** `dataset-v1` (`27d0b8f`, kode build `62557c9`)

Paket ini memuat **panduan mengunduh ulang data PIHPS secara mandiri** serta **data turunan non-harga** yang disetujui untuk dirilis publik (mask BPS, graph prior, set perturbasi, kalender, skema fitur, dan statistik cakupan).

**KEBIJAKAN LISENSI KETAT:** Paket ini **TIDAK** memuat file harga PIHPS mentah (`data/raw/pihps/`), **TIDAK** memuat panel harga harian (`panel.parquet`, `target.parquet`, `prices_clean.parquet`), **TIDAK** memuat data SP2KP, dan **TIDAK** memuat data holdout (`>= 2026-06-01`).

---

## 1. Daftar File yang Dirilis (Disetujui RL)

| Path di `release/data/` | Isi | Catatan Lisensi / Audit |
|---|---|---|
| `README.md` | Panduan unduh ulang PIHPS, parameter, dan hash verifikasi | Dokumen proyek Renaro Lab |
| `SOURCES.md` | Lisensi, atribusi wajib, dan sitasi lengkap per sumber | Dokumen proyek Renaro Lab |
| `SHA256SUMS` | Checksum SHA-256 seluruh 75 berkas pada paket `release/data/` (termasuk manifest bersarang `schema/SHA256SUMS`, tidak termasuk `SHA256SUMS` induk) | Verifikasi lintas OS (LF): `cd release/data && sha256sum -c SHA256SUMS` -> `75/75 OK` |
| `bps_mask/bps_mask.npy` | Matriks biner `34×34` (`uint8`, `A[i,j]=1` untuk `j -> i`, 99 edge) | **Atribusi wajib BPS** (Poldis 2022); lihat `bps_mask/ATTRIBUTION.txt` |
| `bps_mask/bps_mask.csv`, `bps_mask_entry.csv` | Daftar 99 edge berarah & 195 entri halaman digitasi | Turunan BPS Poldis 2022 (biner, bukan volume) |
| `graph_priors/{bps,surplus_deficit,none}.npy` | 3 varian prior biner `34×34` (`bps` 99 edge, `surplus_deficit` 115 edge, `none` 1.122 edge) | `3/3` SHA-256 bit-identik dengan `graph_priors/meta.json` (`_sha()`) |
| `graph_priors/distance.npy` | Prior jarak berarah `34×34` (`float32`, **170 edge**, bobot `exp(-(d/sigma)^2)`, `sigma = 1.337,809 km`, `k = 5` asal terdekat) | SHA-256 cocok `graph_priors/meta.json` (`_sha()`) |
| `graph_priors/distance_km.npy` | Matriks jarak haversine mentah simetris `34×34` (`float32`, **1.122 edge** off-diagonal, `56,1–4.576,6 km`) | SHA-256 cocok `graph_priors/meta.json` (`_sha()`) |
| `graph_priors/{meta.json,centroids.csv,surplus_deficit_shares.csv}` | Parameter prior, centroid produksi, dan pangsa surplus-defisit | Turunan BPS + geoBoundaries (CC BY 3.0 IGO) |
| `perturbations/bps_{drop,add,rewire}_p{10..50}_s{0..2}.npy` | 45 matriks perturbasi resmi (`3 op × 5 p × 3 seed`) | **45/45 SHA-256 identik** `perturbations/index.csv` |
| `perturbations/{index.csv,manifest.csv}` | Indeks 45 perturbasi (`jaccard_vs_base`, `sha256`) + manifest 47 mask | Deterministik (`np.random.default_rng(seed)`) |
| `calendar/calendar_workdays_v1.csv` | 2.242 hari kerja PIHPS × 10 fitur kalender resmi (`2017-07-03..2026-05-29`) | **Tanpa kolom harga**; untuk 3.652 hari penuh jalankan `python -m renaro.data.calendar` |
| `ref/{religious_dates.csv,cuti_bersama.csv,provinces.csv,population_sp2020.csv}` | Tanggal hari raya resmi (`source_url`), 69 cuti bersama SKB, 34 kode provinsi, populasi SP2020 | Sumber publik pemerintah RI |
| `schema/{feature_dict.csv,nodes.csv,VERSION,SHA256SUMS}` | Kamus 36 kolom panel, daftar 34 node aktif, metadata & checksum `dataset_v1` | **Metadata/skema saja**, tanpa file parquet |
| `coverage/{coverage_pihps.csv,coverage_pihps.md,coverage_heatmap.png,dataset_v1_missing.csv,availability.csv}` | Statistik agregat cakupan tahunan (34/34 provinsi), heatmap, % missing, aturan `available_at` | Statistik agregat saja, tanpa nilai harga harian |

---

## 2. Cara Mengunduh Ulang PIHPS Sendiri & Membangun `dataset_v1`

Karena PIHPS (Bank Indonesia) mencantumkan *"Hak Cipta – Semua Hak Dilindungi"*, pengguna eksternal wajib mengunduh data PIHPS langsung dari sumber resmi memakai skrip repo (`src/renaro/data/pihps.py`, spesifikasi lengkap di `docs/sources/pihps_endpoint.md`).

### 2.1 Endpoint & Parameter Resmi

- **Endpoint:** `GET https://www.bi.go.id/hargapangan/WebSite/TabelHarga/GetGridDataKomoditas` (XHR dengan cookie sesi dari `https://www.bi.go.id/hargapangan`)
- **Parameter kueri:**
  - `comcat_id = com_14` (Cabai Merah Keriting)
  - `price_type_id = 1` (pasar tradisional — target, `2017-07-01..2026-05-31`) dan `price_type_id = 4` (produsen — fitur, `2019-01-01..2026-05-31`)
  - `province_id = ""`, `regency_id = ""`, `showKota = false`, `showPasar = false`, `tipe_laporan = 1` (harian)
  - `start_date`, `end_date` berformat `YYYY-MM-DD`, dipecah 1 request per tahun kalender, jeda sopan `>= 5` detik, retry maks 3×.
  - Batas atas data shared: **`2026-05-31`** (holdout `>= 2026-06-01` dikecualikan secara default).

### 2.2 Perintah Reproduksi dari Clone Bersih

```powershell
git clone --branch sprint1-final https://github.com/renaro-labs/rawit.git
cd rawit
$env:PYTHONPATH = "$PWD\src"

# 1. Uji koneksi 1 request (Jan 2024, tidak menyimpan file)
python -m renaro.data.pihps --probe

# 2. Unduh PIHPS tipe 1 (2017-07..2026-05) dan tipe 4 (2019..2026-05)
python -m renaro.data.pihps --price-type 1
python -m renaro.data.pihps --price-type 4

# 3. Parse JSON mentah ke tabel panjang tervalidasi
python -m renaro.data.pihps --parse-only

# 4. Salin data iklim turunan dari release/climate/data/ ke data/interim/
#    lalu jalankan pipeline satu perintah (cleaning -> kalender -> mask -> merge -> QA)
python scripts/make_dataset.py --config configs/data/v1.yaml --skip-download --skip-climate
```

---

## 3. Hash Verifikasi yang Diharapkan (`dataset_v1`)

Pipeline `scripts/make_dataset.py` otomatis membandingkan `content_hash` (tidak bergantung versi PyArrow/byte Parquet) terhadap `schema/VERSION` dan mencetak **`REPRODUCED OK`** bila cocok:

| Artefak | Jenis Hash | Nilai SHA-256 yang Diharapkan |
|---|---|---|
| `panel.parquet` (76.228 × 36) | `content_hash` | `fceeecbf5e9fc59be45274abd448402134b7121cade13c20b234529cd6a1e9de` |
| `target.parquet` (76.228 baris) | `content_hash` | `82ae4682f0a68e6f3b13446774c1e0e9c947b243544fbc902f91443c3f64c624` |
| `nodes.csv` (34/34 `include=True`) | `content_hash` | `f09b2776026f77813619c8e5ee1f7d95f8c6d79ce04a1546e66922142981e47a` |
| `bps_mask.npy` (`34×34 uint8`) | `content_hash` (bytes array) | `c3719e4e79f1156d8f32ae5d92f4f061a2e06cfdeee6013c4a60634cde817226` |
| `bps_mask.npy` (file `.npy`) | `SHA-256` file | `846ec6174353c1e8b5d4bad9ee7462bc7d03276a7b089a41965e7c87746be09e` |
| `feature_dict.csv` | `SHA-256` file | `934c27413d76af97e1ef7dfdadb00ba2b65572112888b2626ae4ae19f5f53c20` |
| `nodes.csv` | `SHA-256` file | `3ee02281f91656636539063007383c3b9826fa38b5faa3bfef3d752dea65c5f9` |
| Loader split (`O1–O3`) | `split_hash` | `411aec1a05c90fd698b2aa5aee84a03353e69b1e1d08a088ae78311124bd90ea` |

*Catatan reproduksi:* Apabila server PIHPS merevisi angka historis setelah tanggal unduh resmi tim (`2026-11-24`), `content_hash` dapat berbeda pada tanggal yang direvisi; struktur kolom, 34 node, dan `tests/test_no_leakage.py` harus tetap lulus penuh.

---

## 4. Audit Kepatuhan DoD `MDE-H7-01`

- **Audit bebas file harga PIHPS:** `release/data/` mengandung **0** file `.parquet`, **0** file JSON PIHPS/SP2KP, dan **0** tabel harga harian. Kemunculan teks `price` pada hasil `grep -ri price release/data/` hanya berasal dari nama kolom skema (`schema/feature_dict.csv`, `coverage/dataset_v1_missing.csv`, `coverage/availability.csv`), parameter CLI unduhan (`--price-type`, `price_type_id`), dan catatan larangan redistribusi di `README.md`/`SOURCES.md`/`schema/VERSION`.
- **Persetujuan RL:** Daftar file pada Bagian 1 telah ditinjau dan disetujui oleh RL (`@alim`) sesuai `docs/data_card.md` §7.
