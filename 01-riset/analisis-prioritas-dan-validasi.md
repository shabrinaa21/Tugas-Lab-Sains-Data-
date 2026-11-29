# Analisis Prioritas Wilayah, Sensitivitas Indikator, dan Validasi Data (2022–2026)

**Tanggal Analisis**: 2026-11-29  
**Dataset Utama**:
- Kejadian & dampak bencana BNPB (`data/bnpb_jateng_banjir_longsor.csv`, 952 baris: 587 banjir, 365 tanah longsor; periode `2022-01-01` s.d. akhir November 2026).
- Jumlah penduduk 35 kabupaten/kota Jawa Tengah (`data/penduduk_jateng_bps.csv`, Kepmendagri No. 300.2.2-2138 Tahun 2025 dengan kode wilayah BPS `3301`–`3376`).
- Data pembanding banjir Portal Data Jateng (`data/sampel/2022 Data Banjir.csv` dan `data/sampel/2023 Data Banjir.csv`).

---

## 1. Verifikasi Anomali Tanah Longsor 2024 & Kualitas Data

### A. Anomali `TANAH LONGSOR` 2024 pada Portal GIS BNPB
Pengujian langsung melalui permintaan `POST` ke `https://gis.bnpb.go.id/databencana/tabel/pencarian.php` untuk seluruh Indonesia menunjukkan:

| Tahun | Banjir (Nasional `<tr>` data) | Banjir (Jateng) | Tanah Longsor (Nasional `<tr>` data) | Tanah Longsor (Jateng) |
| --- | ---: | ---: | ---: | ---: |
| 2022 | 1.573 | 184 | 684 | 147 |
| 2023 | 1.265 | 98 | 608 | 129 |
| 2024 | 1.510 | 80 | **212** | **19** |
| 2025 | 1.702 | 151 | **246** | **45** |
| 2026 (s.d. Nov) | 626 | 74 | 115 | 25 |

- Skrip `scripts/fetch_bnpb.py` menarik seluruh baris yang tersedia di halaman tersebut tanpa pemotongan; pengulangan query dengan `s_kejadian=""` (semua jenis bencana) pada Q1 2024 juga menghasilkan jumlah `TANAH LONGSOR` yang sama (67 nasional, 12 Jateng).
- Secara nasional, publikasi resmi BNPB untuk tahun 2024 mencatat **933 kejadian tanah longsor** (jauh di atas 212 baris pada tabel `pencarian.php`), sementara BPBD Kabupaten Magelang mencatat 156 kejadian tanah longsor sepanjang 2024.
- **Kesimpulan**: Penurunan tajam data `TANAH LONGSOR` tahun 2024 (dan masih rendahnya cakupan 2025) bersumber dari **ketidaklengkapan input/sinkronisasi pada tabel pencarian `gis.bnpb.go.id`**, sehingga perbandingan tren tahunan wajib disertai catatan kehati-hatian dan uji sensitivitas tanpa 2024/2026.

### B. Outlier Pencatatan `rumah_rusak` Tunggal
Beberapa kejadian banjir mencatat angka `rumah_rusak` sangat tinggi dalam satu baris:
- **Kota Pekalongan** (`2024-01-10`, Banjir): `rumah_rusak = 2.215`, `rumah_terendam = 0`, `korban_jiwa = 0`.
- **Kabupaten Rembang** (`2022-10-14`, Banjir): `rumah_rusak = 1.881`, `rumah_terendam = 1.880`, `korban_jiwa = 0`.
- **Kabupaten Tegal** (`2026-02-02`, Tanah Longsor): `rumah_rusak = 691`, `rumah_terendam = 0`, `korban_jiwa = 0`.

### C. Validasi Silang terhadap Dataset Portal Data Jateng (`data/sampel/`)
Seluruh 35 kabupaten/kota pada `2022 Data Banjir.csv` dan `2023 Data Banjir.csv` berhasil dipetakan ke kode BPS `data/penduduk_jateng_bps.csv` tanpa ada wilayah yang tidak cocok:
- **Tahun 2022 (Banjir)**: Dataset Jateng mencatat **6.096** unit rumah rusak (Berat: 611, Sedang: 869, Ringan: 4.616) dan belum memuat kategori `Rumah Terendam`; sementara BNPB mencatat **3.087** `rumah_rusak` dan **222.949** `rumah_terendam`.
- **Tahun 2023 (Banjir)**: Dataset Jateng mencatat **2.874** unit rumah rusak (Berat: 210, Sedang: 257, Ringan: 2.407) dan **42.301** `Rumah Terendam`; sementara BNPB mencatat **87** `rumah_rusak` dan **100.172** `rumah_terendam` (beberapa kabupaten identik persis seperti Kabupaten Pekalongan: 6 rumah rusak dan 3.703 rumah terendam di kedua sumber, sementara Demak berbeda tajam).
- **Kesimpulan**: Kedua sumber menggunakan definisi/cakupan pelaporan lapangan yang berbeda; `data/sampel/` juga tidak memuat korban terdampak/mengungsi maupun kejadian tanah longsor, sehingga tepat diposisikan sebagai **validasi silang banjir 2022–2023** sementara basis analisis utama 2022–2026 tetap menggunakan BNPB.

---

## 2. Perbandingan Alternatif A, Alternatif B, dan Alternatif C (2022–2026)

### A. Alternatif A (Top 5 Jumlah Kejadian Terbanyak)
1. **Kabupaten Cilacap** — 75 kejadian (47 banjir, 28 longsor)
2. **Kabupaten Brebes** — 62 kejadian (35 banjir, 27 longsor)
3. **Kota Semarang** — 58 kejadian (35 banjir, 23 longsor)
4. **Kabupaten Grobogan** — 50 kejadian (47 banjir, 3 longsor)
5. **Kabupaten Banyumas** — 48 kejadian (23 banjir, 25 longsor)

**Stabilitas**: Kelima wilayah di atas **tetap sama persis** pada Top 5 baik untuk rentang 2022–2026, tahun penuh 2022–2025, maupun saat tahun anomali 2024 dan 2026 dikeluarkan (`2022, 2023, 2025`).

### B. Sensitivitas Alternatif B (Dampak per 100.000 Penduduk)
Peringkat Top 5 Alternatif B sangat bergantung pada definisi indikator dampak:

| Definisi Alternatif B | Peringkat 1 | Peringkat 2 | Peringkat 3 | Peringkat 4 | Peringkat 5 | Catatan Teknis |
| --- | --- | --- | --- | --- | --- | --- |
| **Penjumlahan langsung** (`Korban + Rumah Rusak + Rumah Terendam` / 100rb) | Kab. Demak | Kota Pekalongan | Kab. Kudus | Kab. Grobogan | Kab. Kendal | >98% skor ditentukan `rumah_terendam`; hanya menangkap 8,7% korban jiwa se-Jateng. |
| **Korban + Rumah Rusak** / 100rb | Kota Pekalongan | Kab. Rembang | Kab. Pati | Kab. Tegal | Kab. Banjarnegara | Didominasi outlier `rumah_rusak` banjir tunggal (Kota Pekalongan & Rembang). |
| **Korban Jiwa saja** (`M+H+L` / 100rb) | Kab. Banjarnegara | Kab. Cilacap | Kota Salatiga | Kab. Pekalongan | Kab. Kudus | Menangkap wilayah rawan longsor mematikan, namun mengabaikan kerusakan rumah banjir masif. |
| **Indeks Komposit Terstandar** (rata-rata Min-Max 0–100 dari `Korban/100rb`, `Rumah Rusak/100rb`, `Rumah Terendam/100rb`) | **Kota Pekalongan** (60,0) | **Kab. Cilacap** (43,0) | **Kab. Demak** (36,2) | **Kab. Banjarnegara** (35,5) | **Kab. Pekalongan** (35,4) | Menyeimbangkan beban korban jiwa, kerusakan rumah, dan genangan banjir tanpa bias skala satuan. |

### C. Evaluasi terhadap Alternatif C (Alokasi Merata 35 Kabupaten/Kota)
Jika anggaran/fokus mitigasi dibagi rata ke 35 kabupaten/kota (**Alternatif C**), porsi perhatian untuk 5 wilayah hanya **5/35 = 14,29%**. Padahal data BNPB 2022–2026 menunjukkan konsentrasi risiko yang sangat timpang:
- **Top 5 Alternatif A** (14,29% wilayah) menyumbang **30,8%** total kejadian (`293/952`), **34,0%** korban jiwa (`145/426`), dan **40,4%** rumah terendam (`357.384/884.492`).
- **Top 5 Alternatif B (Penjumlahan langsung)** menyumbang **47,4%** rumah terendam (`419.659/884.492`), namun hanya **8,7%** korban jiwa (`37/426`).
- **Top 5 Alternatif B (Indeks Komposit Terstandar)** menyumbang **48,4%** korban jiwa (`206/426`), **35,8%** rumah rusak (`3.406/9.508`), dan **39,4%** rumah terendam (`348.563/884.492`).

Dengan demikian, **Alternatif C tidak efisien** karena membagi sumber daya secara seragam pada wilayah berisiko rendah sekaligus mengencerkan intervensi di kantong-kantong bencana utama.

---

## 3. Rekomendasi Teknis untuk Keputusan Kelompok
1. **Tolak Alternatif C** karena ketimpangan beban kejadian dan dampak di Jawa Tengah sangat tinggi (5 wilayah teratas menanggung 30–47% beban provinsi).
2. **Gunakan Alternatif B berbasis `Indeks Komposit Terstandar` yang dipadukan dengan irisan Alternatif A** ketimbang penjumlahan mentah `Korban + Rumah Rusak + Rumah Terendam`:
   - Penjumlahan mentah berisiko mengabaikan wilayah rawan longsor dengan korban jiwa tinggi seperti **Kabupaten Banjarnegara** (60 korban jiwa, 31 longsor) dan **Kabupaten Cilacap** (75 kejadian, 98 korban jiwa).
   - Sebaliknya, `Indeks Komposit Terstandar` per 100.000 penduduk secara bersamaan menangkap wilayah terdampak banjir pesisir/pantura berintensitas tinggi (**Kota Pekalongan**, **Kabupaten Demak**, **Kabupaten Pekalongan**) dan wilayah berisiko korban jiwa/longsor tinggi (**Kabupaten Cilacap**, **Kabupaten Banjarnegara**).
3. Apabila kelompok menginginkan kombinasi lintas pendekatan (frekuensi tinggi sekaligus dampak tinggi per penduduk), wilayah seperti **Kabupaten Cilacap** (Top 1 Alternatif A & Top 2 Indeks Komposit) dan **Kabupaten Grobogan** (Top 4 Alternatif A & Top 4 penjumlahan dampak) menjadi kandidat irisan terkuat.
