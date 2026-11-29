# Lisensi, Atribusi, dan Sitasi Sumber — `release/data/` (`MDE-H7-01`)

Dokumen ini merinci asal sumber, lisensi, dan kewajiban sitasi untuk setiap sumber data dan berkas turunan dalam paket `release/data/`. **Tidak ada data harga mentah PIHPS/SP2KP maupun data holdout (`>= 2026-06-01`) yang diredistribusi.**

---

## 1. Ringkasan Sumber & Lisensi

| Sumber | Institusi | Status di `release/data/` | Lisensi / Ketentuan Penggunaan |
|---|---|---|---|
| **PIHPS Nasional** (Cabai Merah Keriting `com_14`, tipe 1 & 4) | Bank Indonesia (`bi.go.id/hargapangan`) | **TIDAK DISERTAKAN** (hanya panduan unduh ulang + statistik cakupan agregat + skema kolom) | *"Hak Cipta – Semua Hak Dilindungi"*. Pengguna wajib mengunduh langsung dari situs resmi Bank Indonesia untuk penggunaan penelitian masing-masing. |
| **SP2KP** (`variant_ids=2`) | Kementerian Perdagangan RI (`api-sp2kp.kemendag.go.id`) | **TIDAK DISERTAKAN** (hanya validasi silang eksternal pada Sprint 1) | Tidak diredistribusi. |
| **BPS Poldis Cabai Merah 2022** | Badan Pusat Statistik RI (Kat. `8201019`, rilis 24 Okt 2022) | Disertakan sebagai **mask biner turunan** (`bps_mask/`, `graph_priors/bps.npy`, `perturbations/`) | Publikasi publik pemerintah RI; **atribusi wajib:** *"Sumber: Badan Pusat Statistik"*. Mask bersifat biner tanpa data volume/tonase. |
| **Produksi Cabai & Populasi SP2020** | BPS (WebAPI var 61, SP2020) & Satudata Pertanian Kementan RI (Dataset 392) | Disertakan sebagai **turunan pangsa & prior** (`graph_priors/{surplus_deficit.npy,surplus_deficit_shares.csv,centroids.csv}`, `ref/population_sp2020.csv`) | Data publik pemerintah RI; **atribusi wajib** ke BPS dan Satudata Pertanian Kementan RI. |
| **Batas Wilayah ADM2 Indonesia (2020)** | geoBoundaries gbOpen (sumber BPS, WFP, OCHA ROAP) | Hanya digunakan untuk menghitung `graph_priors/centroids.csv` dan jarak haversine | **CC BY 3.0 IGO**; atribusi wajib ke geoBoundaries / BPS / WFP / OCHA. |
| **CHIRPS v3.0** (`final/sat`, `prelim/sat`) | Climate Hazards Center, UC Santa Barbara | Rujukan aturan `available_at` & % missing saja (data iklim turunan ada di `release/climate/`) | Data iklim publik; sitasi wajib Funk dkk. (2015) & CHC UCSB. |
| **NOAA CPC RONI** (ERSSTv6, basis 1991–2020) | NOAA Climate Prediction Center | Rujukan aturan `available_at` & % missing saja (tabel RONI ada di `release/climate/`) | Data Pemerintah AS (domain publik); sebutkan NOAA CPC sebagai sumber. |
| **Kalender Resmi Indonesia** | SKB 3 Menteri (Libur & Cuti Bersama), Sidang Isbat Kemenag RI, `holidays==0.109` | Disertakan di `calendar/calendar_workdays_v1.csv` & `ref/{religious_dates.csv,cuti_bersama.csv}` | Dokumen publik pemerintah RI (setiap Idulfitri menyertakan `source_url`); library `holidays` berlisensi MIT. |
| **Kode & Artefak Turunan Proyek** | Renaro Lab (`renaro-labs/rawit`) | `README.md`, `SOURCES.md`, `SHA256SUMS`, `perturbations/`, `schema/` | Hak cipta Renaro Lab (lihat lisensi repositori utama sebelum redistribusi komersial). |

---

## 2. Sitasi Lengkap

1. **Bank Indonesia (PIHPS):** Bank Indonesia, *Pusat Informasi Harga Pangan Strategis (PIHPS) Nasional*, diakses 24 November 2026, <https://www.bi.go.id/hargapangan>.
2. **BPS Poldis 2022:** Badan Pusat Statistik (2022), *Distribusi Perdagangan Komoditas Cabai Merah di Indonesia 2022*, Katalog BPS `8201019`, rilis 24 Oktober 2022, Jakarta: Badan Pusat Statistik.
3. **BPS Produksi & SP2020:** Badan Pusat Statistik, *Produksi Tanaman Sayuran Cabai Besar Menurut Provinsi 2017–2023* (WebAPI var 61) & *Hasil Sensus Penduduk 2020*, Jakarta: Badan Pusat Statistik.
4. **Satudata Pertanian:** Direktorat Jenderal Hortikultura, Kementerian Pertanian RI, *Dataset 392: Produksi Cabai Besar per Kabupaten/Kota 2024*, <https://satudata.pertanian.go.id/datasets/detail_data/392>.
5. **CHIRPS v3.0:** Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A., & Michaelsen, J. (2015). *The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes.* Scientific Data, 2, 150066. <https://doi.org/10.1038/sdata.2015.66>. Data: Climate Hazards Center, UC Santa Barbara, <https://data.chc.ucsb.edu/products/CHIRPS/v3.0/>.
6. **NOAA CPC RONI:** NOAA Climate Prediction Center, *Relative Oceanic Niño Index (RONI)*, ERSSTv6 (base 1991–2020), <https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt>.
7. **geoBoundaries:** Runfola, D. dkk. (2020). *geoBoundaries: A global database of political administrative boundaries.* PLoS ONE, 15(4): e0231866. Indonesia ADM2 (2020), CC BY 3.0 IGO, <https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM2/>.
8. **Kalender Resmi:** Surat Keputusan Bersama (SKB) 3 Menteri tentang Hari Libur Nasional dan Cuti Bersama (2017–2026) & Keputusan Sidang Isbat Kementerian Agama RI (`ref/religious_dates.csv`).

---

## 3. Pemetaan Sumber per Berkas Paket

| Berkas / Folder | Asal Data & Lisensi |
|---|---|
| `bps_mask/*` | Digitasi BPS Poldis Cabai Merah 2022 (wajib atribusi BPS) |
| `graph_priors/*` | Turunan BPS Poldis 2022 + BPS/Satudata Produksi + SP2020 + geoBoundaries ADM2 (CC BY 3.0 IGO) |
| `perturbations/*` | Perturbasi algoritmik deterministik (`renaro.graph.perturb`) atas `bps_mask.npy` |
| `calendar/calendar_workdays_v1.csv` | Turunan SKB 3 Menteri + Sidang Isbat Kemenag + `holidays==0.109` (indeks tanggal hari kerja saja, tanpa harga) |
| `ref/*` | Referensi resmi SKB 3 Menteri, Kemenag RI, kode provinsi BPS, populasi SP2020 |
| `schema/*` | Metadata & kamus kolom `dataset_v1` (Renaro Lab, tanpa berkas harga) |
| `coverage/*` | Statistik cakupan & missing agregat `dataset_v1` + tabel aturan `available_at` (tanpa nilai harga harian) |
