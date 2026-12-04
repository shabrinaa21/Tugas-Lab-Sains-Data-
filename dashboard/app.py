"""
Dashboard Prioritas Wilayah Mitigasi Banjir di Jawa Tengah (2022–2026).

Design system light editorial modern dipadukan dengan peta koroplet bergaya
Datawrapper (palet hangat terkalibrasi, label kota langsung di peta, highlight
batas wilayah terpilih, serta hover naratif). Berjalan 100% luring dari berkas
lokal di folder `data/`.
"""
from __future__ import annotations

from datetime import date, datetime
import json
from pathlib import Path
import sys
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir.csv"
DATA_META_PATH = ROOT_DIR / "data" / "bnpb_metadata.json"
FALLBACK_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir_longsor.csv"
DATA_PENDUDUK_PATH = ROOT_DIR / "data" / "penduduk_jateng_bps.csv"
DATA_GEOJSON_PATH = ROOT_DIR / "data" / "jateng_kabkota.geojson"
DATA_SAMPEL_DIR = ROOT_DIR / "data" / "sampel"

FALLBACK_PULL_DATE = "2026-11-29"

BULAN_SINGKAT = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}
BULAN_PENUH = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}

# Design tokens (warm light editorial + terracotta/teal + Datawrapper rose ramp)
ACCENT_ORANGE = "#d95d24"
ACCENT_TEAL = "#0f766e"
ACCENT_AMBER = "#d97706"
MUTED_STONE = "#6b655d"
SURFACE_LIGHT = "#ffffff"
BORDER_LIGHT = "#e4dfd7"
TEXT_INK = "#1c1917"

DATAWRAPPER_RAMP = ["#fce7d6", "#f4b792", "#e07a5f", "#b83b56", "#6b1838"]

STATUS_DUAL = "Frekuensi & Dampak"
STATUS_IMPACT = "Hanya Dampak/100 ribu"
STATUS_FREQ = "Hanya Frekuensi"
STATUS_OTHER = "Di luar Top-N"

PRIORITY_STATUS_COLORS = {
    STATUS_DUAL: ACCENT_ORANGE,
    STATUS_IMPACT: ACCENT_TEAL,
    STATUS_FREQ: ACCENT_AMBER,
    STATUS_OTHER: "#e5e1d8",
}

# Titik label kota/wilayah utama Jawa Tengah termasuk Kepulauan Karimunjawa (Kab. Jepara)
MAP_CITY_LABELS = [
    ("3329", "Brebes", 108.95, -7.02, "middle right"),
    ("3375", "Pekalongan", 109.6733, -6.86, "top center"),
    ("3374", "Semarang", 110.3866, -6.95, "top left"),
    ("3319", "Kudus", 110.8546, -6.7856, "top left"),
    ("3318", "Pati", 111.08, -6.76, "top right"),
    ("3315", "Grobogan", 110.8366, -7.1184, "bottom center"),
    ("3316", "Blora", 111.4131, -7.1094, "middle left"),
    ("3301", "Cilacap", 108.9071, -7.4826, "middle right"),
    ("3305", "Kebumen", 109.5839, -7.6281, "top center"),
    ("3371", "Magelang", 110.2169, -7.4713, "top center"),
    ("3372", "Surakarta", 110.8183, -7.5558, "top center"),
    ("3312", "Wonogiri", 111.0314, -7.9038, "top center"),
    ("3320", "Karimunjawa (Jepara)", 110.45, -5.82, "top center"),
]

NUMERIC_COLS = [
    "meninggal",
    "hilang",
    "terluka",
    "rumah_rusak",
    "rumah_terendam",
    "fasum_rusak",
]

COMPOSITE_OPTION = "Indeks Komposit Terstandar"

IMPACT_OPTIONS = {
    COMPOSITE_OPTION: (
        "Rata-rata skala 0 sampai 100 (x / max × 100) dari korban jiwa, rumah rusak, "
        "dan rumah terendam per 100.000 penduduk."
    ),
    "Total Dampak (Korban + Rumah)": (
        "Penjumlahan langsung (meninggal + hilang + terluka + rumah rusak + rumah terendam) per 100.000 penduduk."
    ),
    "Korban Jiwa + Rumah Rusak": (
        "Penjumlahan (meninggal + hilang + terluka + rumah rusak) per 100.000 penduduk."
    ),
    "Rumah Rusak + Terendam": (
        "Penjumlahan (rumah rusak + rumah terendam) per 100.000 penduduk."
    ),
    "Rumah Rusak Saja": "Jumlah rumah rusak per 100.000 penduduk.",
    "Korban Jiwa Saja": "Jumlah korban jiwa (meninggal + hilang + terluka) per 100.000 penduduk.",
}


def inject_design_system() -> None:
    """Terapkan tipografi editorial serif + sans dan detail styling light editorial."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Inter:wght@400;500;600;700&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            /* Header transparan & ruang atas aman agar judul tidak tertutup saat sidebar collapsed */
            header[data-testid="stHeader"] {
                background: transparent !important;
                pointer-events: none;
            }
            header[data-testid="stHeader"] * {
                pointer-events: auto;
            }

            /* Tombol toggle sidebar (collapse & expand) selalu terlihat jelas sebelum hover */
            [data-testid="stSidebarCollapseButton"],
            [data-testid="stSidebarCollapseButton"] button,
            [data-testid="stExpandSidebarButton"],
            [data-testid="collapsedControl"] button {
                opacity: 1 !important;
                visibility: visible !important;
            }
            [data-testid="stSidebarCollapseButton"] button,
            [data-testid="stExpandSidebarButton"],
            [data-testid="collapsedControl"] button {
                background-color: #ffffff !important;
                border: 1px solid #d6d1c8 !important;
                border-radius: 8px !important;
                color: #1c1917 !important;
                box-shadow: 0 1px 2px rgba(28, 25, 23, 0.06) !important;
            }
            [data-testid="stSidebarCollapseButton"] button:hover,
            [data-testid="stExpandSidebarButton"]:hover,
            [data-testid="collapsedControl"] button:hover {
                border-color: #d95d24 !important;
                color: #d95d24 !important;
            }

            .block-container {
                padding-top: 3.4rem !important;
                padding-bottom: 2.2rem !important;
                padding-left: 2rem !important;
                padding-right: 2rem !important;
                max-width: 1480px;
            }

            /* Editorial serif hero title */
            .hero-title {
                font-family: 'Newsreader', Georgia, serif !important;
                font-size: 2.05rem !important;
                font-weight: 600 !important;
                letter-spacing: -0.02em;
                color: #1c1917;
                margin: 0 0 0.2rem 0;
                line-height: 1.18;
            }
            .hero-subtitle {
                font-size: 0.88rem;
                color: #6b655d;
                margin: 0 0 0.85rem 0;
            }

            /* Bordered card polish */
            div[data-testid="stVerticalBlockBorderWrapper"] {
                background-color: #ffffff;
                border: 1px solid #e4dfd7 !important;
                border-radius: 12px !important;
                box-shadow: 0 1px 2px rgba(28, 25, 23, 0.03);
            }

            /* KPI metric cards */
            div[data-testid="stMetric"] {
                background-color: #ffffff;
                border-color: #e4dfd7 !important;
                border-radius: 12px !important;
                padding: 0.72rem 0.85rem !important;
                box-shadow: 0 1px 2px rgba(28, 25, 23, 0.03);
            }
            div[data-testid="stMetricValue"] {
                font-variant-numeric: tabular-nums;
                letter-spacing: -0.02em;
                color: #1c1917 !important;
            }
            div[data-testid="stMetricLabel"] p {
                font-size: 0.78rem !important;
                color: #57534e !important;
                font-weight: 500 !important;
            }
            div[data-testid="stMetricDelta"] {
                background-color: #f2efe9;
                padding: 2px 7px;
                border-radius: 999px;
                width: fit-content;
                font-size: 0.72rem !important;
                color: #57534e !important;
            }

            /* Card section titles */
            .card-title {
                font-size: 1.02rem;
                font-weight: 600;
                color: #1c1917;
                margin: 0;
                line-height: 1.25;
            }
            .card-subtitle {
                font-size: 0.79rem;
                color: #6b655d;
                margin: 0.15rem 0 0.5rem 0;
            }

            /* Editorial brief bullets */
            .brief-list {
                display: flex;
                flex-direction: column;
                gap: 0.65rem;
                margin: 0.65rem 0 0.85rem 0;
            }
            .brief-item {
                display: flex;
                gap: 0.55rem;
                align-items: flex-start;
                font-size: 0.84rem;
                line-height: 1.45;
                color: #44403c;
            }
            .brief-dot {
                width: 7px;
                height: 7px;
                border-radius: 999px;
                margin-top: 0.42rem;
                flex-shrink: 0;
            }
            .brief-item strong {
                color: #1c1917;
                font-weight: 600;
            }

            /* Compact 2x2 stat grid inside profile card */
            .stat-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 0.5rem;
                margin: 0.55rem 0 0.75rem 0;
            }
            .stat-box {
                background: #faf8f5;
                border: 1px solid #e4dfd7;
                border-radius: 8px;
                padding: 0.55rem 0.7rem;
            }
            .stat-label {
                font-size: 0.72rem;
                color: #6b655d;
                margin-bottom: 0.15rem;
            }
            .stat-val {
                font-size: 1.08rem;
                font-weight: 600;
                color: #1c1917;
                font-variant-numeric: tabular-nums;
            }

            /* Component progress bars */
            .comp-row {
                margin-bottom: 0.45rem;
            }
            .comp-head {
                display: flex;
                justify-content: space-between;
                font-size: 0.76rem;
                color: #44403c;
                margin-bottom: 0.18rem;
                font-variant-numeric: tabular-nums;
            }
            .comp-track {
                width: 100%;
                height: 6px;
                background: #ebe6de;
                border-radius: 999px;
                overflow: hidden;
            }
            .comp-fill {
                height: 100%;
                border-radius: 999px;
            }

            /* Top 5 priority strip cards */
            .top5-grid {
                display: grid;
                grid-template-columns: repeat(5, minmax(0, 1fr));
                gap: 0.65rem;
                margin-top: 0.35rem;
            }
            @media (max-width: 1000px) {
                .top5-grid {
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                }
            }
            .top5-card {
                background: #faf8f5;
                border: 1px solid #e4dfd7;
                border-radius: 10px;
                padding: 0.7rem 0.8rem;
            }
            .top5-card.irisan {
                background: #fff7f2;
                border-color: rgba(217, 93, 36, 0.5);
            }
            .top5-rank {
                font-size: 0.7rem;
                font-weight: 600;
                color: #6b655d;
                text-transform: uppercase;
                letter-spacing: 0.06em;
            }
            .top5-name {
                font-size: 0.9rem;
                font-weight: 600;
                color: #1c1917;
                margin: 0.15rem 0 0.2rem 0;
            }
            .top5-meta {
                font-size: 0.75rem;
                color: #57534e;
                font-variant-numeric: tabular-nums;
            }
            .top5-pill {
                display: inline-block;
                margin-top: 0.35rem;
                font-size: 0.67rem;
                font-weight: 600;
                padding: 2px 7px;
                border-radius: 999px;
            }

            /* Tabs refinement — desktop editorial + sticky bar */
            div[data-testid="stTabs"] [role="tablist"] {
                position: sticky !important;
                top: 0;
                z-index: 95;
                background: rgba(247, 245, 242, 0.95) !important;
                backdrop-filter: blur(8px);
                -webkit-backdrop-filter: blur(8px);
                padding-top: 0.35rem;
                padding-bottom: 0.1rem;
                border-bottom: 1px solid #e4dfd7;
                gap: 1.15rem;
            }
            div[data-testid="stTab"] {
                font-size: 0.86rem !important;
                font-weight: 500 !important;
                padding-top: 0.45rem !important;
                padding-bottom: 0.45rem !important;
                white-space: nowrap;
                flex-shrink: 0;
            }
            div[data-testid="stTab"][aria-selected="true"] p {
                color: #d95d24 !important;
                font-weight: 600 !important;
            }

            /* Mobile UX: 2x2 scorecard grid + sticky underline tab bar visible above the fold */
            @media (max-width: 768px) {
                header[data-testid="stHeader"] {
                    height: 3.1rem !important;
                    background: rgba(247, 245, 242, 0.96) !important;
                    backdrop-filter: blur(8px);
                    -webkit-backdrop-filter: blur(8px);
                    border-bottom: 1px solid #e4dfd7;
                }

                .block-container {
                    padding-top: 3.6rem !important;
                    padding-left: 0.9rem !important;
                    padding-right: 0.9rem !important;
                    padding-bottom: 1.5rem !important;
                }

                .hero-title {
                    font-size: 1.48rem !important;
                    line-height: 1.16;
                    margin-bottom: 0.2rem;
                }
                .hero-subtitle {
                    font-size: 0.78rem;
                    line-height: 1.38;
                    margin-bottom: 0.45rem;
                }

                /* 2x2 compact KPI scorecard grid so tabs & map appear above the fold */
                div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) {
                    display: grid !important;
                    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
                    gap: 0.5rem !important;
                }
                div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div[data-testid="stColumn"] {
                    width: 100% !important;
                    min-width: 0 !important;
                    flex: unset !important;
                }
                div[data-testid="stMetric"] {
                    padding: 0.55rem 0.68rem !important;
                    border-radius: 10px !important;
                }
                div[data-testid="stMetricValue"] {
                    font-size: 1.3rem !important;
                    line-height: 1.15 !important;
                }
                div[data-testid="stMetricLabel"] p {
                    font-size: 0.72rem !important;
                }
                div[data-testid="stMetricDelta"] {
                    font-size: 0.66rem !important;
                    padding: 1px 6px;
                }
                /* Hide decorative sparkline inside KPI cards on narrow phones to save vertical height */
                div[data-testid="stMetric"] > div:has([aria-label="Vega visualization"]),
                div[data-testid="stMetric"] [aria-label="Vega visualization"] {
                    display: none !important;
                }

                /* Sticky underline tab bar docked right below the slim mobile header */
                div[data-testid="stTabs"] [role="tablist"] {
                    top: 3.05rem !important;
                    margin-left: -0.9rem !important;
                    margin-right: -0.9rem !important;
                    padding: 0.25rem 0.9rem 0 0.9rem !important;
                    gap: 1.25rem !important;
                    background: rgba(247, 245, 242, 0.97) !important;
                    border-bottom: 1px solid #dfd9cf !important;
                    box-shadow: 0 3px 10px rgba(28, 25, 23, 0.05);
                    scrollbar-width: none;
                }
                div[data-testid="stTabs"] [role="tablist"]::-webkit-scrollbar {
                    display: none;
                }
                div[data-testid="stTab"] {
                    padding: 0.72rem 0.2rem 0.75rem 0.2rem !important;
                    min-height: 46px !important;
                }
                div[data-testid="stTab"] p {
                    font-size: 0.98rem !important;
                    line-height: 1.3 !important;
                    margin: 0 !important;
                }
                div[data-testid="stTab"] .react-aria-SelectionIndicator {
                    height: 3px !important;
                }
            }

            /* Hide deploy button & footer clutter */
            [data-testid="stDeployButton"] { display: none; }
            footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_editorial_plotly_theme(fig: go.Figure) -> go.Figure:
    """Terapkan tema Plotly light editorial seragam."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=TEXT_INK, size=12),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="#d6d1c8",
            font=dict(family="Inter, sans-serif", size=12, color=TEXT_INK),
        ),
        xaxis=dict(
            gridcolor="#ebe6de",
            zerolinecolor="#e4dfd7",
            tickfont=dict(color=MUTED_STONE),
            title_font=dict(color=MUTED_STONE),
        ),
        yaxis=dict(
            gridcolor="#ebe6de",
            zerolinecolor="#e4dfd7",
            tickfont=dict(color=MUTED_STONE),
            title_font=dict(color=MUTED_STONE),
        ),
        legend=dict(
            font=dict(color="#44403c", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig


def resolve_bnpb_path() -> Path:
    """Kembalikan lokasi berkas CSV banjir BNPB yang tersedia."""
    if DATA_BNPB_PATH.exists():
        return DATA_BNPB_PATH
    return FALLBACK_BNPB_PATH


@st.cache_data
def load_bencana(csv_path: str) -> pd.DataFrame:
    """Muat dan bersihkan data kejadian banjir BNPB dari CSV."""
    df = pd.read_csv(csv_path, dtype={"id_kabupaten": str, "kode_identitas": str})
    df["id_kabupaten"] = df["id_kabupaten"].astype(str).str.strip()
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    df = df.dropna(subset=["tanggal"]).copy()

    df["kejadian"] = df["kejadian"].astype(str).str.strip().str.upper()
    df["provinsi"] = df["provinsi"].astype(str).str.strip().str.upper()
    df = df[(df["provinsi"] == "JAWA TENGAH") & (df["kejadian"] == "BANJIR")].copy()

    df["kabupaten_norm"] = df["kabupaten"].astype(str).str.strip().str.title()
    df["lokasi"] = (
        df["lokasi"]
        .fillna("")
        .astype(str)
        .str.replace(r"\\n|[\r\n]+", ", ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip(" ,")
    )

    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    df["korban_jiwa"] = df["meninggal"] + df["hilang"] + df["terluka"]
    return df


@st.cache_data
def load_penduduk(csv_path: str) -> pd.DataFrame:
    """Muat data jumlah penduduk per kabupaten/kota Jawa Tengah (kode BPS)."""
    df_pop = pd.read_csv(csv_path, dtype={"id_kabupaten": str})
    df_pop["id_kabupaten"] = df_pop["id_kabupaten"].astype(str).str.strip()
    df_pop["kabupaten_bps"] = df_pop["kabupaten"].astype(str).str.strip()
    df_pop["jumlah_penduduk"] = pd.to_numeric(
        df_pop["jumlah_penduduk"], errors="coerce"
    ).astype(int)
    return df_pop


@st.cache_data
def load_geojson(geojson_path: str) -> dict[str, Any]:
    """Muat batas wilayah GeoJSON 35 kabupaten/kota Jawa Tengah (kode BPS)."""
    with open(geojson_path, "r", encoding="utf-8") as fp:
        return json.load(fp)


@st.cache_data
def load_jateng_sample(sample_dir: str) -> pd.DataFrame:
    """Muat data pembanding banjir Portal Data Jateng (2022–2023) jika tersedia."""
    frames = []
    for filename in ["2022 Data Banjir.csv", "2023 Data Banjir.csv"]:
        path = Path(sample_dir) / filename
        if path.exists():
            part = pd.read_csv(path)
            part["tahun_data"] = pd.to_numeric(part["tahun_data"], errors="coerce").astype(int)
            part["jumlah_kerusakan"] = (
                pd.to_numeric(part["jumlah_kerusakan"], errors="coerce").fillna(0).astype(int)
            )
            part["nama_kab_kota"] = part["nama_kab_kota"].astype(str).str.strip()
            part["jenis_kerusakan"] = part["jenis_kerusakan"].astype(str).str.strip()
            frames.append(part)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def normalize_jateng_name(name: str) -> str:
    """Samakan format nama wilayah Portal Data Jateng dengan nama BPS."""
    clean = name.strip()
    if clean.lower().startswith("kota "):
        return clean.title()
    return f"Kabupaten {clean.title()}"


def _max_scale(series: pd.Series) -> pd.Series:
    """Skalakan seri numerik secara proporsional terhadap nilai maksimum (0–100)."""
    max_val = float(series.max())
    if max_val <= 0:
        return pd.Series(0.0, index=series.index)
    return series / max_val * 100.0


def fmt_int(value: int | float) -> str:
    """Format bilangan bulat dengan pemisah ribuan titik ala Indonesia."""
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_float(value: float, decimals: int = 2) -> str:
    """Format bilangan desimal ala Indonesia (titik ribuan, koma desimal)."""
    raw = f"{value:,.{decimals}f}"
    return raw.replace(",", "_").replace(".", ",").replace("_", ".")


def format_tanggal_id(d: date) -> str:
    """Format objek tanggal menjadi format Indonesia, mis. 29 November 2026."""
    return f"{d.day} {BULAN_PENUH[d.month]} {d.year}"


def load_bnpb_metadata(bnpb_path: Path, df_raw: pd.DataFrame) -> dict[str, Any]:
    """Baca metadata penarikan BNPB dari JSON lokal, dengan fallback ke waktu modifikasi CSV."""
    meta: dict[str, Any] = {}
    meta_path = bnpb_path.with_name("bnpb_metadata.json")
    if meta_path.exists():
        try:
            parsed = json.loads(meta_path.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                meta = parsed
        except (OSError, ValueError):
            meta = {}

    csv_mtime_date: str | None = None
    try:
        csv_mtime_date = datetime.fromtimestamp(bnpb_path.stat().st_mtime).strftime("%Y-%m-%d")
    except OSError:
        csv_mtime_date = None

    clean_rows = len(df_raw)
    meta_matches_csv = meta.get("clean_rows") == clean_rows
    if meta_matches_csv and isinstance(meta.get("pulled_at"), str) and meta["pulled_at"]:
        pull_date = meta["pulled_at"]
    elif csv_mtime_date:
        pull_date = csv_mtime_date
    else:
        pull_date = FALLBACK_PULL_DATE

    return {
        "pull_date": pull_date,
        "raw_rows": meta.get("raw_rows") if meta_matches_csv else None,
        "duplicates_removed": meta.get("duplicates_removed") if meta_matches_csv else None,
    }


def compute_missing_months_info(df_raw: pd.DataFrame) -> tuple[int, str, str, bool]:
    """Hitung bulan tanpa catatan pada tahun terbaru dalam dataset."""
    max_dt = df_raw["tanggal"].max().date()
    latest_year = max_dt.year
    present_months = set(
        df_raw.loc[df_raw["tanggal"].dt.year == latest_year, "tanggal"].dt.month.unique().tolist()
    )
    missing = [m for m in range(1, max_dt.month + 1) if m not in present_months]
    is_full_year = max_dt.month == 12 and max_dt.day >= 28 and not missing

    if not missing:
        return latest_year, "Tidak ada", "seluruh bulan tercatat", is_full_year

    is_contiguous = len(missing) >= 2 and missing == list(range(missing[0], missing[-1] + 1))
    if is_contiguous:
        short_lbl = f"{BULAN_SINGKAT[missing[0]]}–{BULAN_SINGKAT[missing[-1]]}"
        long_lbl = f"tanpa catatan {BULAN_PENUH[missing[0]]} sampai {BULAN_PENUH[missing[-1]]}"
    else:
        short_lbl = ", ".join(BULAN_SINGKAT[m] for m in missing)
        long_lbl = "tanpa catatan " + ", ".join(BULAN_PENUH[m] for m in missing)

    return latest_year, short_lbl, long_lbl, is_full_year


def compute_impact_columns(agg_df: pd.DataFrame, impact_choice: str) -> pd.DataFrame:
    """Hitung kolom total_dampak, komponen terstandar, dan dampak_per_100k."""
    out = agg_df.copy()
    pop = out["jumlah_penduduk"].replace(0, pd.NA)

    out["korban_per_100k"] = (out["korban_jiwa"] / pop * 100_000).fillna(0.0)
    out["rusak_per_100k"] = (out["rumah_rusak"] / pop * 100_000).fillna(0.0)
    out["terendam_per_100k"] = (out["rumah_terendam"] / pop * 100_000).fillna(0.0)

    out["skor_korban"] = _max_scale(out["korban_per_100k"]).round(2)
    out["skor_rusak"] = _max_scale(out["rusak_per_100k"]).round(2)
    out["skor_terendam"] = _max_scale(out["terendam_per_100k"]).round(2)

    if impact_choice == COMPOSITE_OPTION:
        out["total_dampak"] = out["korban_jiwa"] + out["rumah_rusak"] + out["rumah_terendam"]
        out["dampak_per_100k"] = (
            (out["skor_korban"] + out["skor_rusak"] + out["skor_terendam"]) / 3.0
        ).round(2)
        return out

    additive_map = {
        "Total Dampak (Korban + Rumah)": (
            out["korban_jiwa"] + out["rumah_rusak"] + out["rumah_terendam"]
        ),
        "Korban Jiwa + Rumah Rusak": out["korban_jiwa"] + out["rumah_rusak"],
        "Rumah Rusak + Terendam": out["rumah_rusak"] + out["rumah_terendam"],
        "Rumah Rusak Saja": out["rumah_rusak"],
        "Korban Jiwa Saja": out["korban_jiwa"],
    }
    out["total_dampak"] = additive_map[impact_choice]
    out["dampak_per_100k"] = (out["total_dampak"] / pop * 100_000).fillna(0.0).round(2)
    return out


def aggregate_by_region(
    df_filtered: pd.DataFrame,
    df_pop: pd.DataFrame,
    impact_choice: str,
    selected_kab: list[str] | None = None,
) -> pd.DataFrame:
    """Agregasi data banjir per kabupaten/kota dan gabungkan dengan data penduduk BPS."""
    pop_scope = df_pop.copy()
    if selected_kab:
        pop_scope = pop_scope[pop_scope["kabupaten_bps"].isin(selected_kab)].copy()

    if df_filtered.empty:
        merged = pop_scope.copy()
        for col in [
            "jumlah_kejadian",
            "meninggal",
            "hilang",
            "terluka",
            "korban_jiwa",
            "rumah_rusak",
            "rumah_terendam",
            "fasum_rusak",
        ]:
            merged[col] = 0
    else:
        agg = (
            df_filtered.groupby("id_kabupaten", as_index=False)
            .agg(
                jumlah_kejadian=("kejadian", "size"),
                meninggal=("meninggal", "sum"),
                hilang=("hilang", "sum"),
                terluka=("terluka", "sum"),
                korban_jiwa=("korban_jiwa", "sum"),
                rumah_rusak=("rumah_rusak", "sum"),
                rumah_terendam=("rumah_terendam", "sum"),
                fasum_rusak=("fasum_rusak", "sum"),
            )
        )
        merged = pop_scope.merge(agg, on="id_kabupaten", how="left")
        count_cols = [c for c in agg.columns if c != "id_kabupaten"]
        merged[count_cols] = merged[count_cols].fillna(0).astype(int)

    merged["kejadian_per_100k"] = (
        merged["jumlah_kejadian"] / merged["jumlah_penduduk"] * 100_000
    ).round(2)
    return compute_impact_columns(merged, impact_choice)


def get_top_regions(agg: pd.DataFrame, sort_col: str, top_n: int) -> pd.DataFrame:
    """Ambil Top-N wilayah berdasarkan kolom metrik dan tie-breaker konsisten."""
    return (
        agg.sort_values(
            by=[sort_col, "total_dampak", "kabupaten_bps"],
            ascending=[False, False, True],
        )
        .head(top_n)
        .copy()
    )


def enrich_with_ranks_and_status(agg: pd.DataFrame, top_n: int) -> pd.DataFrame:
    """Tambahkan peringkat Frekuensi Kejadian, peringkat Dampak/100rb, dan status prioritas Top-N."""
    out = agg.copy()
    order_freq = out.sort_values(
        by=["jumlah_kejadian", "total_dampak", "kabupaten_bps"],
        ascending=[False, False, True],
    )["id_kabupaten"].tolist()
    order_impact = out.sort_values(
        by=["dampak_per_100k", "total_dampak", "kabupaten_bps"],
        ascending=[False, False, True],
    )["id_kabupaten"].tolist()

    rank_freq_map = {kid: idx + 1 for idx, kid in enumerate(order_freq)}
    rank_impact_map = {kid: idx + 1 for idx, kid in enumerate(order_impact)}

    out["rank_freq"] = out["id_kabupaten"].map(rank_freq_map)
    out["rank_impact"] = out["id_kabupaten"].map(rank_impact_map)

    set_freq = set(order_freq[:top_n])
    set_impact = set(order_impact[:top_n])

    def _status(kid: str) -> str:
        in_f = kid in set_freq
        in_i = kid in set_impact
        if in_f and in_i:
            return STATUS_DUAL
        if in_i:
            return STATUS_IMPACT
        if in_f:
            return STATUS_FREQ
        return STATUS_OTHER

    out["status_prioritas"] = out["id_kabupaten"].apply(_status)
    return out


def compute_sparkline_series(df_filtered: pd.DataFrame) -> dict[str, list[int]]:
    """Siapkan deret waktu kuartalan untuk sparkline pada 4 kartu KPI atas."""
    work = df_filtered.copy()
    work["kuartal"] = work["tanggal"].dt.to_period("Q")
    all_q = pd.period_range(work["kuartal"].min(), work["kuartal"].max(), freq="Q")
    grouped = (
        work.groupby("kuartal")
        .agg(
            kejadian=("kejadian", "size"),
            rumah_terendam=("rumah_terendam", "sum"),
            rumah_rusak=("rumah_rusak", "sum"),
            korban_jiwa=("korban_jiwa", "sum"),
        )
        .reindex(all_q, fill_value=0)
    )
    return {
        "kejadian": grouped["kejadian"].astype(int).tolist(),
        "rumah_terendam": grouped["rumah_terendam"].astype(int).tolist(),
        "rumah_rusak": grouped["rumah_rusak"].astype(int).tolist(),
        "korban_jiwa": grouped["korban_jiwa"].astype(int).tolist(),
    }


def build_datawrapper_choropleth(
    map_df: pd.DataFrame,
    geojson_data: dict[str, Any],
    metric_col: str,
    layer_kind: str,
    metric_label: str,
    selected_id: str | None,
) -> go.Figure:
    """Bangun peta koroplet bergaya Datawrapper mencakup seluruh Jawa Tengah + Karimunjawa."""
    df_plot = map_df.copy()
    df_plot["hover_html"] = df_plot.apply(
        lambda r: (
            f"<b>{r['kabupaten_bps']}</b><br>"
            f"<span style='color:#57534e'>{r['status_prioritas']} · "
            f"Peringkat #{int(r['rank_impact'])} Dampak/100 ribu · #{int(r['rank_freq'])} Frekuensi</span><br><br>"
            f"<b>{metric_label}:</b> "
            + (
                f"{r['status_prioritas']}"
                if layer_kind == "categorical"
                else (
                    fmt_int(r[metric_col])
                    if metric_col == "jumlah_kejadian"
                    else fmt_float(float(r[metric_col]), 2)
                )
            )
            + "<br>"
            f"Kejadian: <b>{fmt_int(r['jumlah_kejadian'])}</b> · "
            f"Terendam: <b>{fmt_int(r['rumah_terendam'])}</b><br>"
            f"Rumah rusak: <b>{fmt_int(r['rumah_rusak'])}</b> · "
            f"Korban jiwa: <b>{fmt_int(r['korban_jiwa'])}</b>"
        ),
        axis=1,
    )

    if layer_kind == "categorical":
        fig = px.choropleth(
            df_plot,
            geojson=geojson_data,
            locations="id_kabupaten",
            featureidkey="properties.id_kabupaten",
            color="status_prioritas",
            color_discrete_map=PRIORITY_STATUS_COLORS,
            category_orders={
                "status_prioritas": [
                    STATUS_DUAL,
                    STATUS_IMPACT,
                    STATUS_FREQ,
                    STATUS_OTHER,
                ]
            },
            custom_data=["hover_html"],
        )
        fig.update_traces(
            hovertemplate="%{customdata[0]}<extra></extra>",
            marker_line_width=0.85,
            marker_line_color="#ffffff",
            selected=dict(marker=dict(opacity=1.0)),
            unselected=dict(marker=dict(opacity=1.0)),
        )
    else:
        max_v = max(float(df_plot[metric_col].max()), 1e-6)
        min_v = float(df_plot[metric_col].min())
        fig = go.Figure(
            go.Choropleth(
                geojson=geojson_data,
                locations=df_plot["id_kabupaten"],
                featureidkey="properties.id_kabupaten",
                z=df_plot[metric_col],
                zmin=min_v,
                zmax=max_v,
                colorscale=DATAWRAPPER_RAMP,
                marker_line_width=0.75,
                marker_line_color="#ffffff",
                selected=dict(marker=dict(opacity=1.0)),
                unselected=dict(marker=dict(opacity=1.0)),
                customdata=df_plot["hover_html"],
                hovertemplate="%{customdata}<extra></extra>",
                colorbar=dict(
                    orientation="h",
                    x=0.0,
                    xanchor="left",
                    y=-0.04,
                    yanchor="top",
                    len=0.48,
                    thickness=11,
                    outlinewidth=0,
                    tickfont=dict(color=MUTED_STONE, size=11),
                    title=dict(
                        text=metric_label,
                        side="top",
                        font=dict(color="#44403c", size=11),
                    ),
                ),
            )
        )

    # Highlight border gelap tegas pada wilayah terpilih (ala Datawrapper)
    if selected_id and selected_id in set(df_plot["id_kabupaten"]):
        sel_features = [
            feat
            for feat in geojson_data.get("features", [])
            if str(feat.get("properties", {}).get("id_kabupaten", "")) == selected_id
        ]
        if sel_features:
            fig.add_trace(
                go.Choropleth(
                    geojson={"type": "FeatureCollection", "features": sel_features},
                    locations=[selected_id],
                    featureidkey="properties.id_kabupaten",
                    z=[1],
                    colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                    showscale=False,
                    marker_line_width=2.3,
                    marker_line_color="#1c1917",
                    selected=dict(marker=dict(opacity=1.0)),
                    unselected=dict(marker=dict(opacity=1.0)),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

    # Label kota utama + Kepulauan Karimunjawa langsung di atas peta
    fig.add_trace(
        go.Scattergeo(
            lon=[p[2] for p in MAP_CITY_LABELS],
            lat=[p[3] for p in MAP_CITY_LABELS],
            text=[p[1] for p in MAP_CITY_LABELS],
            textposition=[p[4] for p in MAP_CITY_LABELS],
            mode="markers+text",
            marker=dict(
                size=4.5,
                color="#ffffff",
                line=dict(color="#1c1917", width=1.2),
            ),
            textfont=dict(
                family="Inter, sans-serif",
                size=10.5,
                color="#1c1917",
            ),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    fig.update_geos(
        visible=False,
        bgcolor="rgba(0,0,0,0)",
        projection_type="mercator",
        lonaxis_range=[108.42, 111.82],
        lataxis_range=[-8.32, -5.60],
    )
    fig.update_layout(
        height=515,
        margin=dict(l=0, r=0, t=6, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(
            bgcolor="#fafaf9",
            bordercolor="#d6d3d1",
            font=dict(family="Inter, sans-serif", size=12, color="#1c1917"),
        ),
        legend=dict(
            title=dict(text=""),
            orientation="h",
            yanchor="top",
            y=-0.03,
            xanchor="left",
            x=0.0,
            font=dict(color="#44403c", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig


def render_top5_priority_strip(agg_ranked: pd.DataFrame, top_n: int, impact_choice: str) -> None:
    """Tampilkan strip kartu ringkas Top-N prioritas berdasarkan dampak per 100.000 penduduk."""
    is_composite = impact_choice == COMPOSITE_OPTION
    unit_lbl = "Skor" if is_composite else "/100 ribu"
    top_impact = get_top_regions(agg_ranked, "dampak_per_100k", min(top_n, 5))

    cards_html = []
    for idx, (_, r) in enumerate(top_impact.iterrows(), start=1):
        status = str(r["status_prioritas"])
        is_dual = status == STATUS_DUAL
        cls = "top5-card irisan" if is_dual else "top5-card"
        pill_bg = "rgba(217,93,36,0.12)" if is_dual else "rgba(15,118,110,0.11)"
        pill_fg = ACCENT_ORANGE if is_dual else ACCENT_TEAL
        pill_txt = "Frekuensi & Dampak" if is_dual else "Prioritas Dampak/100 ribu"
        cards_html.append(
            f"<div class='{cls}'>"
            f"<div class='top5-rank'>Prioritas #{idx}</div>"
            f"<div class='top5-name'>{r['kabupaten_bps']}</div>"
            f"<div class='top5-meta'>{unit_lbl} <b>{fmt_float(float(r['dampak_per_100k']), 2)}</b> · "
            f"{fmt_int(r['jumlah_kejadian'])} kejadian</div>"
            f"<span class='top5-pill' style='background:{pill_bg};color:{pill_fg}'>{pill_txt}</span>"
            f"</div>"
        )

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Rekomendasi 5 Wilayah Prioritas Mitigasi Banjir</p>"
            f"<p class='card-subtitle'>Diurutkan menurut dampak per 100.000 penduduk ({impact_choice}). "
            "Bingkai oranye menandai wilayah yang juga masuk Top-N frekuensi kejadian banjir.</p>"
            f"<div class='top5-grid'>{''.join(cards_html)}</div>",
            unsafe_allow_html=True,
        )


def render_map_and_profile_tab(
    agg_ranked: pd.DataFrame,
    df_filtered: pd.DataFrame,
    geojson_data: dict[str, Any] | None,
    top_n: int,
    impact_choice: str,
) -> None:
    """Tampilkan Peta Koroplet Jawa Tengah (termasuk Karimunjawa) berdampingan dengan Kartu Profil."""
    is_composite = impact_choice == COMPOSITE_OPTION
    impact_short_label = "Indeks Komposit (0–100)" if is_composite else "Dampak/100 ribu Penduduk"

    map_layers = {
        "Indeks Komposit" if is_composite else "Dampak/100 ribu": (
            "dampak_per_100k",
            "numeric",
            impact_short_label,
        ),
        "Status Prioritas": ("status_prioritas", "categorical", "Status Prioritas"),
        "Frekuensi Kejadian": ("jumlah_kejadian", "numeric", "Jumlah Kejadian Banjir"),
        "Terendam/100 ribu": ("terendam_per_100k", "numeric", "Rumah Terendam/100 ribu"),
        "Korban/100 ribu": ("korban_per_100k", "numeric", "Korban Jiwa/100 ribu"),
    }

    layer_keys = list(map_layers.keys())
    selected_layer = st.segmented_control(
        "Lapisan peta koroplet",
        options=layer_keys,
        default=layer_keys[0],
        selection_mode="single",
        required=True,
        label_visibility="collapsed",
        key="map_layer_control",
    )
    if selected_layer not in map_layers:
        selected_layer = layer_keys[0]

    # Kelola state wilayah terpilih SEBELUM widget selectbox diinstansiasi
    all_region_names = sorted(agg_ranked["kabupaten_bps"].tolist())
    default_region = (
        agg_ranked.sort_values("rank_impact")["kabupaten_bps"].iloc[0]
        if not agg_ranked.empty
        else ""
    )
    pending_kab = st.session_state.pop("_pending_profile_kab", None)
    if pending_kab in all_region_names:
        st.session_state["selected_profile_kab"] = pending_kab
    elif (
        "selected_profile_kab" not in st.session_state
        or st.session_state["selected_profile_kab"] not in all_region_names
    ):
        st.session_state["selected_profile_kab"] = default_region

    active_region_name = st.session_state["selected_profile_kab"]
    active_row = agg_ranked[agg_ranked["kabupaten_bps"] == active_region_name]
    selected_id = str(active_row["id_kabupaten"].iloc[0]) if not active_row.empty else None

    col_map, col_card = st.columns([1.8, 1.0], gap="medium")

    with col_map:
        with st.container(border=True):
            metric_col, layer_kind, metric_label = map_layers[selected_layer]
            st.markdown(
                f"<p class='card-title'>Peta Sebaran Banjir Jawa Tengah: {selected_layer}</p>"
                "<p class='card-subtitle'>Klik kabupaten/kota untuk menyorot batas wilayah dan membuka profil lengkapnya.</p>",
                unsafe_allow_html=True,
            )

            if geojson_data is None:
                st.warning(
                    f"Berkas GeoJSON batas wilayah tidak ditemukan di `{DATA_GEOJSON_PATH}`. "
                    "Pastikan berkas peta tersedia di folder `data/` lalu muat ulang halaman."
                )
            else:
                fig_map = build_datawrapper_choropleth(
                    map_df=agg_ranked,
                    geojson_data=geojson_data,
                    metric_col=metric_col,
                    layer_kind=layer_kind,
                    metric_label=metric_label,
                    selected_id=selected_id,
                )

                event = st.plotly_chart(
                    fig_map,
                    width="stretch",
                    key="peta_koroplet_jateng",
                    on_select="rerun",
                    selection_mode="points",
                    config={"displayModeBar": False},
                )

                if event and isinstance(event, dict):
                    points = event.get("selection", {}).get("points", [])
                    if points:
                        clicked_id = str(points[0].get("location", "")).strip()
                        if clicked_id and clicked_id != st.session_state.get("_last_map_click_id"):
                            st.session_state["_last_map_click_id"] = clicked_id
                            matched = agg_ranked[agg_ranked["id_kabupaten"] == clicked_id]
                            if not matched.empty:
                                clicked_name = str(matched["kabupaten_bps"].iloc[0])
                                if clicked_name != st.session_state.get("selected_profile_kab"):
                                    st.session_state["_pending_profile_kab"] = clicked_name
                                    st.rerun()
                    else:
                        st.session_state["_last_map_click_id"] = None

                st.caption(
                    "Gugusan pulau di utara adalah Kepulauan Karimunjawa (wilayah administratif Kab. Jepara).  \n"
                    "Sumber: BNPB (`gis.bnpb.go.id`), Penduduk 2025 (Kepmendagri/BPS), "
                    "Batas Wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT)."
                )

    with col_card:
        with st.container(border=True):
            st.markdown(
                "<p class='card-title'>Ringkasan & Profil Wilayah</p>"
                "<p class='card-subtitle'>Pilih dari daftar atau klik langsung pada peta.</p>",
                unsafe_allow_html=True,
            )
            chosen_region = st.selectbox(
                "Pilih kabupaten/kota",
                options=all_region_names,
                key="selected_profile_kab",
                label_visibility="collapsed",
            )

            row_sel = agg_ranked[agg_ranked["kabupaten_bps"] == chosen_region]
            if row_sel.empty:
                st.info("Pilih kabupaten/kota untuk melihat kartu profilnya.")
            else:
                r = row_sel.iloc[0]
                n_wil = len(agg_ranked)
                status = str(r["status_prioritas"])

                badge_color_map = {
                    STATUS_DUAL: "orange",
                    STATUS_IMPACT: "blue",
                    STATUS_FREQ: "yellow",
                    STATUS_OTHER: "gray",
                }
                st.badge(
                    f"{status} (Top {top_n})",
                    color=badge_color_map.get(status, "gray"),
                )
                st.caption(
                    f"Kode BPS `{r['id_kabupaten']}` · Penduduk 2025: **{fmt_int(r['jumlah_penduduk'])} jiwa**"
                )

                tot_prov_k = max(int(agg_ranked["jumlah_kejadian"].sum()), 1)
                tot_prov_rt = max(int(agg_ranked["rumah_terendam"].sum()), 1)
                tot_prov_rr = max(int(agg_ranked["rumah_rusak"].sum()), 1)
                sub_reg = df_filtered[df_filtered["id_kabupaten"] == r["id_kabupaten"]].copy()

                peak_line = "Belum ada kejadian tercatat pada rentang filter."
                if not sub_reg.empty:
                    peak = sub_reg.sort_values(
                        by=["rumah_terendam", "rumah_rusak", "korban_jiwa"], ascending=False
                    ).iloc[0]
                    peak_line = (
                        f"Puncak kejadian pada <strong>{peak['tanggal'].strftime('%Y-%m-%d')}</strong>: "
                        f"<strong>{fmt_int(peak['rumah_terendam'])}</strong> rumah terendam, "
                        f"<strong>{fmt_int(peak['rumah_rusak'])}</strong> rumah rusak."
                    )

                st.markdown(
                    "<div class='brief-list'>"
                    f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_ORANGE}'></span>"
                    f"<div>Peringkat <strong>#{int(r['rank_impact'])}/{n_wil}</strong> menurut dampak per 100.000 penduduk "
                    f"(skor <strong>{fmt_float(float(r['dampak_per_100k']), 2)}</strong>) dan "
                    f"<strong>#{int(r['rank_freq'])}/{n_wil}</strong> menurut frekuensi kejadian.</div></div>"
                    f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_TEAL}'></span>"
                    f"<div>Menanggung <strong>{fmt_float(r['rumah_terendam'] / tot_prov_rt * 100, 1)}%</strong> rumah terendam, "
                    f"<strong>{fmt_float(r['rumah_rusak'] / tot_prov_rr * 100, 1)}%</strong> rumah rusak, dan "
                    f"<strong>{fmt_float(r['jumlah_kejadian'] / tot_prov_k * 100, 1)}%</strong> kejadian banjir se-Jawa Tengah.</div></div>"
                    f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_AMBER}'></span>"
                    f"<div>{peak_line}</div></div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

                st.markdown(
                    "<div class='stat-grid'>"
                    f"<div class='stat-box'><div class='stat-label'>Kejadian Banjir</div>"
                    f"<div class='stat-val'>{fmt_int(r['jumlah_kejadian'])}</div></div>"
                    f"<div class='stat-box'><div class='stat-label'>Rumah Terendam</div>"
                    f"<div class='stat-val'>{fmt_int(r['rumah_terendam'])}</div></div>"
                    f"<div class='stat-box'><div class='stat-label'>Rumah Rusak</div>"
                    f"<div class='stat-val'>{fmt_int(r['rumah_rusak'])}</div></div>"
                    f"<div class='stat-box'><div class='stat-label'>Korban Jiwa</div>"
                    f"<div class='stat-val'>{fmt_int(r['korban_jiwa'])}</div></div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

                if is_composite:
                    st.markdown(
                        "<div style='margin-top:0.35rem;margin-bottom:0.55rem;'>"
                        "<div style='font-size:0.75rem;color:#6b655d;margin-bottom:0.35rem;font-weight:500;'>"
                        "Komponen Indeks Komposit (skala 0–100)</div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Korban Jiwa/100 ribu</span><span>{fmt_float(float(r['skor_korban']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_korban']), 100):.1f}%;background:{ACCENT_ORANGE};'></div></div></div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Rumah Rusak/100 ribu</span><span>{fmt_float(float(r['skor_rusak']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_rusak']), 100):.1f}%;background:{ACCENT_AMBER};'></div></div></div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Rumah Terendam/100 ribu</span><span>{fmt_float(float(r['skor_terendam']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_terendam']), 100):.1f}%;background:{ACCENT_TEAL};'></div></div></div>"
                        "</div>",
                        unsafe_allow_html=True,
                    )

                if not sub_reg.empty:
                    all_years = list(
                        range(
                            int(df_filtered["tanggal"].dt.year.min()),
                            int(df_filtered["tanggal"].dt.year.max()) + 1,
                        )
                    )
                    yr_counts = (
                        sub_reg.groupby(sub_reg["tanggal"].dt.year)
                        .size()
                        .reindex(all_years, fill_value=0)
                        .reset_index()
                    )
                    yr_counts.columns = ["Tahun", "Kejadian"]
                    yr_counts["Tahun"] = yr_counts["Tahun"].astype(str)

                    fig_mini = px.bar(
                        yr_counts,
                        x="Tahun",
                        y="Kejadian",
                        text="Kejadian",
                        height=145,
                        color_discrete_sequence=[ACCENT_ORANGE],
                    )
                    apply_editorial_plotly_theme(fig_mini)
                    fig_mini.update_traces(
                        textposition="outside",
                        textfont=dict(color="#44403c", size=10.5),
                        marker_line_width=0,
                    )
                    fig_mini.update_layout(
                        margin=dict(l=0, r=0, t=22, b=0),
                        title=dict(text="Kejadian Banjir per Tahun", font=dict(size=12, color="#57534e")),
                        xaxis=dict(title="", showgrid=False),
                        yaxis=dict(
                            title="",
                            showticklabels=False,
                            showgrid=False,
                            range=[0, max(int(yr_counts["Kejadian"].max()) * 1.32, 1)],
                        ),
                    )
                    st.plotly_chart(fig_mini, width="stretch", config={"displayModeBar": False})

    render_top5_priority_strip(agg_ranked, top_n=top_n, impact_choice=impact_choice)


def render_comparison_section(agg: pd.DataFrame, top_n: int, impact_choice: str) -> None:
    """Tampilkan perbandingan peringkat Top-N berbasis Frekuensi Kejadian vs Dampak per 100rb Penduduk."""
    is_composite = impact_choice == COMPOSITE_OPTION
    impact_metric_label = "Indeks Komposit (0–100)" if is_composite else "Dampak/100 ribu"

    top_freq = get_top_regions(agg, "jumlah_kejadian", top_n)
    top_impact = get_top_regions(agg, "dampak_per_100k", top_n)

    set_freq = set(top_freq["id_kabupaten"])
    set_impact = set(top_impact["id_kabupaten"])
    irisan = set_freq & set_impact

    top_freq["Status"] = top_freq["id_kabupaten"].apply(
        lambda k: STATUS_DUAL if k in irisan else STATUS_FREQ
    )
    top_impact["Status"] = top_impact["id_kabupaten"].apply(
        lambda k: STATUS_DUAL if k in irisan else STATUS_IMPACT
    )

    top_freq.insert(0, "Peringkat", range(1, len(top_freq) + 1))
    top_impact.insert(0, "Peringkat", range(1, len(top_impact) + 1))

    col_f, col_i = st.columns(2, gap="medium")
    with col_f:
        with st.container(border=True):
            st.markdown(
                f"<p class='card-title'>Berbasis Frekuensi (Alt. A): Top {top_n} Kejadian Banjir</p>"
                "<p class='card-subtitle'>Memprioritaskan wilayah yang paling sering dilanda banjir.</p>",
                unsafe_allow_html=True,
            )
            st.dataframe(
                top_freq[
                    [
                        "Peringkat",
                        "kabupaten_bps",
                        "jumlah_kejadian",
                        "kejadian_per_100k",
                        "rumah_terendam",
                        "Status",
                    ]
                ].rename(
                    columns={
                        "kabupaten_bps": "Kabupaten/Kota",
                        "jumlah_kejadian": "Kejadian",
                        "kejadian_per_100k": "Kejadian/100 ribu",
                        "rumah_terendam": "Rumah Terendam",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

    with col_i:
        with st.container(border=True):
            st.markdown(
                f"<p class='card-title'>Berbasis Dampak (Alt. B): Top {top_n} per 100.000 Penduduk</p>"
                f"<p class='card-subtitle'>Ukuran aktif: {impact_choice}.</p>",
                unsafe_allow_html=True,
            )
            st.dataframe(
                top_impact[
                    [
                        "Peringkat",
                        "kabupaten_bps",
                        "dampak_per_100k",
                        "korban_jiwa",
                        "rumah_rusak",
                        "rumah_terendam",
                        "Status",
                    ]
                ].rename(
                    columns={
                        "kabupaten_bps": "Kabupaten/Kota",
                        "dampak_per_100k": impact_metric_label,
                        "korban_jiwa": "Korban",
                        "rumah_rusak": "Rusak",
                        "rumah_terendam": "Terendam",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

    overlap_names = top_freq[top_freq["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_f_names = top_freq[~top_freq["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_i_names = top_impact[~top_impact["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        with st.container(border=True):
            st.badge(STATUS_DUAL, color="orange")
            st.markdown(", ".join(overlap_names) if overlap_names else "Tidak ada")
    with c2:
        with st.container(border=True):
            st.badge(STATUS_FREQ, color="yellow")
            st.markdown(", ".join(only_f_names) if only_f_names else "Tidak ada")
    with c3:
        with st.container(border=True):
            st.badge(STATUS_IMPACT, color="blue")
            st.markdown(", ".join(only_i_names) if only_i_names else "Tidak ada")


def render_equity_and_sensitivity(
    df_raw: pd.DataFrame,
    df_pop: pd.DataFrame,
    agg: pd.DataFrame,
    top_n: int,
    impact_choice: str,
    selected_kab: list[str],
) -> None:
    """Tampilkan evaluasi efisiensi prioritas vs alokasi merata serta uji sensitivitas definisi & periode."""
    n_wilayah = max(len(agg), 1)
    even_share = min(top_n, n_wilayah) / n_wilayah * 100.0

    top_freq = get_top_regions(agg, "jumlah_kejadian", top_n)
    top_impact = get_top_regions(agg, "dampak_per_100k", top_n)

    metrics = [
        ("Kejadian Banjir", "jumlah_kejadian"),
        ("Korban Jiwa", "korban_jiwa"),
        ("Rumah Rusak", "rumah_rusak"),
        ("Rumah Terendam", "rumah_terendam"),
    ]
    share_rows = []
    for label, col in metrics:
        total_val = float(agg[col].sum())
        share_f = float(top_freq[col].sum()) / total_val * 100.0 if total_val > 0 else 0.0
        share_i = float(top_impact[col].sum()) / total_val * 100.0 if total_val > 0 else 0.0
        share_rows.append({"Indikator": label, "Pendekatan": f"Dampak/100 ribu (Top {top_n})", "Pangsa (%)": round(share_i, 1), "Label": f"{fmt_float(share_i, 1)}%"})
        share_rows.append({"Indikator": label, "Pendekatan": f"Frekuensi Kejadian (Top {top_n})", "Pangsa (%)": round(share_f, 1), "Label": f"{fmt_float(share_f, 1)}%"})
        share_rows.append({"Indikator": label, "Pendekatan": f"Alokasi Merata ({min(top_n, n_wilayah)}/{n_wilayah})", "Pangsa (%)": round(even_share, 1), "Label": f"{fmt_float(even_share, 1)}%"})

    with st.container(border=True):
        st.markdown(
            f"<p class='card-title'>Efisiensi Prioritas Top {top_n} vs Alokasi Merata ({n_wilayah} Wilayah)</p>"
            f"<p class='card-subtitle'>Membagi anggaran merata ke {n_wilayah} wilayah hanya memberi {fmt_float(even_share, 1)}% porsi untuk {min(top_n, n_wilayah)} wilayah teratas, jauh di bawah pangsa beban banjir aktualnya.</p>",
            unsafe_allow_html=True,
        )
        share_df = pd.DataFrame(share_rows)
        fig_share = px.bar(
            share_df,
            x="Indikator",
            y="Pangsa (%)",
            color="Pendekatan",
            barmode="group",
            text="Label",
            color_discrete_sequence=[ACCENT_ORANGE, ACCENT_TEAL, "#a8a29e"],
            labels={"Pangsa (%)": "Pangsa Beban Provinsi (%)"},
            height=350,
        )
        apply_editorial_plotly_theme(fig_share)
        fig_share.update_traces(texttemplate="%{text}", textposition="outside")
        fig_share.update_layout(
            margin=dict(l=10, r=20, t=20, b=10),
            yaxis_range=[0, 100],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, title=""),
        )
        st.plotly_chart(fig_share, width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown(
            f"<p class='card-title'>Sensitivitas Peringkat Dampak per 100.000 Penduduk (Top {top_n})</p>"
            "<p class='card-subtitle'>Penjumlahan mentah yang menyertakan rumah terendam didominasi >99% oleh genangan, sehingga menekan bobot korban jiwa dan rumah rusak.</p>",
            unsafe_allow_html=True,
        )
        matrix_cols = {}
        appearance_counts: dict[str, int] = {}
        for opt in IMPACT_OPTIONS:
            scored = compute_impact_columns(agg, opt)
            top_opt = get_top_regions(scored, "dampak_per_100k", top_n)
            names = top_opt["kabupaten_bps"].tolist()
            matrix_cols[opt] = [f"#{i + 1} {nm}" for i, nm in enumerate(names)]
            for nm in names:
                appearance_counts[nm] = appearance_counts.get(nm, 0) + 1

        st.dataframe(pd.DataFrame(matrix_cols), width="stretch", hide_index=True)

        freq_df = pd.DataFrame(
            [
                {"Kabupaten/Kota": nm, "Muncul di Ukuran Dampak (dari 6)": cnt}
                for nm, cnt in sorted(appearance_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            ]
        )
        st.dataframe(freq_df, width="stretch", hide_index=True)

    with st.container(border=True):
        min_yr = int(df_raw["tanggal"].dt.year.min())
        max_yr = int(df_raw["tanggal"].dt.year.max())
        st.markdown(
            f"<p class='card-title'>Sensitivitas Periode terhadap Tahun Berjalan {max_yr} (Top {top_n})</p>"
            f"<p class='card-subtitle'>Menguji kestabilan peringkat saat tahun berjalan {max_yr} (belum penuh) dikeluarkan.</p>",
            unsafe_allow_html=True,
        )
        df_scope = df_raw[df_raw["kabupaten_display"].isin(selected_kab)].copy() if selected_kab else df_raw.copy()

        dynamic_periods: dict[str, set[int] | None] = {
            f"Semua Tahun ({min_yr}–{max_yr})": None,
        }
        if max_yr > min_yr:
            dynamic_periods[f"Tahun Penuh ({min_yr}–{max_yr - 1})"] = set(range(min_yr, max_yr))

        period_rows = []
        for label, years in dynamic_periods.items():
            sub = df_scope if years is None else df_scope[df_scope["tanggal"].dt.year.isin(years)]
            sub_agg = aggregate_by_region(sub, df_pop, impact_choice, selected_kab)
            top_f_p = get_top_regions(sub_agg, "jumlah_kejadian", top_n)["kabupaten_bps"].tolist()
            top_i_p = get_top_regions(sub_agg, "dampak_per_100k", top_n)["kabupaten_bps"].tolist()
            period_rows.append(
                {
                    "Skenario Periode": label,
                    "Jumlah Kejadian": len(sub),
                    f"Top {top_n} Frekuensi Kejadian": ", ".join(top_f_p),
                    f"Top {top_n} Dampak/100 ribu ({impact_choice})": ", ".join(top_i_p),
                }
            )
        st.dataframe(pd.DataFrame(period_rows), width="stretch", hide_index=True)


def render_jateng_cross_check(df_raw: pd.DataFrame, df_pop: pd.DataFrame) -> None:
    """Tampilkan perbandingan data banjir BNPB vs Portal Data Jateng (2022–2023)."""
    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Validasi Silang Portal Data Jateng (<code>data/sampel/</code>) vs BNPB (2022–2023)</p>"
            "<p class='card-subtitle'>Membandingkan pencatatan rumah rusak dan rumah terendam banjir pada kedua sumber terbuka.</p>",
            unsafe_allow_html=True,
        )
        sample_df = load_jateng_sample(str(DATA_SAMPEL_DIR))
        if sample_df.empty:
            st.info("Berkas pembanding di `data/sampel/` tidak ditemukan.")
            return

        pop_by_name = df_pop.set_index("kabupaten_bps")["id_kabupaten"].to_dict()
        sample_df["kabupaten_bps"] = sample_df["nama_kab_kota"].apply(normalize_jateng_name)
        sample_df["id_kabupaten"] = sample_df["kabupaten_bps"].map(pop_by_name)

        rusak_types = {"Rumah Rusak Berat", "Rumah Rusak Sedang", "Rumah Rusak Ringan"}
        jateng_agg = (
            sample_df.assign(
                rr=sample_df["jumlah_kerusakan"].where(sample_df["jenis_kerusakan"].isin(rusak_types), 0),
                rt=sample_df["jumlah_kerusakan"].where(sample_df["jenis_kerusakan"] == "Rumah Terendam", 0),
            )
            .groupby(["tahun_data", "kabupaten_bps"], as_index=False)[["rr", "rt"]]
            .sum()
            .rename(columns={"tahun_data": "Tahun", "rr": "Jateng Rumah Rusak", "rt": "Jateng Rumah Terendam"})
        )

        bnpb_banjir = df_raw[df_raw["tanggal"].dt.year.isin([2022, 2023])].copy()
        bnpb_banjir["Tahun"] = bnpb_banjir["tanggal"].dt.year
        bnpb_agg = (
            bnpb_banjir.groupby(["Tahun", "kabupaten_display"], as_index=False)[["rumah_rusak", "rumah_terendam"]]
            .sum()
            .rename(
                columns={
                    "kabupaten_display": "kabupaten_bps",
                    "rumah_rusak": "BNPB Rumah Rusak",
                    "rumah_terendam": "BNPB Rumah Terendam",
                }
            )
        )

        comp = jateng_agg.merge(bnpb_agg, on=["Tahun", "kabupaten_bps"], how="outer").fillna(0)
        for col in ["Jateng Rumah Rusak", "Jateng Rumah Terendam", "BNPB Rumah Rusak", "BNPB Rumah Terendam"]:
            comp[col] = comp[col].astype(int)

        summary = comp.groupby("Tahun", as_index=False)[
            ["Jateng Rumah Rusak", "BNPB Rumah Rusak", "Jateng Rumah Terendam", "BNPB Rumah Terendam"]
        ].sum()
        st.dataframe(summary, width="stretch", hide_index=True)

        tahun_cek = st.segmented_control(
            "Tahun detail validasi silang",
            options=[2022, 2023],
            default=2023,
            selection_mode="single",
            required=True,
            label_visibility="collapsed",
        )
        detail = comp[comp["Tahun"] == tahun_cek].sort_values(
            by=["Jateng Rumah Rusak", "BNPB Rumah Terendam"], ascending=False
        )
        st.dataframe(detail.rename(columns={"kabupaten_bps": "Kabupaten/Kota"}), width="stretch", hide_index=True)
        st.caption(
            "Dataset Portal Data Jateng memetakan seluruh 35 kabupaten/kota khusus banjir, tetapi hanya tersedia untuk "
            "2022–2023 dan tidak memuat jumlah korban jiwa/terdampak."
        )


def render_provenance_and_quality_tab(
    df_raw: pd.DataFrame,
    df_pop: pd.DataFrame,
    agg_ranked: pd.DataFrame,
    min_date: date,
    max_date: date,
    bnpb_meta: dict[str, Any],
) -> None:
    """Tampilkan tab Asal & Mutu Data beserta tabel ringkasan siap unduh."""
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    pull_date = str(bnpb_meta.get("pull_date", FALLBACK_PULL_DATE))
    raw_rows = bnpb_meta.get("raw_rows")
    dups_removed = bnpb_meta.get("duplicates_removed")

    latest_year, missing_short, missing_long, is_full_year = compute_missing_months_info(df_raw)
    total_dampak_raw = int((df_raw["korban_jiwa"] + df_raw["rumah_rusak"] + df_raw["rumah_terendam"]).sum())
    terendam_pct = float(df_raw["rumah_terendam"].sum()) / max(total_dampak_raw, 1) * 100.0

    q1, q2, q3, q4 = st.columns(4, gap="small")
    q1.metric("Cakupan Wilayah", f"{df_raw['id_kabupaten'].nunique()} / {len(df_pop)}", border=True)
    if isinstance(dups_removed, int) and isinstance(raw_rows, int):
        q2.metric(
            "Duplikat Dibuang",
            f"{fmt_int(dups_removed)} baris",
            delta=f"{fmt_int(raw_rows)} → {fmt_int(len(df_raw))} bersih",
            delta_color="off",
            delta_arrow="off",
            border=True,
        )
        dedup_note = (
            f"Data terbuka pemerintah. {fmt_int(dups_removed)} baris duplikat pasti dibuang "
            f"dari {fmt_int(raw_rows)} baris mentah."
        )
    else:
        q2.metric(
            "Data Bersih",
            f"{fmt_int(len(df_raw))} baris",
            delta="Deduplikasi otomatis aktif",
            delta_color="off",
            delta_arrow="off",
            border=True,
        )
        dedup_note = "Data terbuka pemerintah. Dibersihkan dengan deduplikasi otomatis melalui scripts/fetch_bnpb.py."
    q3.metric("Kejadian Terakhir", str(max_date), delta=f"Ditarik {pull_date}", delta_color="off", delta_arrow="off", border=True)
    q4.metric(
        f"Bulan Kosong {latest_year}",
        missing_short,
        delta="Tahun penuh" if is_full_year else "Tahun belum penuh",
        delta_color="off",
        delta_arrow="off",
        border=True,
    )

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Asal Data, Lisensi, dan Cakupan</p>"
            "<p class='card-subtitle'>Seluruh angka bersumber dari data terbuka agregat tanpa data pribadi.</p>",
            unsafe_allow_html=True,
        )
        sources_df = pd.DataFrame(
            [
                {
                    "Dataset": "Kejadian & Dampak Banjir Jawa Tengah",
                    "Berkas Lokal": "data/bnpb_jateng_banjir.csv",
                    "Sumber": "Portal Data Bencana BNPB (gis.bnpb.go.id/databencana/tabel/pencarian.php)",
                    "Cakupan & Tanggal": f"{fmt_int(len(df_raw))} kejadian bersih ({min_date} s.d. {max_date}; ditarik {pull_date})",
                    "Catatan / Lisensi": dedup_note,
                },
                {
                    "Dataset": "Jumlah Penduduk 35 Kabupaten/Kota (2025)",
                    "Berkas Lokal": "data/penduduk_jateng_bps.csv",
                    "Sumber": pop_source,
                    "Cakupan & Tanggal": f"{len(df_pop)} kabupaten/kota, kode wilayah BPS 3301–3376 (2025)",
                    "Catatan / Lisensi": "Verifikasi lanjutan langsung ke publikasi primer BPS/Dukcapil dicatat di 01-riset/audit-proyek.md.",
                },
                {
                    "Dataset": "Batas Wilayah Kabupaten/Kota Jawa Tengah",
                    "Berkas Lokal": "data/jateng_kabkota.geojson",
                    "Sumber": "AlfianAliM/Indonesia-GeoJSON via Laravel Nusa / Peta Nusa v1.0 (Kepmendagri 2025)",
                    "Cakupan & Tanggal": "35 poligon kab/kota Jawa Tengah (dibuat 2026-02-16, 112 KB)",
                    "Catatan / Lisensi": "Lisensi MIT. Seluruh 35 kode BPS dan nama wilayah cocok 100%.",
                },
                {
                    "Dataset": "Pembanding Kerusakan Banjir Portal Jateng",
                    "Berkas Lokal": "data/sampel/2022 & 2023 Data Banjir.csv",
                    "Sumber": "Portal Data Provinsi Jawa Tengah (data.jatengprov.go.id)",
                    "Cakupan & Tanggal": "35 kabupaten/kota, khusus banjir tahun 2022–2023",
                    "Catatan / Lisensi": "Validasi silang kerusakan rumah; tidak memuat jumlah korban jiwa.",
                },
            ]
        )
        st.dataframe(sources_df, width="stretch", hide_index=True)

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Batasan Metodologi & Catatan Mutu Data</p>"
            "<p class='card-subtitle'>Transparansi sebelum memakai angka untuk keputusan anggaran.</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<div class='brief-list'>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_ORANGE}'></span>"
            "<div><strong>Tiga Pendekatan Keputusan:</strong> Dasbor ini membandingkan prioritas berdasarkan "
            "<strong>Frekuensi Kejadian</strong> (Alt. A), <strong>Dampak per 100.000 Penduduk</strong> (Alt. B), "
            "dan <strong>Alokasi Merata 35 Wilayah</strong> (Alt. C) sebagaimana dirumuskan dalam dokumen proyek.</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_TEAL}'></span>"
            f"<div><strong>Kelengkapan Tahun {latest_year}:</strong> Data {latest_year} memuat kejadian sampai "
            f"{format_tanggal_id(max_date)} ({missing_long}). Gunakan uji sensitivitas tahun penuh "
            f"({min_date.year}–{latest_year - 1}) saat membandingkan tren.</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_AMBER}'></span>"
            f"<div><strong>Indeks Komposit Terstandar:</strong> Karena tabel BNPB tidak menyediakan kolom pengungsi dan "
            f"penjumlahan mentah didominasi {fmt_float(terendam_pct, 2)}% oleh rumah terendam, pendekatan dampak menormalkan korban jiwa, rumah rusak, "
            "dan rumah terendam per 100.000 penduduk memakai skala proporsional maksimum (<code>x / max × 100</code>).</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{MUTED_STONE}'></span>"
            "<div><strong>Audit Duplikasi & Pencilan:</strong> 1 duplikat pasti (Wonosobo 2023-01-04, 33 rumah terendam) dibuang; "
            "pencilan (<em>outlier</em>) rumah rusak tunggal Kota Pekalongan (2.215 unit, 2024-01-10) dan Kab. Rembang (1.881 unit, 2022-10-14) "
            "diuji pengaruhnya pada tab <em>Alokasi & Sensitivitas</em>.</div></div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Ringkasan Agregat 35 Kabupaten/Kota</p>"
            "<p class='card-subtitle'>Siap diunduh untuk lampiran laporan atau pengolahan lanjutan.</p>",
            unsafe_allow_html=True,
        )
        export_cols = [
            "id_kabupaten",
            "kabupaten_bps",
            "jumlah_penduduk",
            "jumlah_kejadian",
            "kejadian_per_100k",
            "korban_jiwa",
            "rumah_rusak",
            "rumah_terendam",
            "fasum_rusak",
            "dampak_per_100k",
            "rank_freq",
            "rank_impact",
            "status_prioritas",
        ]
        export_df = agg_ranked[export_cols].sort_values("rank_impact").rename(
            columns={
                "id_kabupaten": "kode_bps",
                "kabupaten_bps": "kabupaten_kota",
                "dampak_per_100k": "skor_dampak_100rb",
                "rank_freq": "peringkat_frekuensi",
                "rank_impact": "peringkat_dampak",
            }
        )
        st.download_button(
            label="Unduh ringkasan CSV",
            data=export_df.to_csv(index=False).encode("utf-8"),
            file_name="ringkasan_prioritas_banjir_jateng.csv",
            mime="text/csv",
        )
        st.dataframe(export_df, width="stretch", hide_index=True)


def main() -> None:
    """Jalankan aplikasi Streamlit dashboard mitigasi banjir Jawa Tengah."""
    st.set_page_config(
        page_title="Peta & Prioritas Mitigasi Banjir Jawa Tengah",
        page_icon="🌊",
        layout="wide",
        initial_sidebar_state="auto",
    )
    inject_design_system()

    bnpb_path = resolve_bnpb_path()
    if not bnpb_path.exists():
        st.error(
            f"Berkas data banjir BNPB tidak ditemukan di `{DATA_BNPB_PATH}`. "
            "Jalankan `python scripts/fetch_bnpb.py` atau pastikan berkas tersebut tersedia di folder `data/`."
        )
        st.stop()
    if not DATA_PENDUDUK_PATH.exists():
        st.error(
            f"Berkas data penduduk tidak ditemukan di `{DATA_PENDUDUK_PATH}`. "
            "Pastikan berkas penduduk berada di folder `data/` lalu muat ulang halaman."
        )
        st.stop()

    df_raw = load_bencana(str(bnpb_path))
    df_pop = load_penduduk(str(DATA_PENDUDUK_PATH))
    geojson_data = load_geojson(str(DATA_GEOJSON_PATH)) if DATA_GEOJSON_PATH.exists() else None

    pop_lookup = df_pop.set_index("id_kabupaten")["kabupaten_bps"].to_dict()
    df_raw["kabupaten_display"] = df_raw["id_kabupaten"].map(pop_lookup).fillna(
        df_raw["kabupaten_norm"]
    )

    min_date = df_raw["tanggal"].min().date()
    max_date = df_raw["tanggal"].max().date()
    default_start = max(min_date, date(2022, 1, 1))
    bnpb_meta = load_bnpb_metadata(bnpb_path, df_raw)
    pull_date = str(bnpb_meta["pull_date"])

    # Sinkronkan rentang filter tanggal sebelum widget dibuat (terutama sesudah pembaruan BNPB)
    if (
        st.session_state.pop("_reset_date_range_to_full", False)
        or "filter_date_range" not in st.session_state
    ):
        st.session_state["filter_date_range"] = (default_start, max_date)
    else:
        saved_range = st.session_state["filter_date_range"]
        if isinstance(saved_range, (tuple, list)) and len(saved_range) == 2:
            s_start = max(min_date, min(saved_range[0], max_date))
            s_end = max(s_start, min(saved_range[1], max_date))
            st.session_state["filter_date_range"] = (s_start, s_end)

    refresh_notice = st.session_state.pop("_bnpb_refresh_notice", None)
    if refresh_notice:
        st.toast(refresh_notice)

    with st.sidebar:
        st.caption("FILTER ANALISIS")

        date_range = st.date_input(
            "Rentang tanggal",
            min_value=min_date,
            max_value=max_date,
            key="filter_date_range",
        )
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            tgl_awal, tgl_akhir = date_range
        else:
            tgl_awal, tgl_akhir = default_start, max_date

        kab_opsi = sorted(df_pop["kabupaten_bps"].unique().tolist())
        selected_kab = st.multiselect(
            "Batasi kabupaten/kota",
            options=kab_opsi,
            default=[],
            placeholder="Semua kabupaten/kota",
            key="filter_kab",
            help="Kosongkan untuk menampilkan seluruh 35 kabupaten/kota Jawa Tengah.",
        )

        impact_choice = st.selectbox(
            "Ukuran dampak per 100.000 penduduk",
            options=list(IMPACT_OPTIONS.keys()),
            index=0,
            key="filter_impact",
        )
        st.caption(IMPACT_OPTIONS[impact_choice])

        top_n = st.slider(
            "Jumlah wilayah prioritas (Top-N)",
            min_value=3,
            max_value=15,
            value=5,
            key="filter_top_n",
        )

        st.divider()
        with st.expander("Pembaruan Data BNPB", expanded=bool(refresh_notice)):
            st.caption(
                "Dasbor berjalan luring dari berkas CSV tersimpan. "
                "Gunakan tombol ini hanya jika ingin menarik ulang data banjir dari BNPB."
            )
            if refresh_notice:
                st.success(refresh_notice)
            if st.button("Perbarui data BNPB", width="stretch"):
                try:
                    if str(ROOT_DIR) not in sys.path:
                        sys.path.insert(0, str(ROOT_DIR))
                    from scripts.fetch_bnpb import simpan_jateng

                    with st.spinner("Mengambil data banjir terbaru dari gis.bnpb.go.id..."):
                        df_new = simpan_jateng(output_path=DATA_BNPB_PATH)
                    st.cache_data.clear()
                    new_max = str(df_new["tanggal"].max()) if not df_new.empty else str(max_date)
                    st.session_state["_reset_date_range_to_full"] = True
                    st.session_state["_bnpb_refresh_notice"] = (
                        f"Data banjir diperbarui: {fmt_int(len(df_new))} kejadian (terakhir {new_max})."
                    )
                    st.rerun()
                except Exception as exc:
                    st.error(
                        "Gagal mengambil pembaruan dari situs BNPB. Periksa koneksi internet Anda lalu coba lagi, "
                        "atau lanjutkan memakai data luring yang sudah tersimpan."
                    )
                    st.caption(f"Rincian teknis: {exc}")

        st.caption(
            f"Data kejadian per `{max_date}` · ditarik `{pull_date}` · "
            "Kelompok 7 Lab Sains Data."
        )

    mask = (df_raw["tanggal"].dt.date >= tgl_awal) & (df_raw["tanggal"].dt.date <= tgl_akhir)
    if selected_kab:
        mask &= df_raw["kabupaten_display"].isin(selected_kab)

    df_filtered = df_raw[mask].copy()

    if df_filtered.empty:
        st.warning(
            "Tidak ada kejadian banjir yang cocok dengan filter aktif. "
            "Perluas rentang tanggal atau kosongkan pilihan kabupaten/kota di bilah sisi."
        )
        st.stop()

    agg = aggregate_by_region(df_filtered, df_pop, impact_choice, selected_kab=selected_kab)
    agg_ranked = enrich_with_ranks_and_status(agg, top_n=top_n)

    top_impact_rec = get_top_regions(agg_ranked, "dampak_per_100k", top_n)
    rt_share = float(top_impact_rec["rumah_terendam"].sum()) / max(float(agg["rumah_terendam"].sum()), 1.0) * 100.0
    rr_share = float(top_impact_rec["rumah_rusak"].sum()) / max(float(agg["rumah_rusak"].sum()), 1.0) * 100.0
    kj_share = float(top_impact_rec["korban_jiwa"].sum()) / max(float(agg["korban_jiwa"].sum()), 1.0) * 100.0
    ev_share = float(top_impact_rec["jumlah_kejadian"].sum()) / max(float(agg["jumlah_kejadian"].sum()), 1.0) * 100.0

    # Compact hero header row
    h_left, h_right = st.columns([3.0, 1.0], vertical_alignment="center")
    with h_left:
        st.markdown(
            "<div class='hero-title'>Prioritas Mitigasi Banjir Jawa Tengah</div>"
            f"<p class='hero-subtitle'>{len(agg_ranked)} kabupaten/kota · "
            f"{fmt_int(len(df_filtered))} kejadian banjir ({tgl_awal} s.d. {tgl_akhir}) · "
            "Membandingkan Frekuensi Kejadian (Alt. A), Dampak per 100.000 Penduduk (Alt. B), dan Alokasi Merata (Alt. C)</p>",
            unsafe_allow_html=True,
        )
    with h_right:
        export_quick = agg_ranked[
            [
                "id_kabupaten",
                "kabupaten_bps",
                "jumlah_kejadian",
                "korban_jiwa",
                "rumah_rusak",
                "rumah_terendam",
                "dampak_per_100k",
                "rank_freq",
                "rank_impact",
                "status_prioritas",
            ]
        ].sort_values("rank_impact")
        st.download_button(
            label="Unduh ringkasan CSV",
            data=export_quick.to_csv(index=False).encode("utf-8"),
            file_name="ringkasan_prioritas_banjir_jateng.csv",
            mime="text/csv",
            width="stretch",
        )

    # 4 Bordered KPI cards with embedded quarterly sparklines
    spark = compute_sparkline_series(df_filtered)
    total_kejadian = len(df_filtered)
    total_rusak = int(df_filtered["rumah_rusak"].sum())
    total_terendam = int(df_filtered["rumah_terendam"].sum())
    total_korban = int(df_filtered["korban_jiwa"].sum())
    total_fasum = int(df_filtered["fasum_rusak"].sum())

    k1, k2, k3, k4 = st.columns(4, gap="small")
    k1.metric(
        "Kejadian Banjir",
        fmt_int(total_kejadian),
        delta=f"{fmt_float(ev_share, 1)}% di Top {top_n}",
        delta_color="off",
        delta_arrow="off",
        chart_data=spark["kejadian"],
        chart_type="bar",
        border=True,
    )
    k2.metric(
        "Rumah Terendam",
        fmt_int(total_terendam),
        delta=f"{fmt_float(rt_share, 1)}% di Top {top_n}",
        delta_color="off",
        delta_arrow="off",
        chart_data=spark["rumah_terendam"],
        chart_type="area",
        border=True,
    )
    k3.metric(
        "Rumah Rusak",
        fmt_int(total_rusak),
        delta=f"{fmt_float(rr_share, 1)}% di Top {top_n}",
        delta_color="off",
        delta_arrow="off",
        chart_data=spark["rumah_rusak"],
        chart_type="area",
        border=True,
    )
    k4.metric(
        "Korban Jiwa",
        fmt_int(total_korban),
        delta=f"{fmt_float(kj_share, 1)}% di Top {top_n}",
        delta_color="off",
        delta_arrow="off",
        chart_data=spark["korban_jiwa"],
        chart_type="bar",
        border=True,
        help=(
            f"Meninggal: {fmt_int(int(df_filtered['meninggal'].sum()))}, "
            f"Hilang: {fmt_int(int(df_filtered['hilang'].sum()))}, "
            f"Terluka: {fmt_int(int(df_filtered['terluka'].sum()))}. "
            f"Fasilitas umum rusak: {fmt_int(total_fasum)}."
        ),
    )

    tab_map, tab_rank, tab_sens, tab_trend, tab_data, tab_meta = st.tabs(
        [
            "Peta & Profil",
            "Frekuensi vs Dampak",
            "Alokasi & Sensitivitas",
            "Tren & Validasi",
            "Data Kejadian",
            "Asal & Mutu Data",
        ]
    )

    with tab_map:
        render_map_and_profile_tab(
            agg_ranked=agg_ranked,
            df_filtered=df_filtered,
            geojson_data=geojson_data,
            top_n=top_n,
            impact_choice=impact_choice,
        )

    with tab_rank:
        with st.container(border=True):
            r_left, r_right = st.columns([1.8, 1.0], vertical_alignment="center")
            with r_left:
                st.markdown(
                    "<p class='card-title'>Peringkat 35 Kabupaten/Kota Jawa Tengah</p>"
                    "<p class='card-subtitle'>Sorotan oranye menandai wilayah Top-N sesuai pendekatan aktif.</p>",
                    unsafe_allow_html=True,
                )
            with r_right:
                metrik_ranking = st.segmented_control(
                    "Metrik grafik peringkat",
                    options=["Dampak/100 ribu", "Frekuensi Kejadian"],
                    default="Dampak/100 ribu",
                    selection_mode="single",
                    required=True,
                    label_visibility="collapsed",
                )

            if metrik_ranking == "Frekuensi Kejadian":
                sort_col = "jumlah_kejadian"
                x_label = "Jumlah Kejadian Banjir"
            else:
                sort_col = "dampak_per_100k"
                x_label = (
                    "Indeks Komposit (0–100)"
                    if impact_choice == COMPOSITE_OPTION
                    else f"Dampak Banjir per 100.000 Penduduk ({impact_choice})"
                )

            chart_df = agg.sort_values(
                by=[sort_col, "total_dampak", "kabupaten_bps"],
                ascending=[False, False, True],
            ).copy()
            chart_df["Kategori"] = [
                f"Top {top_n}" if idx < top_n else "Lainnya" for idx in range(len(chart_df))
            ]
            chart_plot = chart_df.sort_values(
                by=[sort_col, "total_dampak", "kabupaten_bps"],
                ascending=[True, True, False],
            )

            fig_rank = px.bar(
                chart_plot,
                x=sort_col,
                y="kabupaten_bps",
                color="Kategori",
                orientation="h",
                color_discrete_map={f"Top {top_n}": ACCENT_ORANGE, "Lainnya": "#d6d1c8"},
                hover_data={
                    "jumlah_kejadian": True,
                    "korban_jiwa": ":,",
                    "rumah_rusak": ":,",
                    "rumah_terendam": ":,",
                    "dampak_per_100k": ":.2f",
                    "jumlah_penduduk": ":,",
                    "Kategori": False,
                },
                labels={"kabupaten_bps": "", sort_col: x_label},
                height=max(480, 22 * len(chart_plot)),
            )
            apply_editorial_plotly_theme(fig_rank)
            fig_rank.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1.0, title=""),
                margin=dict(l=10, r=20, t=20, b=10),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig_rank, width="stretch", config={"displayModeBar": False})

        render_comparison_section(agg, top_n=top_n, impact_choice=impact_choice)

    with tab_sens:
        render_equity_and_sensitivity(
            df_raw=df_raw,
            df_pop=df_pop,
            agg=agg,
            top_n=top_n,
            impact_choice=impact_choice,
            selected_kab=selected_kab,
        )

    with tab_trend:
        with st.container(border=True):
            t_left, t_right = st.columns([2.0, 1.0], vertical_alignment="center")
            with t_left:
                st.markdown(
                    "<p class='card-title'>Tren Kejadian Banjir Jawa Tengah</p>"
                    f"<p class='card-subtitle'>Cakupan data kejadian <code>{min_date}</code> s.d. <code>{max_date}</code> (2026 belum satu tahun penuh).</p>",
                    unsafe_allow_html=True,
                )
            with t_right:
                resolusi = st.segmented_control(
                    "Resolusi waktu tren",
                    options=["Per Tahun", "Per Bulan"],
                    default="Per Tahun",
                    selection_mode="single",
                    required=True,
                    label_visibility="collapsed",
                )

            trend_work = df_filtered.copy()
            if resolusi == "Per Tahun":
                trend_work["periode"] = trend_work["tanggal"].dt.year.astype(str)
            else:
                trend_work["periode"] = trend_work["tanggal"].dt.to_period("M").astype(str)

            trend_df = (
                trend_work.groupby("periode", as_index=False)
                .size()
                .rename(columns={"size": "jumlah"})
                .sort_values("periode")
            )

            fig_trend = px.area(
                trend_df,
                x="periode",
                y="jumlah",
                markers=True,
                labels={"periode": "Periode", "jumlah": "Jumlah Kejadian Banjir"},
                color_discrete_sequence=[ACCENT_ORANGE],
            )
            apply_editorial_plotly_theme(fig_trend)
            fig_trend.update_traces(
                fillcolor="rgba(217, 93, 36, 0.14)",
                line=dict(width=2.4),
                marker=dict(size=6, color=ACCENT_ORANGE),
            )
            fig_trend.update_layout(margin=dict(l=10, r=20, t=15, b=10), height=340)
            st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

        render_jateng_cross_check(df_raw, df_pop)

    with tab_data:
        with st.container(border=True):
            st.markdown(
                "<p class='card-title'>Data Kejadian Banjir Terfilter</p>"
                f"<p class='card-subtitle'>Menampilkan {fmt_int(len(df_filtered))} kejadian banjir bersih sesuai filter aktif.</p>",
                unsafe_allow_html=True,
            )
            display_cols = [
                "tanggal",
                "id_kabupaten",
                "kabupaten_display",
                "lokasi",
                "meninggal",
                "hilang",
                "terluka",
                "rumah_rusak",
                "rumah_terendam",
                "fasum_rusak",
            ]
            df_table = df_filtered[display_cols].sort_values("tanggal", ascending=False).copy()
            df_table["tanggal"] = df_table["tanggal"].dt.strftime("%Y-%m-%d")
            df_table = df_table.rename(columns={"kabupaten_display": "kabupaten"})

            csv_bytes = df_table.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Unduh data terfilter (CSV)",
                data=csv_bytes,
                file_name="bnpb_jateng_banjir_terfilter.csv",
                mime="text/csv",
            )
            st.dataframe(df_table, width="stretch", hide_index=True)

    with tab_meta:
        render_provenance_and_quality_tab(
            df_raw=df_raw,
            df_pop=df_pop,
            agg_ranked=agg_ranked,
            min_date=min_date,
            max_date=max_date,
            bnpb_meta=bnpb_meta,
        )

    pop_year = int(df_pop["tahun"].iloc[0]) if "tahun" in df_pop.columns else "-"
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    st.caption(
        f"Sumber data: Kejadian banjir BNPB (`gis.bnpb.go.id/databencana`, per `{min_date}` s.d. `{max_date}`, "
        f"ditarik `{pull_date}`) · Penduduk {pop_source} ({pop_year}) · "
        "Batas wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT) · "
        "Pembanding banjir 2022–2023 Portal Data Jateng (`data.jatengprov.go.id`). "
        "Disusun untuk kajian akademik Kelompok 7 Lab Sains Data; bukan dokumen resmi Pemerintah Provinsi Jawa Tengah."
    )


if __name__ == "__main__":
    main()
