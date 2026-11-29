# Handoff & Catatan Teknis: Data BNPB Banjir & Tanah Longsor Jawa Tengah

**Tanggal Handoff**: 2026-11-29  
**Kontributor Awal**: @Aydin  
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

## Catatan Kualitas Data & Keputusan Kelompok
Keputusan yang masih perlu difinalisasi bersama kelompok:
1. **Definisi Indikator Dampak untuk Alternatif B**:
   - Tabel BNPB memuat kolom `meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, dan `fasum_rusak`, namun **tidak** memuat kolom jumlah korban terdampak/mengungsi secara eksplisit sebagaimana disebut di `README.md`.
   - Opsi: mendefinisikan dampak di dashboard menggunakan komponen yang tersedia (mis. korban jiwa = `meninggal + hilang + terluka`, dampak bangunan = `rumah_rusak + rumah_terendam`, atau indikator gabungan berbobot/terpisah) dan/atau menggabungkan dengan dataset portal Jateng (`data/sampel/`).
   - Pada dashboard awal, disediakan pilihan komponen indikator dampak per 100.000 penduduk serta transparansi per komponen agar kelompok dapat mengevaluasi sensitivitas peringkat.
2. **Anomali Tanah Longsor Tahun 2024**:
   - Tercatat hanya **19 kejadian** tanah longsor di Jawa Tengah pada tahun 2024, jauh lebih rendah dibandingkan 2023 (129) maupun 2025 (45).
   - Perlu verifikasi lanjutan apakah angka ini mencerminkan kondisi aktual atau kelengkapan input data pada portal BNPB.

Hal teknis pembersihan data yang diterapkan:
- Sel kosong pada kolom numerik (`meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, `fasum_rusak`) dikonversi menjadi `0` (integer).
- Kolom `kode_identitas` dan `penyebab` banyak bernilai kosong pada periode terbaru sehingga tidak dijadikan kunci analisis.
- Kolom `lokasi` dirapikan dari karakter baris baru (`\n` / `\r\n`) dan spasi berlebih.
- Penggabungan (*join*) dengan data penduduk BPS wajib menggunakan `id_kabupaten` (kode wilayah BPS 4 digit, misalnya `3376` Kota Tegal dan `3328` Kabupaten Tegal) agar tidak tertukar antara kabupaten dan kota bernama sama.
- Data tahun 2026 hanya mencakup periode hingga akhir November 2026 sehingga perbandingan antar-tahun perlu disertai catatan ketidaklengkapan tahun berjalan.
