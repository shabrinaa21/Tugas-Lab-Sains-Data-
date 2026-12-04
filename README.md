## Penentuan Prioritas Wilayah Mitigasi Banjir di Jawa Tengah Berbasis Data Kejadian dan Dampak per Penduduk (2022–2026)

## Anggota Kelompok 7
1. Shabrina Aisyah Aulia (12010223140010)
2. Nisazka Syaula Hapsari (12010223140013)
3. Fitra Dya Bela Ivanto (12010223140064)

## DESKRIPSI PROYEK
Proyek ini merupakan analisis berbasis data yang berfokus pada penentuan wilayah prioritas mitigasi **banjir** di Provinsi Jawa Tengah. Ruang lingkup difokuskan khusus pada bencana banjir agar analisis risiko dan rekomendasi penanggulangan (seperti perbaikan drainase, tanggul, pompa banjir/rob, dan normalisasi sungai) lebih ringkas, seragam secara indikator, dan mendalam. Penentuan prioritas dilakukan dengan membandingkan frekuensi kejadian banjir dan besarnya dampak terhadap penduduk pada masing-masing dari 35 kabupaten/kota selama periode 2022–2026.

**Proyek ini membantu menjawab satu pertanyaan utama:**

Kabupaten/kota mana di Jawa Tengah yang sebaiknya didahulukan untuk program mitigasi banjir?

Analisis dilakukan melalui pengolahan dan integrasi data kejadian banjir, korban jiwa (meninggal, hilang, terluka), rumah rusak, rumah terendam, serta jumlah penduduk. Hasil pengolahan digunakan untuk membandingkan wilayah berdasarkan jumlah kejadian banjir dan indikator dampak banjir per 100.000 penduduk sebagai dasar penentuan prioritas mitigasi.

**TUJUAN PROYEK**
1. Mengidentifikasi kabupaten/kota di Jawa Tengah dengan tingkat kejadian banjir tertinggi selama periode 2022–2026.
2. Mengevaluasi tingkat dampak banjir pada setiap wilayah berdasarkan korban jiwa (`meninggal + hilang + terluka`), `rumah_rusak`, dan `rumah_terendam`, dengan mempertimbangkan jumlah penduduk (per 100.000 penduduk).
3. Membandingkan hasil penentuan prioritas wilayah berdasarkan frekuensi kejadian banjir (Alternatif A) dan indikator dampak banjir per 100.000 penduduk (Alternatif B).
4. Mengidentifikasi perbedaan serta irisan wilayah yang masuk dalam lima peringkat teratas pada kedua pendekatan sebagai dasar evaluasi penentuan prioritas.
5. Menentukan pendekatan yang paling relevan (dibandingkan pula dengan alokasi merata / Alternatif C) untuk menetapkan lima kabupaten/kota prioritas mitigasi banjir di Jawa Tengah.
6. Menghasilkan rekomendasi 5 wilayah prioritas mitigasi banjir sebagai bahan pertimbangan dalam perencanaan program dan alokasi anggaran tahun berikutnya.

**KEPUTUSAN YANG INGIN DIHASILKAN**

Menentukan lima kabupaten/kota di Provinsi Jawa Tengah yang perlu didahulukan dalam program mitigasi banjir sebelum penyusunan anggaran tahun berikutnya.

Keputusan dilakukan dengan mempertimbangkan tiga alternatif:
1. **Alternatif A**: Menetapkan wilayah prioritas berdasarkan jumlah kejadian banjir terbanyak.
2. **Alternatif B**: Menetapkan wilayah prioritas berdasarkan dampak banjir per 100.000 penduduk (korban jiwa, rumah rusak, dan rumah terendam — direpresentasikan secara seimbang melalui *Indeks Komposit Terstandar*).
3. **Alternatif C**: Mempertahankan pola alokasi penanganan yang berjalan saat ini secara merata di seluruh 35 kabupaten/kota.

**SUMBER DATA**
- Data kejadian dan dampak banjir Jawa Tengah (data kejadian `2022-01-06` s.d. `2026-10-31`, ditarik `2026-11-29`): [Portal Data Bencana BNPB](https://gis.bnpb.go.id/databencana/tabel/pencarian.php) (tersimpan bersih dan terdeduplikasi di `data/bnpb_jateng_banjir.csv`, diambil melalui `scripts/fetch_bnpb.py`).
- Data jumlah penduduk 35 kabupaten/kota Jawa Tengah (2025): `data/penduduk_jateng_bps.csv` (berdasarkan Kepmendagri No. 300.2.2-2138 Tahun 2025 dengan kode wilayah BPS 4 digit; verifikasi lanjutan ke publikasi primer BPS/Dukcapil tetap dicatat pada audit data).
- Data pembanding banjir Jawa Tengah tahun 2022 (Portal Data Jateng): https://data.jatengprov.go.id/datastore/dump/22b527c1-2d29-4dae-8a3e-5183d433cce7?bom=True (`data/sampel/2022 Data Banjir.csv`)
- Data pembanding banjir Jawa Tengah tahun 2023 (Portal Data Jateng): https://data.jatengprov.go.id/datastore/dump/377cd917-ba20-4eb5-87f0-fbc277d491da?bom=True (`data/sampel/2023 Data Banjir.csv`)
- Data batas wilayah administratif 35 kabupaten/kota Jawa Tengah: `data/jateng_kabkota.geojson` (disaring dari [`AlfianAliM/Indonesia-GeoJSON`](https://github.com/AlfianAliM/Indonesia-GeoJSON) via Laravel Nusa / Peta Nusa v1.0, referensi Kepmendagri No. 300.2.2-2138 Tahun 2025, lisensi MIT).

## CARA MENJALANKAN DASHBOARD & SCRIPT

1. Instal seluruh dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan dashboard Streamlit (berjalan luring menggunakan CSV di folder `data/`):
   ```bash
   streamlit run dashboard/app.py
   ```
3. *(Opsional)* Perbarui data banjir langsung dari situs BNPB:
   ```bash
   python scripts/fetch_bnpb.py
   ```

## STRUKTUR PROYEK TERKAIT IMPLEMENTASI
- `scripts/fetch_bnpb.py` — Script pengambilan, pembersihan, dan deduplikasi data kejadian banjir Jawa Tengah dari situs BNPB.
- `data/bnpb_jateng_banjir.csv` — Dataset bersih 586 kejadian banjir BNPB Jawa Tengah (`2022-01-06` s.d. `2026-10-31`).
- `data/penduduk_jateng_bps.csv` — Data penduduk 35 kabupaten/kota Jawa Tengah beserta kode wilayah BPS (`id_kabupaten`).
- `data/jateng_kabkota.geojson` — Batas wilayah GeoJSON 35 kabupaten/kota Jawa Tengah (kode BPS `3301`–`3376`, berjalan 100% luring).
- `dashboard/app.py` — Dashboard interaktif Streamlit berisi Peta Koroplet Jawa Tengah & Kartu Profil Wilayah, perbandingan Alternatif A vs B (Indeks Komposit Terstandar & uji sensitivitas), evaluasi Alternatif C, tren & validasi silang Portal Jateng, serta tab Asal & Mutu Data.
- `01-riset/handoff-bnpb.md` — Catatan teknis pengambilan data, aturan deduplikasi, dan mutu data banjir.
- `01-riset/analisis-prioritas-dan-validasi.md` — Laporan analisis prioritas banjir (Alternatif A vs B vs C), uji sensitivitas definisi & periode, validasi silang Portal Jateng, dan rekomendasi 5 kabupaten/kota prioritas.
- `01-riset/audit-proyek.md` — Catatan audit proyek sebelum pemfokusan ulang ke bencana banjir.
