"""
Ambil data kejadian banjir & tanah longsor Jawa Tengah dari
https://gis.bnpb.go.id/databencana/tabel/pencarian.php

Cara kerja halaman (hasil cek di browser):
- Form dikirim via POST ke URL yang sama, field: s_kejadian, tgl_awal, tgl_akhir, submit
- Format tanggal: MM/DD/YYYY
- Server mengembalikan HTML berisi tabel lengkap (DataTables hanya untuk tampilan)
- Tidak ada filter provinsi, jadi Jawa Tengah difilter setelah data diambil

pip install requests beautifulsoup4 pandas
"""
from datetime import date
from pathlib import Path
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

URL = "https://gis.bnpb.go.id/databencana/tabel/pencarian.php"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}
KOLOM = [
    "no", "kode_identitas", "id_kabupaten", "tanggal", "kejadian", "lokasi",
    "kabupaten", "provinsi", "kronologi", "penyebab", "meninggal", "hilang",
    "terluka", "rumah_rusak", "rumah_terendam", "fasum_rusak",
]
ANGKA = ["meninggal", "hilang", "terluka", "rumah_rusak", "rumah_terendam", "fasum_rusak"]
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "data" / "bnpb_jateng_banjir_longsor.csv"


def ambil(kejadian: str, awal: date, akhir: date) -> pd.DataFrame:
    """Kirim permintaan POST ke tabel pencarian BNPB untuk rentang tanggal tertentu."""
    data = {
        "s_kejadian": kejadian,
        "tgl_awal": awal.strftime("%m/%d/%Y"),
        "tgl_akhir": akhir.strftime("%m/%d/%Y"),
        "submit": "Cari",
    }
    resp = requests.post(URL, data=data, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    rows = [
        [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        for tr in soup.select("table tbody tr")
    ]
    rows = [r for r in rows if len(r) == len(KOLOM)]
    return pd.DataFrame(rows, columns=KOLOM)


def ambil_jateng(tahun_awal: int = 2022, tahun_akhir: int = 2026, jeda: float = 2.0) -> pd.DataFrame:
    """Ambil dan bersihkan data BANJIR dan TANAH LONGSOR khusus Provinsi Jawa Tengah."""
    frames = []
    for kejadian in ["BANJIR", "TANAH LONGSOR"]:
        for th in range(tahun_awal, tahun_akhir + 1):  # per tahun biar respons tidak terlalu besar
            df_tahun = ambil(kejadian, date(th, 1, 1), date(th, 12, 31))
            jateng = df_tahun[df_tahun["provinsi"].str.upper().str.strip() == "JAWA TENGAH"].copy()
            frames.append(jateng)
            print(f"{kejadian} {th}: {len(jateng)} kejadian di Jateng")
            time.sleep(jeda)  # sopan ke server

    df = pd.concat(frames, ignore_index=True)
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    for kol in ANGKA:  # sel kosong dianggap 0
        df[kol] = pd.to_numeric(df[kol].replace("", "0"), errors="coerce").fillna(0).astype(int)

    df["id_kabupaten"] = df["id_kabupaten"].astype(str).str.strip()
    df["kabupaten"] = df["kabupaten"].astype(str).str.strip().str.upper()
    df["provinsi"] = df["provinsi"].astype(str).str.strip().str.upper()
    df["lokasi"] = (
        df["lokasi"]
        .astype(str)
        .str.replace(r"\\n|[\r\n]+", ", ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip(" ,")
    )
    return df.drop(columns=["no", "kronologi"])


def simpan_jateng(output_path: Path = DEFAULT_OUTPUT, tahun_awal: int = 2022, tahun_akhir: int = 2026) -> pd.DataFrame:
    """Ambil data terbaru dan simpan ke berkas CSV."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = ambil_jateng(tahun_awal=tahun_awal, tahun_akhir=tahun_akhir)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    hasil = simpan_jateng()
    print(f"Tersimpan {len(hasil)} baris ke {DEFAULT_OUTPUT}")
    print(hasil.groupby(["kejadian", hasil["tanggal"].dt.year]).size())
