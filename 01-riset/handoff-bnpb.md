# Handoff & Catatan Teknis: Data BNPB Banjir & Tanah Longsor Jawa Tengah

**Tanggal Handoff**: 2026-11-29  
**Sumber Data**: [Tabel Pencarian Data Bencana BNPB](https://gis.bnpb.go.id/databencana/tabel/pencarian.php)

## Ringkasan Sumber Data
Data kejadian banjir dan tanah longsor di Provinsi Jawa Tengah (periode 2022–2026) diambil langsung melalui permintaan `POST` ke halaman tabel pencarian BNPB tanpa memerlukan Selenium atau token sesi. Karena server tidak menyediakan filter provinsi, pengambilan dilakukan per tahun untuk seluruh Indonesia lalu difilter di Python pada kolom `provinsi == "JAWA TENGAH"`.

Field form `POST`:
- `s_kejadian`: `BANJIR` atau `TANAH LONGSOR`
- `tgl_awal`: `MM/DD/YYYY` (contoh `01/01/2022`)
- `tgl_akhir`: `MM/DD/YYYY` (contoh `12/31/2022`)
- `submit`: `Cari`

Hasil uji coba pada 29 November 2026 (periode 1 Jan 2022 – 29 Nov 2026) menghasilkan **952 kejadian** di Jawa Tengah:
- **Banjir**: 587 kejadian (2022: 184, 2023: 98, 2024: 80, 2025: 151, 2026 s.d. Nov: 74)
- **Tanah Longsor**: 365 kejadian (2022: 147, 2023: 129, 2024: 19, 2025: 45, 2026 s.d. Nov: 25)

## Catatan Kualitas Data & Status Verifikasi
Tindak lanjut terhadap dua butir yang sebelumnya terbuka:
1. **Definisi Indikator Dampak untuk Alternatif B** *(Sudah dievaluasi; siap dipilih di dashboard)*:
   - Tabel BNPB memuat kolom `meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, dan `fasum_rusak`, namun **tidak** memuat kolom jumlah korban terdampak/mengungsi secara eksplisit sebagaimana disebut di `README.md`.
   - Hasil validasi terhadap `data/sampel/2022 Data Banjir.csv` dan `2023 Data Banjir.csv` (Portal Data Jateng) menunjukkan dataset Jateng juga **tidak** memuat kolom korban terdampak/mengungsi, hanya mencakup bencana banjir (tanpa tanah longsor), dan hanya tersedia untuk tahun 2022–2023. Oleh karena itu, `data/sampel/` paling tepat digunakan sebagai **validasi silang kerusakan banjir 2022–2023**, bukan pengganti dataset BNPB.
   - Uji sensitivitas menunjukkan penjumlahan mentah (`korban_jiwa + rumah_rusak + rumah_terendam`) didominasi lebih dari 98% oleh `rumah_terendam` (puluhan hingga ratusan ribu unit), sehingga menenggelamkan komponen korban jiwa dan wilayah rawan longsor seperti Kabupaten Banjarnegara.
   - Untuk mengatasi bias skala antar-komponen tersebut, dashboard kini menyediakan opsi **`Indeks Komposit Terstandar (Korban + Rumah Rusak + Rumah Terendam)`** (normalisasi Min-Max 0–100 per komponen per 100.000 penduduk dengan bobot setara), di samping opsi penjumlahan langsung dan per-komponen, serta tab **Sensitivitas & Alternatif C** untuk membandingkan peringkat lintas definisi.
2. **Anomali Tanah Longsor Tahun 2024** *(Sudah diverifikasi ke sumber BNPB)*:
   - Pengecekan ulang langsung ke `gis.bnpb.go.id/databencana/tabel/pencarian.php` memastikan bahwa `scripts/fetch_bnpb.py` tidak melakukan pemotongan data: pada portal `pencarian.php`, catatan `TANAH LONGSOR` skala **nasional** memang turun drastis dari **684 baris (2022)** dan **608 baris (2023)** menjadi **212 baris (2024)**, **246 baris (2025)**, dan **115 baris (2026 s.d. Nov)** (sedangkan `BANJIR` tetap stabil di 1.265–1.702 baris/tahun).
   - Sebagai pembanding, laporan resmi BNPB tahun 2024 mencatat **933 kejadian tanah longsor secara nasional**, dan BPBD Kabupaten Magelang sendiri mencatat **156 kejadian tanah longsor pada 2024**. Dengan demikian, angka 19 kejadian tanah longsor Jateng pada 2024 di `pencarian.php` mencerminkan **keterbatasan kelengkapan input/sinkronisasi pada tabel pencarian GIS BNPB mulai 2024**, bukan kondisi riil di lapangan.
   - Hasil analisis rinci, perbandingan Alternatif A vs B vs C, dan rekomendasi prioritas didokumentasikan di [`01-riset/analisis-prioritas-dan-validasi.md`](analisis-prioritas-dan-validasi.md).

Hal teknis pembersihan data yang diterapkan:
- Sel kosong pada kolom numerik (`meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, `fasum_rusak`) dikonversi menjadi `0` (integer).
- Kolom `kode_identitas` dan `penyebab` banyak bernilai kosong pada periode terbaru sehingga tidak dijadikan kunci analisis.
- Kolom `lokasi` dirapikan dari karakter baris baru (`\n` / `\r\n`) dan spasi berlebih.
- Penggabungan (*join*) dengan data penduduk BPS wajib menggunakan `id_kabupaten` (kode wilayah BPS 4 digit, misalnya `3376` Kota Tegal dan `3328` Kabupaten Tegal) agar tidak tertukar antara kabupaten dan kota bernama sama.
- Data tahun 2026 hanya mencakup periode hingga akhir November 2026 sehingga perbandingan antar-tahun perlu disertai catatan ketidaklengkapan tahun berjalan.
