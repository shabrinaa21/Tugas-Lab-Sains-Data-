# Audit Proyek Kelompok 7 — Kesesuaian Goal Tugas, Referensi Visual, Data, dan Tata Kelola

**Tanggal Audit**: 2026-12-04  
**Baseline Commit**: `616c886` (branch `main`)  
**Acuan Audit**:
- `README.md` (goal tugas, pertanyaan utama, 6 tujuan, dan 3 alternatif keputusan)
- `AGENTS.md`, `HARNESS.md`, dan `LOG-AI.md` (aturan proyek & administrasi)
- Gambar referensi `peta-1.webp` (*Peta Terbuka Semarang v0.18*)

---

## Ringkasan Eksekutif

**Status keseluruhan: SUDAH ON-TRACK secara substansi (tidak melenceng), tetapi BELUM TUNTAS pada 4 aspek utama** — yakni visualisasi spasial seperti referensi, penguncian keputusan final 5 wilayah prioritas, kebersihan/validitas sebagian data, serta kelengkapan administrasi tugas.

| Dimensi Audit | Status | Ringkasan Temuan |
| --- | :---: | --- |
| Kesesuaian goal & 3 alternatif (`README.md`) | Baik (80%) | Alternatif A, B, C, uji sensitivitas, dan validasi silang sudah berjalan; keputusan final 5 wilayah belum dikunci dan definisi indikator di `README.md` belum selaras dengan implementasi. |
| Kesesuaian gaya/kualitas referensi (`peta-1.webp`) | Kurang (45%) | Belum ada peta koroplet Jawa Tengah, belum ada kartu profil wilayah, serta belum ada panel terpusat untuk **Temuan** dan **Asal & Mutu Data**. |
| Integritas data & kode | Cukup (70%) | Seluruh 35 kode wilayah BPS cocok sempurna, tetapi ada duplikasi baris BNPB, sumber data penduduk masih via Wikipedia, serta beberapa ketidakakuratan keterangan tanggal dan istilah normalisasi. |
| Tata kelola & administrasi (`AGENTS.md`, `HARNESS.md`) | Perlu Perbaikan (40%) | Folder `00-admin/bukti/` kosong, `HARNESS.md` masih memiliki 5 isian `_Belum diisi_`, dan `LOG-AI.md` belum mutakhir. |

---

## 1. Audit terhadap Goal Tugas (`README.md`)

### A. Yang Sudah Sesuai & Kuat
- **Alternatif A** (frekuensi kejadian terbanyak), **Alternatif B** (dampak per 100.000 penduduk), dan **Alternatif C** (alokasi merata 35 kabupaten/kota = 14,29% per 5 wilayah) telah diimplementasikan dan dibandingkan di `dashboard/app.py` dan `01-riset/analisis-prioritas-dan-validasi.md`.
- Identifikasi irisan dan perbedaan Top 5 antara Alternatif A dan B sudah eksplisit (`Masuk A & B`, `Hanya Alternatif A`, `Hanya Alternatif B`).
- Uji sensitivitas terhadap 6 definisi dampak dan 3 skenario periode (termasuk pengujian dampak anomali tanah longsor 2024 dan tahun berjalan 2026) serta validasi silang terhadap `data/sampel/` sudah dilakukan.

### B. Kesenjangan terhadap `README.md`
1. **Perbedaan definisi indikator Alternatif B**: `README.md` menyebut *"korban terdampak dan rumah rusak"*, sedangkan tabel pencarian BNPB tidak menyediakan kolom jumlah korban terdampak/mengungsi. Implementasi aktual menggunakan `korban_jiwa` (`meninggal + hilang + terluka`), `rumah_rusak`, dan `rumah_terendam`. Catatan kompromi sudah ada di `01-riset/handoff-bnpb.md`, tetapi `README.md` belum diperbarui agar konsisten.
2. **Keputusan final 5 kabupaten/kota belum dikunci**: `01-riset/analisis-prioritas-dan-validasi.md` baru menyajikan rekomendasi teknis berbasis opsi (Top 5 Indeks Komposit atau kombinasi irisan), sementara `dashboard/app.py` belum memiliki panel keputusan final yang langsung dapat dibaca pembuat kebijakan anggaran.
3. **Inkonsistensi rentang tahun antar-dokumen**: `AGENTS.md` masih mencantumkan periode **2020–2025**, sedangkan `README.md` dan seluruh data/dashboard menggunakan **2022–2026**.

---

## 2. Audit terhadap Referensi Visual (`peta-1.webp` — *Peta Terbuka Semarang*)

### A. Elemen yang Perlu Diadopsi (Gap saat Ini)
1. **Peta Koroplet Jawa Tengah**: Saat ini `dashboard/app.py` belum memiliki visualisasi peta sama sekali (hanya grafik batang, grafik garis, dan tabel). Menambahkan peta koroplet 35 kabupaten/kota Jawa Tengah (GeoJSON berbasis kode BPS `3301`–`3376`) dengan toggle **Alternatif A**, **Alternatif B**, dan **Irisan Top 5** beserta legenda kuintil/kategori akan membuat pola spasial jauh lebih jelas.
2. **Alur "Temuan" & Kartu Profil Kabupaten/Kota**: Referensi langsung menonjolkan ringkasan temuan utama dan kartu detail saat wilayah dipilih. Dashboard perlu menambahkan ringkasan **Temuan & Keputusan** di awal serta **Kartu Profil Kabupaten/Kota** untuk inspeksi cepat per wilayah.
3. **Panel Khusus "Asal & Mutu Data" + Transparansi Tanggal**: Referensi menampilkan tanggal data vs tanggal rakit di header, sumber di legenda, tab khusus `Asal data`/`Mutu data`, serta disclaimer di footer. Catatan kualitas data saat ini masih tersebar di caption kecil dan markdown terpisah; perlu disatukan di tab **Asal & Mutu Data**.

### B. Elemen yang Tidak Boleh Ditiru (Pencegahan *Scope Creep*)
- `peta-1.webp` merupakan platform kota pintar level **kelurahan Kota Semarang** dengan 11 topik lintas sektor (suhu permukaan/panas, sekolah, angkutan, usaha, cahaya malam, kamera CCTV, muka air laut, simulasi fasilitas baru).
- Proyek Kelompok 7 **tidak boleh** melebar ke topik di luar kebencanaan hidrometeorologi maupun mengecilkan cakupan menjadi level kelurahan satu kota saja; yang diadopsi cukup pola presentasi spasial, kejelasan temuan, dan transparansi asal/mutu data.

---

## 3. Temuan Audit Data, Metodologi, dan Kode

1. **Duplikasi data pada CSV BNPB (`data/bnpb_jateng_banjir_longsor.csv`)**:
   - Ditemukan **1 baris duplikat persis** (baris 816 & 818: `3308 102 2023 02 016 1`, Kab. Magelang, Tanah Longsor `2023-02-16`, `rumah_rusak = 1`).
   - Ditemukan **19 `kode_identitas` ganda** secara keseluruhan (7 di antaranya pada kategori `BANJIR`), termasuk pasangan baris yang identik secara angka namun salah satunya kosong pada `lokasi`/`penyebab` (contoh: baris 275 & 276 Kab. Wonosobo `2023-01-04`, `rumah_terendam = 33`). Perlu pemeriksaan dan aturan deduplikasi eksplisit di `scripts/fetch_bnpb.py`.
2. **Duplikasi berkas CSV di root repo**:
   - `bnpb_jateng_banjir_longsor.csv` di root repo identik byte-for-byte dengan `data/bnpb_jateng_banjir_longsor.csv`. Berkas ganda ini rawan tidak sinkron apabila skrip pembaruan dijalankan ulang (penghapusan harus menunggu izin eksplisit anggota tim sesuai `AGENTS.md`).
3. **Sumber data penduduk masih merujuk Wikipedia**:
   - Seluruh baris di `data/penduduk_jateng_bps.csv` mencantumkan sumber `Kepmendagri No. 300.2.2-2138 Tahun 2025 (via Wikipedia); kode wilayah BPS`. Angka penduduk perlu diverifikasi langsung ke sumber primer resmi (**BPS Provinsi Jawa Tengah** / Dukcapil Kemendagri).
4. **Ketidakakuratan keterangan rentang tanggal data**:
   - Tanggal kejadian terakhir aktual di `data/bnpb_jateng_banjir_longsor.csv` adalah **`2026-10-31`** (bulan Agustus dan September 2026 kosong), sedangkan dokumentasi dan dashboard menyebut *"s.d. akhir November 2026"*. Perlu dipisahkan tegas antara **tanggal data terakhir (`2026-10-31`)** dan **tanggal penarikan (`2026-11-29`)**.
5. **Istilah "Normalisasi Min-Max" vs implementasi aktual**:
   - Fungsi `_minmax_scale` di `dashboard/app.py` menghitung `series / max_val * 100` (**skala proporsional terhadap maksimum / Max-scaling**), bukan `(x - min) / (max - min) * 100` (untuk `terendam_per_100k`, nilai minimum adalah `0,82`, bukan `0`). Rumus `x / max × 100` lebih masuk akal untuk metrik berbasis nol, namun istilah pada laporan dan antarmuka sebaiknya diluruskan agar akurat secara matematis.
6. **Bug minor tie-breaker grafik utama**:
   - Pada `dashboard/app.py` (baris 658–665), `chart_df` menggunakan urutan `[sort_col, "total_dampak", "kabupaten_bps"]`, tetapi `chart_plot` tidak menyertakan `"total_dampak"` sehingga warna `Top N` dapat tertukar jika terjadi nilai seri di batas Top-N.

---

## 4. Audit Tata Kelola & Administrasi (`AGENTS.md`, `HARNESS.md`, `LOG-AI.md`)

- **Patuh**: Tidak ada kredensial/API key di repo, tidak ada PII korban, dan tidak ada folder `data/mentah/` yang ter-commit.
- **Belum terpenuhi**:
  1. `00-admin/bukti/` masih kosong (hanya `.gitkeep`), belum memuat tangkapan layar bertanggal kutipan portal data/dasbor maupun `sambungan-sheets.png` sebagaimana diminta `AGENTS.md` dan `HARNESS.md`.
  2. `HARNESS.md` masih memiliki 5 bagian bertanda `_Belum diisi_` (verifikasi `AGENTS.md` sesi baru, jumlah baris × kolom uji Google Sheets, penguji, tanggal uji, dan bukti tangkapan layar).
  3. `LOG-AI.md` baru berisi 1 entri (2026-11-29) dan belum mencatat pekerjaan lanjutan (commit `8fa8502` dan `616c886`).

---

## 5. Rencana Perubahan Ruang Lingkup (Tindak Lanjut Tim)

Setelah audit ini, tim memutuskan untuk memfokuskan ulang goal proyek pada **bencana banjir saja (tanpa tanah longsor)** pada branch terpisah (`feat/fokus-banjir`) agar ruang lingkup mitigasi dan analisis lebih ringkas serta mendalam. Dampak positif langsung dari fokus banjir saja terhadap temuan audit di atas:
- Menghilangkan ketergantungan pada anomali data `TANAH LONGSOR` 2024 di portal GIS BNPB (cakupan `BANJIR` jauh lebih stabil: 587 kejadian di seluruh 35 kabupaten/kota pada 2022–2026, dengan 0 duplikat persis dan 7 `kode_identitas` ganda untuk diaudit).
- Menyelaraskan 100% jenis bencana dengan dataset pembanding Portal Data Jateng (`data/sampel/2022 Data Banjir.csv` & `2023 Data Banjir.csv`) yang memang khusus banjir.
- Memungkinkan rekomendasi mitigasi dan peta koroplet Jawa Tengah berfokus secara tajam pada penanganan banjir (frekuensi vs beban korban jiwa, rumah rusak, dan rumah terendam per 100.000 penduduk).
