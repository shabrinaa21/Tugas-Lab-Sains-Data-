# Analisis Prioritas Wilayah Mitigasi Banjir, Sensitivitas Indikator, dan Validasi Data (2022–2026)

**Tanggal Pembaruan Analisis**: 2026-12-04 (fokus banjir saja, branch `feat/fokus-banjir`)  
**Dataset Utama**:
- Kejadian & dampak banjir BNPB: `data/bnpb_jateng_banjir.csv` (**586 kejadian banjir bersih** di seluruh **35 kabupaten/kota**; tanggal kejadian aktual `2022-01-06` s.d. `2026-10-31`, ditarik `2026-11-29`).
- Jumlah penduduk 35 kabupaten/kota Jawa Tengah: `data/penduduk_jateng_bps.csv` (Kepmendagri No. 300.2.2-2138 Tahun 2025 dengan kode wilayah BPS `3301`–`3376`).
- Data pembanding banjir Portal Data Jateng: `data/sampel/2022 Data Banjir.csv` dan `data/sampel/2023 Data Banjir.csv`.

---

## 1. Gambaran Umum & Kualitas Data Banjir (2022–2026)

### A. Distribusi Tahunan & Total Dampak Banjir Jawa Tengah
Total beban banjir Jawa Tengah pada `data/bnpb_jateng_banjir.csv` (586 kejadian bersih):
- **Sebaran tahunan**: `2022` (184), `2023` (97), `2024` (80), `2025` (151), `2026 s.d. 31 Okt` (74).
- **Total dampak**: **100 korban jiwa** (59 meninggal, 2 hilang, 39 terluka), **6.471 rumah rusak**, **884.430 rumah terendam**, dan **231 fasilitas umum rusak**.
- **Catatan kelengkapan 2026**: Data tahun 2026 baru memuat kejadian hingga `2026-10-31` (bulan Agustus–September 2026 kosong), sehingga perbandingan tahunan wajib disertai uji sensitivitas tahun penuh (`2022–2025`).

### B. Audit Duplikasi & Outlier Pencatatan Tunggal
- **Deduplikasi**: Dari 587 baris banjir mentah, dibuang **1 duplikat pasti** (`3307 101 2023 01 04 1`, Kab. Wonosobo `2023-01-04`, `rumah_terendam = 33`, baris tanpa keterangan lokasi/penyebab). Enam pasangan `kode_identitas` ganda lainnya tetap dipertahankan karena merekam kecamatan/dampak yang berbeda.
- **Outlier `rumah_rusak` tunggal**:
  - **Kota Pekalongan** (`2024-01-10`): `rumah_rusak = 2.215`, `rumah_terendam = 0`, `korban_jiwa = 0`.
  - **Kabupaten Rembang** (`2022-10-14`): `rumah_rusak = 1.881`, `rumah_terendam = 1.880`, `korban_jiwa = 0`.
  - **Kabupaten Pati** (`2022-11-30`): `rumah_rusak = 632`, `rumah_terendam = 4.219`, `korban_jiwa = 9`.
- **Kejadian `rumah_terendam` masif tunggal**:
  - **Kabupaten Cilacap** (`2025-10-12`): `65.094` rumah terendam.
  - **Kota Semarang** (`2024-03-13`): `48.250` rumah terendam.
  - **Kabupaten Kudus** (`2022-12-31`): `44.713` rumah terendam.
  - **Kabupaten Demak** (`2024-03-13` & `2022-12-31`): `40.354` dan `39.240` rumah terendam.

### C. Validasi Silang terhadap Dataset Portal Data Jateng (`data/sampel/`)
Seluruh 35 kabupaten/kota pada `2022 Data Banjir.csv` dan `2023 Data Banjir.csv` berhasil dipetakan ke kode BPS `data/penduduk_jateng_bps.csv` tanpa ada wilayah yang tidak cocok:
- **Tahun 2022**: Portal Jateng mencatat **6.096** unit rumah rusak (Berat: 611, Sedang: 869, Ringan: 4.616) dan belum mencatat kategori `Rumah Terendam`; sementara BNPB mencatat **3.087** `rumah_rusak` dan **222.949** `rumah_terendam`.
- **Tahun 2023**: Portal Jateng mencatat **2.874** unit rumah rusak (Berat: 210, Sedang: 257, Ringan: 2.407) dan **42.301** `Rumah Terendam`; sementara BNPB bersih mencatat **87** `rumah_rusak` dan **100.139** `rumah_terendam`.
- **Kesimpulan**: Kedua sumber memiliki cakupan dan metode klasifikasi kerusakan yang berbeda, serta `data/sampel/` hanya tersedia untuk tahun 2022–2023 tanpa data korban jiwa. Dengan demikian, `data/sampel/` diposisikan sebagai **validasi silang banjir 2022–2023**, sementara basis analisis utama 2022–2026 menggunakan BNPB.

---

## 2. Perbandingan Alternatif A, Alternatif B, dan Alternatif C (Banjir 2022–2026)

### A. Alternatif A (Top 5 Jumlah Kejadian Banjir Terbanyak)
1. **Kabupaten Cilacap** — 47 kejadian (1 korban jiwa; 244 rumah rusak; 112.351 rumah terendam)
2. **Kabupaten Grobogan** — 47 kejadian (6 korban jiwa; 170 rumah rusak; 94.182 rumah terendam)
3. **Kota Semarang** — 35 kejadian (18 korban jiwa; 28 rumah rusak; 94.033 rumah terendam)
4. **Kabupaten Brebes** — 35 kejadian (5 korban jiwa; 136 rumah rusak; 49.578 rumah terendam)
5. **Kabupaten Pati** — 34 kejadian (9 korban jiwa; 793 rumah rusak; 33.957 rumah terendam)

**Stabilitas periode**: Kelima wilayah di atas **konsisten bertahan pada Top 5** baik untuk rentang penuh `2022–2026` (586 kejadian) maupun saat tahun berjalan 2026 dikeluarkan (`2022–2025`, 512 kejadian).

### B. Sensitivitas Alternatif B (Dampak Banjir per 100.000 Penduduk)
Peringkat Top 5 Alternatif B bergantung pada definisi indikator dampak yang dipakai:

| Definisi Alternatif B | Peringkat 1 | Peringkat 2 | Peringkat 3 | Peringkat 4 | Peringkat 5 | Catatan Teknis |
| --- | --- | --- | --- | --- | --- | --- |
| **Indeks Komposit Terstandar** *(rata-rata skala proporsional terhadap maksimum `x / max × 100` dari Korban/100rb, Rusak/100rb, Terendam/100rb)* | **Kota Pekalongan** (59,98) | **Kab. Kudus** (52,08) | **Kab. Demak** (42,29) | **Kota Semarang** (42,26) | **Kab. Grobogan** (26,78) | Menyeimbangkan beban korban jiwa, kerusakan rumah, dan genangan banjir tanpa bias skala satuan. |
| **Penjumlahan langsung** (`Korban + Rumah Rusak + Rumah Terendam` / 100rb) | Kab. Demak (13.112,22) | Kota Pekalongan (11.169,60) | Kab. Kudus (7.367,33) | Kab. Grobogan (6.203,79) | Kab. Kendal (5.774,01) | **99,26%** skor ditentukan `rumah_terendam`; hanya menangkap 23,0% korban jiwa banjir se-Jateng. |
| **Korban + Rumah Rusak** / 100rb | Kota Pekalongan (697,31) | Kab. Rembang (302,03) | Kab. Pati (57,87) | Kab. Pekalongan (16,73) | Kab. Purbalingga (14,18) | Didominasi outlier `rumah_rusak` tunggal (Kota Pekalongan & Rembang); hanya menangkap 12,4% rumah terendam. |
| **Rumah Terdampak** (`Rusak + Terendam` / 100rb) | Kab. Demak (13.111,90) | Kota Pekalongan (11.169,60) | Kab. Kudus (7.366,08) | Kab. Grobogan (6.203,39) | Kab. Kendal (5.773,82) | Identik dengan penjumlahan langsung karena dominasi `rumah_terendam`. |
| **Rumah Rusak Saja** / 100rb | Kota Pekalongan (697,31) | Kab. Rembang (302,03) | Kab. Pati (57,22) | Kab. Pekalongan (16,44) | Kab. Purbalingga (13,71) | Mengabaikan skala genangan luas dan korban jiwa. |
| **Korban Jiwa Saja** (`M+H+L` / 100rb) | Kab. Kudus (1,25) | Kota Semarang (1,06) | Kab. Pati (0,65) | Kab. Pemalang (0,62) | Kab. Purbalingga (0,47) | Menangkap risiko fatalitas banjir, tetapi mengabaikan kerusakan dan genangan rumah masif. |

**Stabilitas periode Alternatif B (`Indeks Komposit Terstandar`)**:
- Pada `2022–2026`: **Kota Pekalongan, Kab. Kudus, Kab. Demak, Kota Semarang, Kab. Grobogan**.
- Pada tahun penuh `2022–2025`: **Kab. Kudus, Kota Pekalongan, Kota Semarang, Kab. Demak, Kab. Pati** (4 dari 5 wilayah identik; posisi ke-5 bergeser antara Kab. Grobogan dan Kab. Pati karena kejadian banjir 2026).

### C. Evaluasi terhadap Alternatif C (Alokasi Merata 35 Kabupaten/Kota)
Jika anggaran mitigasi dibagi rata ke seluruh 35 kabupaten/kota (**Alternatif C**), porsi untuk 5 wilayah hanya **5/35 = 14,29%**. Data banjir BNPB 2022–2026 menunjukkan konsentrasi risiko yang sangat timpang:

| Pendekatan (5 dari 35 Wilayah = 14,29%) | Pangsa Kejadian Banjir | Pangsa Korban Jiwa | Pangsa Rumah Rusak | Pangsa Rumah Terendam |
| --- | ---: | ---: | ---: | ---: |
| **Alternatif C (Alokasi Merata)** | 14,3% | 14,3% | 14,3% | 14,3% |
| **Alternatif A (Top 5 Kejadian)** | **33,8%** (`198/586`) | **39,0%** (`39/100`) | 21,2% (`1.371/6.471`) | 43,4% (`384.101/884.430`) |
| **Alternatif B — Penjumlahan Langsung** | 20,6% (`121/586`) | 23,0% (`23/100`) | 39,0% (`2.526/6.471`) | 47,4% (`419.659/884.430`) |
| **Alternatif B — Indeks Komposit Terstandar** | 23,9% (`140/586`) | **39,0%** (`39/100`) | **39,3%** (`2.543/6.471`) | **50,9%** (`450.525/884.430`) |

Dengan demikian, **Alternatif C tidak efisien** karena membagi sumber daya secara seragam pada wilayah berisiko rendah sekaligus mengencerkan intervensi pada kantong banjir utama Jawa Tengah.

---

## 3. Rekomendasi Final 5 Kabupaten/Kota Prioritas Mitigasi Banjir

Berdasarkan perbandingan efisiensi cakupan beban di atas, **pendekatan yang direkomendasikan adalah Alternatif B berbasis `Indeks Komposit Terstandar`**, dengan menolak Alternatif C:

1. **Kota Pekalongan** *(Skor 59,98 — Top 1 Alternatif B; 18 kejadian, 2.219 rumah rusak, 33.325 rumah terendam pada populasi 318.221 jiwa)*.
2. **Kabupaten Kudus** *(Skor 52,08 — Top 2 Alternatif B; 14 kejadian, 11 korban jiwa, 64.659 rumah terendam pada populasi 877.821 jiwa)*.
3. **Kabupaten Demak** *(Skor 42,29 — Top 3 Alternatif B; 26 kejadian, 4 korban jiwa, 124 rumah rusak, 164.326 rumah terendam pada populasi 1.254.204 jiwa)*.
4. **Kota Semarang** *(Skor 42,26 — **Irisan kuat Top 3 Alternatif A & Top 4 Alternatif B**; 35 kejadian, 18 korban jiwa, 28 rumah rusak, 94.033 rumah terendam)*.
5. **Kabupaten Grobogan** *(Skor 26,78 — **Irisan kuat Top 2 Alternatif A & Top 5 Alternatif B**; 47 kejadian, 6 korban jiwa, 170 rumah rusak, 94.182 rumah terendam)*.

**Alasan pemilihan**:
- Menargetkan **50,9% rumah terendam**, **39,3% rumah rusak**, dan **39,0% korban jiwa banjir** di Jawa Tengah hanya dengan memprioritaskan 14,29% wilayah (5 dari 35 kabupaten/kota).
- Secara otomatis mencakup dua wilayah irisan terkuat antara frekuensi dan dampak (**Kota Semarang** dan **Kabupaten Grobogan**) sekaligus menangkap wilayah berpenduduk lebih kecil namun menanggung intensitas banjir/rob sangat berat per kapita (**Kota Pekalongan**, **Kabupaten Kudus**, dan **Kabupaten Demak**).
- *Catatan tambahan untuk pengambil keputusan*: **Kabupaten Cilacap** (47 kejadian, 112.351 rumah terendam) dan **Kabupaten Pati** (34 kejadian, 793 rumah rusak, masuk Top 5 periode 2022–2025) layak ditempatkan sebagai kandidat prioritas lapis kedua (*watchlist*) pada fase anggaran berikutnya.
