# Analisis Prioritas Wilayah Mitigasi Banjir, Sensitivitas Indikator, dan Validasi Data (2022–2026)

**Tanggal Pembaruan Analisis**: 2026-12-04 (khusus bencana banjir, cabang `feat/fokus-banjir`)  
**Dataset Utama**:
- Kejadian dan dampak banjir BNPB: `data/bnpb_jateng_banjir.csv` (**586 kejadian banjir bersih** di seluruh **35 kabupaten/kota**; tanggal kejadian aktual `2022-01-06` s.d. `2026-10-31`, ditarik `2026-11-29`).
- Jumlah penduduk 35 kabupaten/kota Jawa Tengah: `data/penduduk_jateng_bps.csv` (Kepmendagri No. 300.2.2-2138 Tahun 2025 via Wikipedia, kode wilayah BPS `3301` sampai `3376`; masih memerlukan verifikasi langsung ke publikasi primer BPS atau Dukcapil).
- Data pembanding banjir Portal Data Jateng: `data/sampel/2022 Data Banjir.csv` dan `data/sampel/2023 Data Banjir.csv`.

## 1. Gambaran Umum dan Mutu Data Banjir (2022–2026)

### A. Distribusi Tahunan dan Total Dampak Banjir Jawa Tengah
Dataset `data/bnpb_jateng_banjir.csv` merekam 586 kejadian banjir bersih di Jawa Tengah dengan sebaran tahunan: `2022` (184 kejadian), `2023` (97 kejadian), `2024` (80 kejadian), `2025` (151 kejadian), dan `2026` s.d. 31 Oktober (74 kejadian). Total dampak yang tercatat mencapai **100 korban jiwa** (59 meninggal, 2 hilang, 39 terluka), **6.471 rumah rusak**, **884.430 rumah terendam**, dan **231 fasilitas umum rusak**.

Data tahun 2026 baru memuat kejadian sampai `2026-10-31` tanpa catatan pada bulan Juli sampai September 2026. Karena periode 2026 belum genap satu tahun, perbandingan tahunan wajib disertai uji sensitivitas tahun penuh (`2022–2025`).

### B. Audit Duplikasi dan Pencilan Pencatatan Tunggal
Dari 587 baris banjir mentah, 1 duplikat pasti dibuang (`3307 101 2023 01 04 1`, Kab. Wonosobo `2023-01-04`, `rumah_terendam = 33`, baris tanpa keterangan lokasi dan penyebab). Enam pasangan `kode_identitas` ganda lainnya tetap dipertahankan karena merekam kecamatan atau dampak yang berbeda.

Audit juga menemukan pencilan (*outlier*) `rumah_rusak` tunggal di tiga wilayah:
- **Kota Pekalongan** (`2024-01-10`): `rumah_rusak = 2.215`, `rumah_terendam = 0`, `korban_jiwa = 0`.
- **Kabupaten Rembang** (`2022-10-14`): `rumah_rusak = 1.881`, `rumah_terendam = 1.880`, `korban_jiwa = 0`.
- **Kabupaten Pati** (`2022-11-30`): `rumah_rusak = 632`, `rumah_terendam = 4.219`, `korban_jiwa = 9`.

Selain itu, empat wilayah mencatat kejadian `rumah_terendam` masif tunggal:
- **Kabupaten Cilacap** (`2025-10-12`): `65.094` rumah terendam.
- **Kota Semarang** (`2024-03-13`): `48.250` rumah terendam.
- **Kabupaten Kudus** (`2022-12-31`): `44.713` rumah terendam.
- **Kabupaten Demak** (`2024-03-13` dan `2022-12-31`): `40.354` dan `39.240` rumah terendam.

### C. Validasi Silang terhadap Dataset Portal Data Jateng (`data/sampel/`)
Seluruh 35 kabupaten/kota pada `2022 Data Banjir.csv` dan `2023 Data Banjir.csv` cocok dipetakan ke kode BPS di `data/penduduk_jateng_bps.csv` tanpa satu pun wilayah yang gagal dipasangkan.

Pada 2022, Portal Data Jateng mencatat **6.096** unit rumah rusak (Berat: 611, Sedang: 869, Ringan: 4.616) dan belum mencatat kategori `Rumah Terendam`. Pada tahun yang sama, BNPB mencatat **3.087** `rumah_rusak` dan **222.949** `rumah_terendam`. Pada 2023, Portal Data Jateng mencatat **2.874** unit rumah rusak (Berat: 210, Sedang: 257, Ringan: 2.407) dan **42.301** `Rumah Terendam`, sedangkan data BNPB bersih mencatat **87** `rumah_rusak` dan **100.139** `rumah_terendam`.

Perbedaan angka itu menunjukkan kedua sumber memakai cakupan dan metode klasifikasi kerusakan yang tidak sama. Karena `data/sampel/` hanya tersedia untuk 2022 sampai 2023 dan tidak memuat data korban jiwa, berkas tersebut dipakai sebagai **validasi silang banjir 2022 sampai 2023**, sedangkan basis analisis utama 2022 sampai 2026 menggunakan data BNPB.

## 2. Perbandingan Alternatif A, Alternatif B, dan Alternatif C (Banjir 2022–2026)

### A. Alternatif A (Top 5 Frekuensi Kejadian Banjir Terbanyak)
1. **Kabupaten Cilacap**: 47 kejadian (1 korban jiwa, 244 rumah rusak, 112.351 rumah terendam).
2. **Kabupaten Grobogan**: 47 kejadian (6 korban jiwa, 170 rumah rusak, 94.182 rumah terendam).
3. **Kota Semarang**: 35 kejadian (18 korban jiwa, 28 rumah rusak, 94.033 rumah terendam).
4. **Kabupaten Brebes**: 35 kejadian (5 korban jiwa, 136 rumah rusak, 49.578 rumah terendam).
5. **Kabupaten Pati**: 34 kejadian (9 korban jiwa, 793 rumah rusak, 33.957 rumah terendam).

Kelima wilayah tersebut **konsisten bertahan pada Top 5** baik pada rentang penuh `2022–2026` (586 kejadian) maupun saat tahun berjalan 2026 dikeluarkan (`2022–2025`, 512 kejadian).

### B. Sensitivitas Alternatif B (Dampak Banjir per 100.000 Penduduk)
Peringkat Top 5 Alternatif B bergantung pada definisi indikator dampak yang dipakai:

| Definisi Alternatif B | Peringkat 1 | Peringkat 2 | Peringkat 3 | Peringkat 4 | Peringkat 5 | Catatan Teknis |
| --- | --- | --- | --- | --- | --- | --- |
| **Indeks Komposit Terstandar** *(rata-rata skala proporsional terhadap maksimum `x / max × 100` dari Korban/100 ribu, Rusak/100 ribu, dan Terendam/100 ribu)* | **Kota Pekalongan** (59,98) | **Kab. Kudus** (52,08) | **Kab. Demak** (42,29) | **Kota Semarang** (42,26) | **Kab. Grobogan** (26,78) | Menyeimbangkan beban korban jiwa, kerusakan rumah, dan genangan banjir tanpa bias skala satuan. |
| **Penjumlahan Langsung** (`Korban + Rumah Rusak + Rumah Terendam` per 100 ribu) | Kab. Demak (13.112,22) | Kota Pekalongan (11.169,60) | Kab. Kudus (7.367,33) | Kab. Grobogan (6.203,79) | Kab. Kendal (5.774,01) | **99,26%** skor ditentukan oleh `rumah_terendam`, sehingga hanya menangkap 23,0% korban jiwa banjir se-Jawa Tengah. |
| **Korban Jiwa + Rumah Rusak** (per 100 ribu) | Kota Pekalongan (697,31) | Kab. Rembang (302,03) | Kab. Pati (57,87) | Kab. Pekalongan (16,73) | Kab. Purbalingga (14,18) | Didominasi pencilan `rumah_rusak` tunggal (Kota Pekalongan dan Rembang), sehingga hanya menangkap 12,4% rumah terendam. |
| **Rumah Terdampak** (`Rusak + Terendam` per 100 ribu) | Kab. Demak (13.111,90) | Kota Pekalongan (11.169,60) | Kab. Kudus (7.366,08) | Kab. Grobogan (6.203,39) | Kab. Kendal (5.773,82) | Identik dengan penjumlahan langsung karena dominasi `rumah_terendam`. |
| **Rumah Rusak Saja** (per 100 ribu) | Kota Pekalongan (697,31) | Kab. Rembang (302,03) | Kab. Pati (57,22) | Kab. Pekalongan (16,44) | Kab. Purbalingga (13,71) | Mengabaikan skala genangan luas dan korban jiwa. |
| **Korban Jiwa Saja** (`M+H+L` per 100 ribu) | Kab. Kudus (1,25) | Kota Semarang (1,06) | Kab. Pati (0,65) | Kab. Pemalang (0,62) | Kab. Purbalingga (0,47) | Menangkap risiko fatalitas banjir, tetapi mengabaikan kerusakan dan genangan rumah masif. |

Pada pengujian stabilitas periode untuk **Indeks Komposit Terstandar**, daftar Top 5 periode `2022–2026` terdiri atas **Kota Pekalongan, Kab. Kudus, Kab. Demak, Kota Semarang, dan Kab. Grobogan**. Saat tahun berjalan 2026 dikeluarkan (`2022–2025`), daftarnya adalah **Kab. Kudus, Kota Pekalongan, Kota Semarang, Kab. Demak, dan Kab. Pati**. Empat dari lima wilayah tetap sama, sementara posisi kelima bergeser antara Kab. Grobogan dan Kab. Pati akibat kejadian banjir 2026.

### C. Evaluasi terhadap Alternatif C (Alokasi Merata 35 Kabupaten/Kota)
Jika anggaran mitigasi dibagi rata ke seluruh 35 kabupaten/kota (**Alternatif C**), porsi untuk 5 wilayah hanya **5/35 = 14,29%**. Data banjir BNPB 2022 sampai 2026 menunjukkan konsentrasi risiko yang timpang:

| Pendekatan (5 dari 35 Wilayah = 14,29%) | Pangsa Kejadian Banjir | Pangsa Korban Jiwa | Pangsa Rumah Rusak | Pangsa Rumah Terendam |
| --- | ---: | ---: | ---: | ---: |
| **Alternatif C (Alokasi Merata)** | 14,3% | 14,3% | 14,3% | 14,3% |
| **Alternatif A (Top 5 Kejadian)** | **33,8%** (`198/586`) | **39,0%** (`39/100`) | 21,2% (`1.371/6.471`) | 43,4% (`384.101/884.430`) |
| **Alternatif B (Penjumlahan Langsung)** | 20,6% (`121/586`) | 23,0% (`23/100`) | 39,0% (`2.526/6.471`) | 47,4% (`419.659/884.430`) |
| **Alternatif B (Indeks Komposit Terstandar)** | 23,9% (`140/586`) | **39,0%** (`39/100`) | **39,3%** (`2.543/6.471`) | **50,9%** (`450.525/884.430`) |

Hasil tersebut membuktikan **Alternatif C tidak efisien** karena menyalurkan porsi yang sama pada wilayah berisiko rendah sekaligus mengencerkan intervensi di kantong banjir utama Jawa Tengah.

## 3. Rekomendasi Final 5 Kabupaten/Kota Prioritas Mitigasi Banjir

Berdasarkan efisiensi cakupan beban di atas, **pendekatan yang direkomendasikan adalah Alternatif B berbasis `Indeks Komposit Terstandar`**, dengan menolak Alternatif C:

1. **Kota Pekalongan** (Skor 59,98, Peringkat 1 Alternatif B): 18 kejadian, 2.219 rumah rusak, dan 33.325 rumah terendam pada populasi 318.221 jiwa.
2. **Kabupaten Kudus** (Skor 52,08, Peringkat 2 Alternatif B): 14 kejadian, 11 korban jiwa, dan 64.659 rumah terendam pada populasi 877.821 jiwa.
3. **Kabupaten Demak** (Skor 42,29, Peringkat 3 Alternatif B): 26 kejadian, 4 korban jiwa, 124 rumah rusak, dan 164.326 rumah terendam pada populasi 1.254.204 jiwa.
4. **Kota Semarang** (Skor 42,26, **irisan kuat Peringkat 3 Alternatif A dan Peringkat 4 Alternatif B**): 35 kejadian, 18 korban jiwa, 28 rumah rusak, dan 94.033 rumah terendam.
5. **Kabupaten Grobogan** (Skor 26,78, **irisan kuat Peringkat 2 Alternatif A dan Peringkat 5 Alternatif B**): 47 kejadian, 6 korban jiwa, 170 rumah rusak, dan 94.182 rumah terendam.

Hanya dengan memprioritaskan 14,29% wilayah (5 dari 35 kabupaten/kota), paket ini langsung menyasar **50,9% rumah terendam**, **39,3% rumah rusak**, dan **39,0% korban jiwa banjir** di Jawa Tengah. Pilihan ini otomatis mencakup dua wilayah irisan terkuat antara frekuensi dan dampak (**Kota Semarang** dan **Kabupaten Grobogan**), sekaligus menangkap wilayah berpenduduk lebih kecil, tetapi menanggung intensitas banjir atau rob sangat berat per kapita (**Kota Pekalongan**, **Kabupaten Kudus**, dan **Kabupaten Demak**).

Sebagai catatan bagi pengambil keputusan, **Kabupaten Cilacap** (47 kejadian, 112.351 rumah terendam) dan **Kabupaten Pati** (34 kejadian, 793 rumah rusak, masuk Top 5 periode 2022 sampai 2025) layak ditempatkan pada daftar pantauan (*watchlist*) untuk fase anggaran berikutnya.
