"""
Ambil dan bersihkan data kejadian BANJIR Provinsi Jawa Tengah dari
https://gis.bnpb.go.id/databencana/tabel/pencarian.php

Cara kerja halaman (hasil cek di browser):
- Form dikirim via POST ke URL yang sama, field: s_kejadian, tgl_awal, tgl_akhir, submit
- Format tanggal: MM/DD/YYYY
- Server mengembalikan HTML berisi tabel lengkap (DataTables hanya untuk tampilan)
- Tidak ada filter provinsi, jadi Jawa Tengah difilter setelah data diambil

pip install requests beautifulsoup4 pandas
"""
from datetime import date
import json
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
DEDUP_KEYS = ["kode_identitas", "id_kabupaten", "tanggal", "kejadian", *ANGKA]
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "data" / "bnpb_jateng_banjir.csv"
DEFAULT_META_OUTPUT = DEFAULT_OUTPUT.with_name("bnpb_metadata.json")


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


def bersihkan_banjir(df: pd.DataFrame) -> pd.DataFrame:
    """Normalisasi kolom, filter khusus BANJIR Jawa Tengah, dan hapus duplikat pasti.

    Aturan deduplikasi:
    1. Hapus duplikat baris identik.
    2. Untuk baris dengan `kode_identitas` terisi yang memiliki kombinasi
       (`kode_identitas`, `id_kabupaten`, `tanggal`, `kejadian`, seluruh kolom angka)
       identik, pertahankan baris dengan informasi `lokasi`/`penyebab` paling lengkap.
       Subkejadian pada hari yang sama di lokasi atau dampak berbeda tetap dipertahankan.
    """
    out = df.copy()
    out["kejadian"] = out["kejadian"].astype(str).str.strip().str.upper()
    out["provinsi"] = out["provinsi"].astype(str).str.strip().str.upper()
    out = out[(out["provinsi"] == "JAWA TENGAH") & (out["kejadian"] == "BANJIR")].copy()

    out["tanggal"] = pd.to_datetime(out["tanggal"], errors="coerce")
    out = out.dropna(subset=["tanggal"]).copy()
    out["tanggal"] = out["tanggal"].dt.strftime("%Y-%m-%d")

    for kol in ANGKA:  # sel kosong dianggap 0
        out[kol] = pd.to_numeric(out[kol].replace("", "0"), errors="coerce").fillna(0).astype(int)

    out["kode_identitas"] = out["kode_identitas"].fillna("").astype(str).str.strip()
    out["id_kabupaten"] = out["id_kabupaten"].astype(str).str.strip()
    out["kabupaten"] = out["kabupaten"].astype(str).str.strip().str.upper()
    out["lokasi"] = (
        out["lokasi"]
        .fillna("")
        .astype(str)
        .str.replace(r"\\n|[\r\n]+", ", ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip(" ,")
    )
    out["penyebab"] = (
        out["penyebab"]
        .fillna("")
        .astype(str)
        .str.replace(r"\\n|[\r\n]+", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    drop_cols = [c for c in ["no", "kronologi"] if c in out.columns]
    if drop_cols:
        out = out.drop(columns=drop_cols)

    out = out.drop_duplicates().copy()

    # Urutkan agar baris dengan lokasi & penyebab lebih lengkap dipertahankan saat deduplikasi
    out["_kelengkapan"] = out["lokasi"].str.len() + out["penyebab"].str.len()
    out = out.sort_values(by="_kelengkapan", ascending=False)

    has_id = out["kode_identitas"] != ""
    dedup_with_id = out[has_id].drop_duplicates(subset=DEDUP_KEYS, keep="first")
    dedup_no_id = out[~has_id]

    cleaned = pd.concat([dedup_with_id, dedup_no_id], ignore_index=True)
    cleaned = (
        cleaned.drop(columns=["_kelengkapan"])
        .sort_values(by=["tanggal", "id_kabupaten", "kode_identitas"], ascending=[False, True, True])
        .reset_index(drop=True)
    )
    return cleaned


def _ambil_mentah_jateng(
    tahun_awal: int = 2022,
    tahun_akhir: int | None = None,
    jeda: float = 2.0,
) -> pd.DataFrame:
    """Ambil baris mentah kejadian BANJIR Provinsi Jawa Tengah per tahun."""
    akhir = date.today().year if tahun_akhir is None else tahun_akhir
    frames = []
    for th in range(tahun_awal, akhir + 1):  # per tahun biar respons tidak terlalu besar
        df_tahun = ambil("BANJIR", date(th, 1, 1), date(th, 12, 31))
        jateng = df_tahun[df_tahun["provinsi"].str.upper().str.strip() == "JAWA TENGAH"].copy()
        frames.append(jateng)
        print(f"BANJIR {th}: {len(jateng)} baris mentah di Jateng")
        time.sleep(jeda)  # sopan ke server

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=KOLOM)


def ambil_jateng(
    tahun_awal: int = 2022,
    tahun_akhir: int | None = None,
    jeda: float = 2.0,
) -> pd.DataFrame:
    """Ambil dan bersihkan data BANJIR khusus Provinsi Jawa Tengah."""
    raw = _ambil_mentah_jateng(tahun_awal=tahun_awal, tahun_akhir=tahun_akhir, jeda=jeda)
    return bersihkan_banjir(raw)


def simpan_jateng(
    output_path: Path = DEFAULT_OUTPUT,
    tahun_awal: int = 2022,
    tahun_akhir: int | None = None,
) -> pd.DataFrame:
    """Ambil data terbaru, simpan CSV bersih, dan perbarui metadata penarikan."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    raw = _ambil_mentah_jateng(tahun_awal=tahun_awal, tahun_akhir=tahun_akhir)
    df = bersihkan_banjir(raw)
    df.to_csv(output_path, index=False)

    meta_path = output_path.with_name("bnpb_metadata.json")
    dates = sorted(d for d in df["tanggal"].astype(str).tolist() if d)
    metadata = {
        "pulled_at": date.today().isoformat(),
        "raw_rows": int(len(raw)),
        "clean_rows": int(len(df)),
        "duplicates_removed": max(int(len(raw)) - int(len(df)), 0),
        "min_date": dates[0] if dates else None,
        "max_date": dates[-1] if dates else None,
    }
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return df


if __name__ == "__main__":
    hasil = simpan_jateng()
    print(f"Tersimpan {len(hasil)} baris banjir bersih ke {DEFAULT_OUTPUT}")
    print(hasil.groupby(pd.to_datetime(hasil["tanggal"]).dt.year).size())
