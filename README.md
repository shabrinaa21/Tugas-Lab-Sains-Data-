## Penentuan Prioritas Wilayah Mitigasi Banjir dan Tanah Longsor di Jawa Tengah Berbasis Data Kejadian dan Dampak per Penduduk

## Anggota Kelompok 7
1. Shabrina Aisyah Aulia (12010223140010)
2. Nisazka Syaula Hapsari (12010223140013)
3. Fitra Dya Bela Ivanto (12010223140064)

## DESKRIPSI PROYEK
Proyek ini merupakan analisis berbasis data yang berfokus pada penentuan wilayah prioritas mitigasi banjir dan tanah longsor di Provinsi Jawa Tengah. Penentuan prioritas dilakukan dengan membandingkan frekuensi kejadian bencana dan besarnya dampak terhadap penduduk pada masing-masing kabupaten/kota selama periode 2022–2026.

**Proyek ini membantu menjawab satu pertanyaan utama:**

Kabupaten/kota mana di Jawa Tengah yang sebaiknya didahulukan untuk program mitigasi banjir dan tanah longsor?

Analisis dilakukan melalui pengolahan dan integrasi data kejadian bencana, korban terdampak, rumah rusak, serta jumlah penduduk. Hasil pengolahan digunakan untuk membandingkan wilayah berdasarkan jumlah kejadian dan indikator dampak per 100.000 penduduk sebagai dasar penentuan prioritas mitigasi.

**TUJUAN PROYEK**
1. Mengidentifikasi kabupaten/kota di Jawa Tengah dengan tingkat kejadian banjir dan tanah longsor tertinggi selama periode 2022–2026.
2. Mengevaluasi tingkat dampak bencana pada setiap wilayah berdasarkan jumlah korban terdampak dan rumah rusak, dengan mempertimbangkan jumlah penduduk.
3. Membandingkan hasil penentuan prioritas wilayah berdasarkan frekuensi kejadian bencana dan indikator dampak per 100.000 penduduk.
4. Mengidentifikasi perbedaan wilayah yang masuk dalam lima peringkat teratas pada kedua pendekatan sebagai dasar evaluasi penentuan prioritas.
5. Menentukan pendekatan yang paling relevan untuk menetapkan lima kabupaten/kota prioritas mitigasi banjir dan tanah longsor di Jawa Tengah.
6. Menghasilkan rekomendasi wilayah prioritas sebagai bahan pertimbangan dalam perencanaan program dan alokasi anggaran mitigasi bencana tahun berikutnya.

**KEPUTUSAN YANG INGIN DIHASILKAN**

Menentukan lima kabupaten/kota di Provinsi Jawa Tengah yang perlu didahulukan dalam program mitigasi banjir dan tanah longsor sebelum penyusunan anggaran tahun berikutnya.

Keputusan dilakukan dengan mempertimbangkan tiga alternatif:
1. Alternatif A: Menetapkan wilayah prioritas berdasarkan jumlah kejadian banjir dan tanah longsor terbanyak.
2. Alternatif B: Menetapkan wilayah prioritas berdasarkan dampak bencana per 100.000 penduduk, dengan mempertimbangkan korban terdampak dan rumah rusak.
3. Alternatif C: Mempertahankan pola alokasi penanganan yang berjalan saat ini secara merata.

**SUMBER DATA**
- Data kejadian banjir dan tanah longsor Jawa Tengah (2022–2026): [Portal Data Bencana BNPB](https://gis.bnpb.go.id/databencana/tabel/pencarian.php) (tersimpan di `data/bnpb_jateng_banjir_longsor.csv`, diambil melalui `scripts/fetch_bnpb.py`).
- Data jumlah penduduk 35 kabupaten/kota Jawa Tengah (2025): `data/penduduk_jateng_bps.csv` (berdasarkan Kepmendagri No. 300.2.2-2138 Tahun 2025 dengan kode wilayah BPS 4 digit).
- Data banjir jawa tengah tahun 2022: https://data.jatengprov.go.id/datastore/dump/22b527c1-2d29-4dae-8a3e-5183d433cce7?bom=True
- Data banjir jawa tengah tahun 2023: https://data.jatengprov.go.id/datastore/dump/377cd917-ba20-4eb5-87f0-fbc277d491da?bom=True

## CARA MENJALANKAN DASHBOARD & SCRIPT

1. Instal seluruh dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan dashboard Streamlit (berjalan luring menggunakan CSV di folder `data/`):
   ```bash
   streamlit run dashboard/app.py
   ```
3. *(Opsional)* Perbarui data langsung dari situs BNPB:
   ```bash
   python scripts/fetch_bnpb.py
   ```

## STRUKTUR PROYEK TERKAIT IMPLEMENTASI
- `scripts/fetch_bnpb.py` — Script pengambilan dan pembersihan data kejadian banjir & tanah longsor Jawa Tengah dari situs BNPB.
- `data/bnpb_jateng_banjir_longsor.csv` — Dataset kejadian BNPB Jawa Tengah periode 2022–2026.
- `data/penduduk_jateng_bps.csv` — Data penduduk 35 kabupaten/kota Jawa Tengah beserta kode wilayah BPS (`id_kabupaten`).
- `dashboard/app.py` — Dashboard interaktif Streamlit untuk membandingkan Alternatif A, Alternatif B (termasuk Indeks Komposit Terstandar & uji sensitivitas), Alternatif C (alokasi merata), serta validasi silang dataset Portal Jateng.
- `01-riset/handoff-bnpb.md` — Catatan teknis handoff, kualitas data, dan status verifikasi.
- `01-riset/analisis-prioritas-dan-validasi.md` — Laporan verifikasi anomali 2024, validasi silang dataset Portal Jateng, sensitivitas Alternatif B, evaluasi Alternatif C, dan rekomendasi prioritas.
