# Handoff & Catatan Teknis: Data BNPB Banjir Jawa Tengah (2022–2026)

**Tanggal Penarikan Data**: 2026-11-29  
**Pembaruan Fokus Banjir**: 2026-12-04 (branch `feat/fokus-banjir`)  
**Sumber Data**: [Tabel Pencarian Data Bencana BNPB](https://gis.bnpb.go.id/databencana/tabel/pencarian.php)

## Ringkasan Sumber Data
Data kejadian **banjir** di Provinsi Jawa Tengah (periode 2022–2026) diambil langsung melalui permintaan `POST` ke halaman tabel pencarian BNPB tanpa memerlukan Selenium atau token sesi. Karena server tidak menyediakan filter provinsi, pengambilan dilakukan per tahun untuk seluruh Indonesia (`s_kejadian = BANJIR`) lalu difilter di Python pada kolom `provinsi == "JAWA TENGAH"`.

Field form `POST`:
- `s_kejadian`: `BANJIR`
- `tgl_awal`: `MM/DD/YYYY` (contoh `01/01/2022`)
- `tgl_akhir`: `MM/DD/YYYY` (contoh `12/31/2022`)
- `submit`: `Cari`

Hasil penarikan pada **29 November 2026** (mencakup tanggal kejadian aktual **`2022-01-06` s.d. `2026-10-31`**) menghasilkan **587 baris mentah banjir** di Jawa Tengah. Setelah pembersihan dan deduplikasi melalui `scripts/fetch_bnpb.py`, dataset final `data/bnpb_jateng_banjir.csv` berisi **586 kejadian banjir bersih** di seluruh **35 kabupaten/kota**:
- `2022`: 184 kejadian
- `2023`: 97 kejadian *(1 baris duplikat pasti dibuang dari 98 baris mentah)*
- `2024`: 80 kejadian
- `2025`: 151 kejadian
- `2026` (s.d. 31 Oktober 2026; bulan Agustus–September tidak ada catatan): 74 kejadian

## Catatan Kualitas Data & Pembersihan
1. **Keputusan Pemfokusan ke Banjir Saja**:
   - Sebelumnya proyek mencakup banjir dan tanah longsor, namun audit data (`01-riset/audit-proyek.md`) menunjukkan tabel `pencarian.php` BNPB mengalami penurunan tajam cakupan input `TANAH LONGSOR` sejak 2024, sementara dataset pembanding Portal Data Jateng (`data/sampel/`) juga hanya mencakup banjir.
   - Dengan memfokuskan ruang lingkup ke **banjir saja**, tren data tahunan BNPB jauh lebih stabil (1.265–1.702 kejadian/tahun secara nasional; 80–184/tahun di Jawa Tengah) dan 100% selaras dengan `data/sampel/`.
2. **Audit Duplikasi & Aturan Deduplikasi (`bersihkan_banjir`)**:
   - Dari 587 baris banjir mentah, tidak ada duplikat baris identik penuh, tetapi terdapat **7 `kode_identitas` ganda**.
   - Pemeriksaan manual satu per satu menunjukkan **6 pasangan adalah sub-kejadian sah** pada tanggal yang sama dengan kecamatan/desa atau besaran dampak berbeda (Cilacap `2022-04-20`, Banyumas `2022-06-26`, Brebes `2022-11-18` & `2025-01-20`, Pati `2023-02-24`, Tegal `2023-01-04`), sedangkan **1 pasangan adalah duplikat pasti**: `3307 101 2023 01 04 1` (Kab. Wonosobo, `2023-01-04`, sama-sama mencatat `rumah_terendam = 33`, namun satu baris kosong pada `lokasi` dan `penyebab`).
   - Aturan deduplikasi di `scripts/fetch_bnpb.py` hanya membuang duplikat yang identik pada kombinasi `(kode_identitas, id_kabupaten, tanggal, kejadian, seluruh kolom angka)` dengan tetap mempertahankan baris yang memiliki `lokasi`/`penyebab` paling lengkap.
3. **Definisi Operasional Indikator Dampak (Alternatif B)**:
   - Tabel BNPB memuat `meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, dan `fasum_rusak`, tetapi **tidak** menyediakan kolom jumlah korban terdampak/mengungsi.
   - Dataset pembanding `data/sampel/2022 Data Banjir.csv` dan `2023 Data Banjir.csv` juga tidak memuat kolom korban jiwa/mengungsi sehingga tepat digunakan sebagai validasi silang kerusakan rumah banjir 2022–2023.
   - Penjumlahan mentah (`korban_jiwa + rumah_rusak + rumah_terendam`) didominasi **99,26%** oleh `rumah_terendam`. Karena itu, `dashboard/app.py` menggunakan **`Indeks Komposit Terstandar`** berupa rata-rata skala proporsional terhadap maksimum (`x / max × 100`) dari `korban_per_100k`, `rusak_per_100k`, dan `terendam_per_100k`.
4. **Pembersihan Teknis Lainnya**:
   - Sel kosong pada kolom numerik (`meninggal`, `hilang`, `terluka`, `rumah_rusak`, `rumah_terendam`, `fasum_rusak`) dikonversi ke `0` (integer).
   - Kolom `kabupaten` dinormalisasi menjadi huruf kapital seragam, serta `lokasi` dan `penyebab` dibersihkan dari karakter baris baru (`\n` / `\r\n`) dan spasi berlebih.
   - Penggabungan (*join*) dengan data penduduk wajib menggunakan `id_kabupaten` (kode wilayah BPS 4 digit, misalnya `3376` Kota Tegal dan `3328` Kabupaten Tegal).
   - Berkas lama `data/bnpb_jateng_banjir_longsor.csv` dan `bnpb_jateng_banjir_longsor.csv` belum dihapus sesuai aturan `AGENTS.md` (menunggu izin eksplisit tim), namun tidak lagi digunakan sebagai sumber utama.
