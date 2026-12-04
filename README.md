# Penentuan Prioritas Wilayah Mitigasi Banjir di Jawa Tengah Berbasis Data Kejadian dan Dampak per Penduduk (2022–2026)

## Anggota Kelompok 7
1. Shabrina Aisyah Aulia (12010223140010)
2. Nisazka Syaula Hapsari (12010223140013)
3. Fitra Dya Bela Ivanto (12010223140064)

## Deskripsi Proyek
Proyek ini menganalisis penentuan wilayah prioritas mitigasi **banjir** di Provinsi Jawa Tengah. Ruang lingkup dibatasi khusus pada bencana banjir agar analisis risiko dan rekomendasi penanggulangan (seperti perbaikan drainase, tanggul, pompa banjir atau rob, dan normalisasi sungai) lebih ringkas, seragam secara indikator, dan mendalam. Penentuan prioritas membandingkan frekuensi kejadian banjir dengan besarnya dampak terhadap penduduk pada 35 kabupaten/kota sepanjang 2022 sampai 2026.

**Pertanyaan utama:** Kabupaten/kota mana di Jawa Tengah yang sebaiknya didahulukan untuk program mitigasi banjir?

Proyek ini mengolah dan menggabungkan data kejadian banjir, korban jiwa (meninggal, hilang, terluka), rumah rusak, rumah terendam, serta jumlah penduduk. Hasil pengolahan membandingkan wilayah menurut jumlah kejadian banjir dan dampak banjir per 100.000 penduduk sebagai dasar penetapan prioritas mitigasi.

## Tujuan Proyek
1. Mengidentifikasi kabupaten/kota di Jawa Tengah dengan jumlah kejadian banjir tertinggi selama periode 2022 sampai 2026.
2. Mengevaluasi tingkat dampak banjir pada setiap wilayah berdasarkan korban jiwa (`meninggal + hilang + terluka`), `rumah_rusak`, dan `rumah_terendam` dengan memperhitungkan jumlah penduduk (per 100.000 penduduk).
3. Membandingkan hasil penentuan prioritas wilayah berdasarkan frekuensi kejadian banjir (Alternatif A) dan dampak banjir per 100.000 penduduk (Alternatif B).
4. Mengidentifikasi perbedaan serta irisan wilayah yang masuk dalam 5 peringkat teratas pada kedua pendekatan sebagai dasar evaluasi prioritas.
5. Menentukan pendekatan yang paling relevan, termasuk pembandingannya dengan alokasi merata (Alternatif C), untuk menetapkan 5 kabupaten/kota prioritas mitigasi banjir di Jawa Tengah.
6. Menghasilkan rekomendasi 5 wilayah prioritas mitigasi banjir sebagai bahan pertimbangan perencanaan program dan alokasi anggaran tahun berikutnya.

## Keputusan yang Ingin Dihasilkan
Menentukan 5 kabupaten/kota di Provinsi Jawa Tengah yang perlu didahulukan dalam program mitigasi banjir sebelum penyusunan anggaran tahun berikutnya.

Keputusan membandingkan tiga alternatif:
1. **Alternatif A (Frekuensi Kejadian)**: menetapkan wilayah prioritas berdasarkan jumlah kejadian banjir terbanyak.
2. **Alternatif B (Dampak per 100.000 Penduduk)**: menetapkan wilayah prioritas berdasarkan dampak banjir per 100.000 penduduk (korban jiwa, rumah rusak, dan rumah terendam yang direpresentasikan secara seimbang melalui *Indeks Komposit Terstandar*).
3. **Alternatif C (Alokasi Merata)**: mempertahankan pola alokasi penanganan saat ini secara merata di seluruh 35 kabupaten/kota.

## Sumber Data
- Data kejadian dan dampak banjir Jawa Tengah (kejadian `2022-01-06` s.d. `2026-10-31`, ditarik `2026-11-29`): [Portal Data Bencana BNPB](https://gis.bnpb.go.id/databencana/tabel/pencarian.php), tersimpan bersih dan bebas duplikat di `data/bnpb_jateng_banjir.csv` serta diambil melalui `scripts/fetch_bnpb.py`.
- Data jumlah penduduk 35 kabupaten/kota Jawa Tengah (2025): `data/penduduk_jateng_bps.csv`, berdasarkan Kepmendagri No. 300.2.2-2138 Tahun 2025 dengan kode wilayah BPS 4 digit. Verifikasi lanjutan ke publikasi primer BPS atau Dukcapil tetap dicatat pada audit data.
- Data pembanding banjir Jawa Tengah tahun 2022 (Portal Data Jateng): https://data.jatengprov.go.id/datastore/dump/22b527c1-2d29-4dae-8a3e-5183d433cce7?bom=True (`data/sampel/2022 Data Banjir.csv`).
- Data pembanding banjir Jawa Tengah tahun 2023 (Portal Data Jateng): https://data.jatengprov.go.id/datastore/dump/377cd917-ba20-4eb5-87f0-fbc277d491da?bom=True (`data/sampel/2023 Data Banjir.csv`).
- Data batas wilayah administratif 35 kabupaten/kota Jawa Tengah: `data/jateng_kabkota.geojson`, disaring dari [`AlfianAliM/Indonesia-GeoJSON`](https://github.com/AlfianAliM/Indonesia-GeoJSON) melalui Laravel Nusa / Peta Nusa v1.0, mengacu Kepmendagri No. 300.2.2-2138 Tahun 2025, Lisensi MIT.

## Cara Menjalankan Dasbor dan Skrip

1. Instal seluruh dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan dasbor Streamlit (berjalan luring memakai berkas CSV di folder `data/`):
   ```bash
   streamlit run dashboard/app.py
   ```
3. *(Opsional)* Perbarui data banjir langsung dari situs BNPB:
   ```bash
   python scripts/fetch_bnpb.py
   ```

## Struktur Proyek Terkait Implementasi
- `scripts/fetch_bnpb.py`: skrip pengambilan, pembersihan, dan penghapusan duplikat data kejadian banjir Jawa Tengah dari situs BNPB.
- `data/bnpb_jateng_banjir.csv`: dataset bersih 586 kejadian banjir BNPB Jawa Tengah (`2022-01-06` s.d. `2026-10-31`).
- `data/penduduk_jateng_bps.csv`: data penduduk 35 kabupaten/kota Jawa Tengah beserta kode wilayah BPS (`id_kabupaten`).
- `data/jateng_kabkota.geojson`: batas wilayah GeoJSON 35 kabupaten/kota Jawa Tengah (kode BPS `3301` sampai `3376`, berjalan 100% luring).
- `dashboard/app.py`: dasbor interaktif Streamlit berisi Peta Koroplet Jawa Tengah dan Kartu Profil Wilayah, perbandingan Alternatif A vs B (Indeks Komposit Terstandar dan uji sensitivitas), evaluasi Alternatif C, tren dan validasi silang Portal Data Jateng, serta tab Asal dan Mutu Data.
- `01-riset/handoff-bnpb.md`: catatan teknis pengambilan data, aturan deduplikasi, dan mutu data banjir.
- `01-riset/analisis-prioritas-dan-validasi.md`: laporan analisis prioritas banjir (Alternatif A, B, dan C), uji sensitivitas definisi dan periode, validasi silang Portal Data Jateng, serta rekomendasi 5 kabupaten/kota prioritas.
- `01-riset/audit-proyek.md`: catatan audit proyek sebelum pemfokusan ulang ke bencana banjir.
