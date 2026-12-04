"""
Dashboard Prioritas Wilayah Mitigasi Banjir di Jawa Tengah (2022–2026).

Design system mengacu gaya dark editorial modern (Cairn Lab / Streamlit demo)
dipadukan dengan peta koroplet bergaya Datawrapper (palet hangat terkalibrasi,
label kota langsung di peta, highlight batas wilayah terpilih, serta hover naratif).
Berjalan 100% luring dari berkas lokal di folder `data/`.
"""
from __future__ import annotations

from datetime import date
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
FALLBACK_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir_longsor.csv"
DATA_PENDUDUK_PATH = ROOT_DIR / "data" / "penduduk_jateng_bps.csv"
DATA_GEOJSON_PATH = ROOT_DIR / "data" / "jateng_kabkota.geojson"
DATA_SAMPEL_DIR = ROOT_DIR / "data" / "sampel"

PULL_DATE_LABEL = "2026-11-29"

# Design tokens (Cairn Lab warm charcoal + terracotta/teal + Datawrapper rose ramp)
ACCENT_ORANGE = "#e06d33"
ACCENT_TEAL = "#2dd4bf"
ACCENT_AMBER = "#eab308"
MUTED_STONE = "#9c968c"
SURFACE_DARK = "#191816"
BORDER_DARK = "#2b2926"
TEXT_LIGHT = "#f3f1ed"

DATAWRAPPER_RAMP = ["#fbe4d1", "#f4b792", "#e27d60", "#b83b56", "#6b1838"]

PRIORITY_STATUS_COLORS = {
    "Masuk A & B (Irisan)": ACCENT_ORANGE,
    "Hanya Alternatif B": ACCENT_TEAL,
    "Hanya Alternatif A": ACCENT_AMBER,
    "Di luar Top-N": "#2f2c28",
}

# Titik label kota/wilayah utama di daratan Jawa Tengah (id_kabupaten, nama, lon, lat, textposition)
MAP_CITY_LABELS = [
    ("3329", "Brebes", 108.95, -7.02, "middle right"),
    ("3375", "Pekalongan", 109.6733, -6.8958, "top center"),
    ("3374", "Semarang", 110.3866, -6.9961, "top left"),
    ("3319", "Kudus", 110.8546, -6.7856, "top center"),
    ("3318", "Pati", 111.08, -6.76, "top right"),
    ("3315", "Grobogan", 110.8366, -7.1184, "bottom center"),
    ("3316", "Blora", 111.4131, -7.1094, "middle left"),
    ("3301", "Cilacap", 108.9071, -7.4826, "middle right"),
    ("3305", "Kebumen", 109.5839, -7.6281, "top center"),
    ("3371", "Magelang", 110.2169, -7.4713, "top center"),
    ("3372", "Surakarta", 110.8183, -7.5558, "top center"),
    ("3312", "Wonogiri", 111.0314, -7.9038, "top center"),
]

NUMERIC_COLS = [
    "meninggal",
    "hilang",
    "terluka",
    "rumah_rusak",
    "rumah_terendam",
    "fasum_rusak",
]

COMPOSITE_OPTION = "Indeks Komposit Terstandar (Korban, Rusak, Terendam)"

IMPACT_OPTIONS = {
    COMPOSITE_OPTION: (
        "Rata-rata skala proporsional terhadap maksimum 0–100 (x / max × 100) "
        "dari korban jiwa, rumah rusak, dan rumah terendam per 100.000 penduduk"
    ),
    "Korban + Rumah Rusak + Rumah Terendam": (
        "meninggal + hilang + terluka + rumah_rusak + rumah_terendam"
    ),
    "Korban + Rumah Rusak": "meninggal + hilang + terluka + rumah_rusak",
    "Rumah Terdampak (Rusak + Terendam)": "rumah_rusak + rumah_terendam",
    "Rumah Rusak Saja": "rumah_rusak",
    "Korban Jiwa (Meninggal + Hilang + Terluka)": "meninggal + hilang + terluka",
}

SENSITIVITY_PERIODS = {
    "Semua Tahun (2022–2026)": None,
    "Tahun Penuh (2022–2025)": {2022, 2023, 2024, 2025},
}


def inject_design_system() -> None:
    """Terapkan tipografi editorial serif + sans dan detail styling bergaya Cairn Lab."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Inter:wght@400;500;600;700&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            .block-container {
                padding-top: 1.25rem !important;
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
                color: #f3f1ed;
                margin: 0 0 0.2rem 0;
                line-height: 1.18;
            }
            .hero-subtitle {
                font-size: 0.88rem;
                color: #9c968c;
                margin: 0 0 0.85rem 0;
            }

            /* Sidebar brand lockup */
            .brand-lockup {
                display: flex;
                align-items: center;
                gap: 0.65rem;
                padding-bottom: 0.85rem;
                margin-bottom: 0.9rem;
                border-bottom: 1px solid #2b2926;
            }
            .brand-mark {
                width: 30px;
                height: 30px;
                border-radius: 7px;
                background: #e06d33;
                color: #121110;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 700;
                font-size: 0.95rem;
                flex-shrink: 0;
            }
            .brand-name {
                font-family: 'Newsreader', Georgia, serif;
                font-size: 1.18rem;
                font-weight: 600;
                color: #f3f1ed;
                line-height: 1.05;
            }
            .brand-tag {
                font-size: 0.68rem;
                letter-spacing: 0.09em;
                text-transform: uppercase;
                color: #9c968c;
                margin-left: 0.25rem;
            }

            /* Bordered card polish */
            div[data-testid="stVerticalBlockBorderWrapper"] {
                background-color: #191816;
                border: 1px solid #2b2926 !important;
                border-radius: 12px !important;
            }

            /* KPI metric cards */
            div[data-testid="stMetric"] {
                background-color: #191816;
                border-color: #2b2926 !important;
                border-radius: 12px !important;
                padding: 0.72rem 0.85rem !important;
            }
            div[data-testid="stMetricValue"] {
                font-variant-numeric: tabular-nums;
                letter-spacing: -0.02em;
                color: #f3f1ed !important;
            }
            div[data-testid="stMetricLabel"] p {
                font-size: 0.78rem !important;
                color: #b7b1a6 !important;
                font-weight: 500 !important;
            }
            div[data-testid="stMetricDelta"] {
                background-color: #262421;
                padding: 2px 7px;
                border-radius: 999px;
                width: fit-content;
                font-size: 0.72rem !important;
                color: #cfc9be !important;
            }

            /* Card section titles */
            .card-title {
                font-size: 1.02rem;
                font-weight: 600;
                color: #f3f1ed;
                margin: 0;
                line-height: 1.25;
            }
            .card-subtitle {
                font-size: 0.79rem;
                color: #9c968c;
                margin: 0.15rem 0 0.5rem 0;
            }

            /* Editorial brief bullets (Cairn Lab style) */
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
                color: #d6d1c8;
            }
            .brief-dot {
                width: 7px;
                height: 7px;
                border-radius: 999px;
                margin-top: 0.42rem;
                flex-shrink: 0;
            }
            .brief-item strong {
                color: #f3f1ed;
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
                background: #141311;
                border: 1px solid #2b2926;
                border-radius: 8px;
                padding: 0.55rem 0.7rem;
            }
            .stat-label {
                font-size: 0.72rem;
                color: #9c968c;
                margin-bottom: 0.15rem;
            }
            .stat-val {
                font-size: 1.08rem;
                font-weight: 600;
                color: #f3f1ed;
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
                color: #c5bfb5;
                margin-bottom: 0.18rem;
                font-variant-numeric: tabular-nums;
            }
            .comp-track {
                width: 100%;
                height: 6px;
                background: #262421;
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
                background: #141311;
                border: 1px solid #2b2926;
                border-radius: 10px;
                padding: 0.7rem 0.8rem;
            }
            .top5-card.irisan {
                border-color: rgba(224, 109, 51, 0.55);
            }
            .top5-rank {
                font-size: 0.7rem;
                font-weight: 600;
                color: #9c968c;
                text-transform: uppercase;
                letter-spacing: 0.06em;
            }
            .top5-name {
                font-size: 0.9rem;
                font-weight: 600;
                color: #f3f1ed;
                margin: 0.15rem 0 0.2rem 0;
            }
            .top5-meta {
                font-size: 0.75rem;
                color: #a8a29e;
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

            /* Tabs refinement */
            button[data-baseweb="tab"] {
                font-size: 0.86rem !important;
                font-weight: 500 !important;
                padding-top: 0.45rem !important;
                padding-bottom: 0.45rem !important;
            }

            /* Hide deploy button & footer clutter */
            [data-testid="stDeployButton"] { display: none; }
            footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_editorial_plotly_theme(fig: go.Figure) -> go.Figure:
    """Terapkan tema Plotly dark editorial seragam bergaya Cairn Lab."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=TEXT_LIGHT, size=12),
        hoverlabel=dict(
            bgcolor="#fafaf9",
            bordercolor="#d6d3d1",
            font=dict(family="Inter, sans-serif", size=12, color="#1c1917"),
        ),
        xaxis=dict(
            gridcolor=BORDER_DARK,
            zerolinecolor=BORDER_DARK,
            tickfont=dict(color=MUTED_STONE),
            title_font=dict(color=MUTED_STONE),
        ),
        yaxis=dict(
            gridcolor=BORDER_DARK,
            zerolinecolor=BORDER_DARK,
            tickfont=dict(color=MUTED_STONE),
            title_font=dict(color=MUTED_STONE),
        ),
        legend=dict(
            font=dict(color="#d6d1c8", size=11),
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
        "Korban + Rumah Rusak + Rumah Terendam": (
            out["korban_jiwa"] + out["rumah_rusak"] + out["rumah_terendam"]
        ),
        "Korban + Rumah Rusak": out["korban_jiwa"] + out["rumah_rusak"],
        "Rumah Terdampak (Rusak + Terendam)": out["rumah_rusak"] + out["rumah_terendam"],
        "Rumah Rusak Saja": out["rumah_rusak"],
        "Korban Jiwa (Meninggal + Hilang + Terluka)": out["korban_jiwa"],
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
    """Tambahkan peringkat Alternatif A, peringkat Alternatif B, dan status prioritas Top-N."""
    out = agg.copy()
    order_a = out.sort_values(
        by=["jumlah_kejadian", "total_dampak", "kabupaten_bps"],
        ascending=[False, False, True],
    )["id_kabupaten"].tolist()
    order_b = out.sort_values(
        by=["dampak_per_100k", "total_dampak", "kabupaten_bps"],
        ascending=[False, False, True],
    )["id_kabupaten"].tolist()

    rank_a_map = {kid: idx + 1 for idx, kid in enumerate(order_a)}
    rank_b_map = {kid: idx + 1 for idx, kid in enumerate(order_b)}

    out["rank_a"] = out["id_kabupaten"].map(rank_a_map)
    out["rank_b"] = out["id_kabupaten"].map(rank_b_map)

    set_a = set(order_a[:top_n])
    set_b = set(order_b[:top_n])

    def _status(kid: str) -> str:
        in_a = kid in set_a
        in_b = kid in set_b
        if in_a and in_b:
            return "Masuk A & B (Irisan)"
        if in_b:
            return "Hanya Alternatif B"
        if in_a:
            return "Hanya Alternatif A"
        return "Di luar Top-N"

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
    include_karimunjawa: bool,
    top_n: int,
) -> go.Figure:
    """Bangun peta koroplet bergaya Datawrapper: palet hangat, label kota, & highlight border."""
    df_plot = map_df.copy()
    df_plot["hover_html"] = df_plot.apply(
        lambda r: (
            f"<b>{r['kabupaten_bps']}</b><br>"
            f"<span style='color:#57534e'>{r['status_prioritas']} · "
            f"Peringkat #{int(r['rank_b'])} Alt B · #{int(r['rank_a'])} Alt A</span><br><br>"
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
                    "Masuk A & B (Irisan)",
                    "Hanya Alternatif B",
                    "Hanya Alternatif A",
                    "Di luar Top-N",
                ]
            },
            custom_data=["hover_html"],
        )
        fig.update_traces(
            hovertemplate="%{customdata[0]}<extra></extra>",
            marker_line_width=0.75,
            marker_line_color="#57534e",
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
                marker_line_width=0.7,
                marker_line_color="#f5efe9",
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
                        font=dict(color="#d6d1c8", size=11),
                    ),
                ),
            )
        )

    # Highlight border putih tebal pada wilayah terpilih (ala Datawrapper South Australia highlight)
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
                    marker_line_width=2.5,
                    marker_line_color="#fafaf9",
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

    # Label kota utama langsung di atas peta (kontras adaptif gelap/terang ala Datawrapper)
    label_points = list(MAP_CITY_LABELS)
    if include_karimunjawa:
        label_points.append(("3320", "Karimunjawa (Jepara)", 110.45, -5.82, "top center"))

    val_lookup = df_plot.set_index("id_kabupaten")[metric_col].to_dict()
    max_num = max(float(df_plot[metric_col].max()), 1e-6) if layer_kind != "categorical" else 1.0

    def _label_color(kid: str, name: str) -> str:
        if "Karimunjawa" in name:
            return "#fafaf9"
        if layer_kind == "categorical":
            st_val = str(val_lookup.get(kid, ""))
            return "#1c1917" if st_val in {"Hanya Alternatif B", "Hanya Alternatif A"} else "#fafaf9"
        ratio = float(val_lookup.get(kid, 0.0)) / max_num
        return "#fafaf9" if ratio >= 0.52 else "#1c1917"

    label_colors = [_label_color(p[0], p[1]) for p in label_points]

    fig.add_trace(
        go.Scattergeo(
            lon=[p[2] for p in label_points],
            lat=[p[3] for p in label_points],
            text=[p[1] for p in label_points],
            textposition=[p[4] for p in label_points],
            mode="markers+text",
            marker=dict(
                size=4.5,
                color="#fafaf9",
                line=dict(color="#1c1917", width=1.2),
            ),
            textfont=dict(
                family="Inter, sans-serif",
                size=10.5,
                color=label_colors,
            ),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    lat_top = -5.60 if include_karimunjawa else -6.28
    fig.update_geos(
        visible=False,
        bgcolor="rgba(0,0,0,0)",
        projection_type="mercator",
        lonaxis_range=[108.42, 111.82],
        lataxis_range=[-8.32, lat_top],
    )
    fig.update_layout(
        height=495,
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
            font=dict(color="#d6d1c8", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig


def render_top5_priority_strip(agg_ranked: pd.DataFrame, top_n: int, impact_choice: str) -> None:
    """Tampilkan strip kartu ringkas Top-N prioritas (mudah dipindai, tanpa tembok teks)."""
    is_composite = impact_choice == COMPOSITE_OPTION
    unit_lbl = "Skor" if is_composite else "/100rb"
    top_b = get_top_regions(agg_ranked, "dampak_per_100k", min(top_n, 5))

    cards_html = []
    for idx, (_, r) in enumerate(top_b.iterrows(), start=1):
        status = str(r["status_prioritas"])
        is_irisan = status == "Masuk A & B (Irisan)"
        cls = "top5-card irisan" if is_irisan else "top5-card"
        pill_bg = "rgba(224,109,51,0.18)" if is_irisan else "rgba(45,212,191,0.14)"
        pill_fg = ACCENT_ORANGE if is_irisan else ACCENT_TEAL
        pill_txt = "Irisan A & B" if is_irisan else "Prioritas Alt B"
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
            f"<p class='card-title'>Rekomendasi 5 Wilayah Prioritas Mitigasi Banjir</p>"
            f"<p class='card-subtitle'>Urutan berdasarkan Alternatif B ({impact_choice}); "
            "bingkai oranye menandai wilayah irisan kuat yang juga masuk Top-N frekuensi (Alternatif A).</p>"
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
    """Tampilkan Peta Koroplet bergaya Datawrapper berdampingan dengan Kartu Profil bergaya Cairn Lab."""
    is_composite = impact_choice == COMPOSITE_OPTION
    b_short_label = "Indeks Komposit (0–100)" if is_composite else "Dampak / 100rb"

    map_layers = {
        "Indeks Komposit" if is_composite else "Dampak / 100rb": (
            "dampak_per_100k",
            "numeric",
            b_short_label,
        ),
        "Status Prioritas": ("status_prioritas", "categorical", "Status Prioritas"),
        "Jumlah Kejadian": ("jumlah_kejadian", "numeric", "Jumlah Kejadian Banjir"),
        "Terendam / 100rb": ("terendam_per_100k", "numeric", "Rumah Terendam / 100rb"),
        "Korban / 100rb": ("korban_per_100k", "numeric", "Korban Jiwa / 100rb"),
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
        agg_ranked.sort_values("rank_b")["kabupaten_bps"].iloc[0]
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
            hdr_left, hdr_right = st.columns([1.25, 1.0], vertical_alignment="center")
            metric_col, layer_kind, metric_label = map_layers[selected_layer]
            with hdr_left:
                st.markdown(
                    f"<p class='card-title'>Peta Banjir — {selected_layer}</p>"
                    "<p class='card-subtitle'>Klik kabupaten/kota untuk sorot batas & profil</p>",
                    unsafe_allow_html=True,
                )
            with hdr_right:
                map_scope = st.segmented_control(
                    "Cakupan tampilan peta",
                    options=["Daratan", "+ Karimunjawa"],
                    default="Daratan",
                    selection_mode="single",
                    required=True,
                    label_visibility="collapsed",
                    key="map_scope_control",
                )
            include_karimunjawa = map_scope == "+ Karimunjawa"

            if geojson_data is None:
                st.warning(
                    f"Berkas GeoJSON batas wilayah tidak ditemukan di `{DATA_GEOJSON_PATH}`."
                )
            else:
                fig_map = build_datawrapper_choropleth(
                    map_df=agg_ranked,
                    geojson_data=geojson_data,
                    metric_col=metric_col,
                    layer_kind=layer_kind,
                    metric_label=metric_label,
                    selected_id=selected_id,
                    include_karimunjawa=include_karimunjawa,
                    top_n=top_n,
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

                note_kj = (
                    "Gugusan pulau di utara adalah Kepulauan Karimunjawa (wilayah administratif Kab. Jepara)."
                    if include_karimunjawa
                    else "Tampilan fokus daratan utama Jawa Tengah; aktifkan '+ Karimunjawa' untuk melihat wilayah kepulauan Kab. Jepara."
                )
                st.caption(
                    f"{note_kj}  \n"
                    "Sumber: BNPB (`gis.bnpb.go.id`), Penduduk 2025 (Kepmendagri/BPS), "
                    "Batas Wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT)."
                )

    with col_card:
        with st.container(border=True):
            st.markdown(
                "<p class='card-title'>Ringkasan & Profil Wilayah</p>"
                "<p class='card-subtitle'>Pilih dari daftar atau klik langsung di peta</p>",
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
                    "Masuk A & B (Irisan)": "orange",
                    "Hanya Alternatif B": "blue",
                    "Hanya Alternatif A": "yellow",
                    "Di luar Top-N": "gray",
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
                    f"<div>Berada di peringkat <strong>#{int(r['rank_b'])}/{n_wil}</strong> Alternatif B "
                    f"(skor <strong>{fmt_float(float(r['dampak_per_100k']), 2)}</strong>) dan "
                    f"<strong>#{int(r['rank_a'])}/{n_wil}</strong> Alternatif A.</div></div>"
                    f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_TEAL}'></span>"
                    f"<div>Menanggung <strong>{r['rumah_terendam'] / tot_prov_rt * 100:.1f}%</strong> rumah terendam, "
                    f"<strong>{r['rumah_rusak'] / tot_prov_rr * 100:.1f}%</strong> rumah rusak, dan "
                    f"<strong>{r['jumlah_kejadian'] / tot_prov_k * 100:.1f}%</strong> kejadian se-Jawa Tengah.</div></div>"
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
                    f"<div class='stat-box'><div class='stat-label'>Korban Jiwa (M+H+L)</div>"
                    f"<div class='stat-val'>{fmt_int(r['korban_jiwa'])}</div></div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

                if is_composite:
                    st.markdown(
                        "<div style='margin-top:0.35rem;margin-bottom:0.55rem;'>"
                        "<div style='font-size:0.75rem;color:#9c968c;margin-bottom:0.35rem;font-weight:500;'>"
                        "Komponen Indeks Komposit (skala 0–100)</div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Korban Jiwa / 100rb</span><span>{fmt_float(float(r['skor_korban']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_korban']), 100):.1f}%;background:{ACCENT_ORANGE};'></div></div></div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Rumah Rusak / 100rb</span><span>{fmt_float(float(r['skor_rusak']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_rusak']), 100):.1f}%;background:{ACCENT_AMBER};'></div></div></div>"
                        f"<div class='comp-row'><div class='comp-head'><span>Rumah Terendam / 100rb</span><span>{fmt_float(float(r['skor_terendam']), 1)}</span></div>"
                        f"<div class='comp-track'><div class='comp-fill' style='width:{min(float(r['skor_terendam']), 100):.1f}%;background:{ACCENT_TEAL};'></div></div></div>"
                        "</div>",
                        unsafe_allow_html=True,
                    )

                if not sub_reg.empty:
                    yr_counts = (
                        sub_reg.groupby(sub_reg["tanggal"].dt.year)
                        .size()
                        .reindex([2022, 2023, 2024, 2025, 2026], fill_value=0)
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
                        textfont=dict(color="#d6d1c8", size=10.5),
                        marker_line_width=0,
                    )
                    fig_mini.update_layout(
                        margin=dict(l=0, r=0, t=22, b=0),
                        title=dict(text="Kejadian Banjir per Tahun", font=dict(size=12, color="#b7b1a6")),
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
    """Tampilkan perbandingan peringkat Top-N Alternatif A dan Alternatif B berdampingan."""
    is_composite = impact_choice == COMPOSITE_OPTION
    b_metric_label = "Indeks Komposit (0–100)" if is_composite else "Dampak / 100rb"

    top_a = get_top_regions(agg, "jumlah_kejadian", top_n)
    top_b = get_top_regions(agg, "dampak_per_100k", top_n)

    set_a = set(top_a["id_kabupaten"])
    set_b = set(top_b["id_kabupaten"])
    irisan = set_a & set_b

    top_a["Status"] = top_a["id_kabupaten"].apply(
        lambda k: "Masuk A & B" if k in irisan else "Hanya Alternatif A"
    )
    top_b["Status"] = top_b["id_kabupaten"].apply(
        lambda k: "Masuk A & B" if k in irisan else "Hanya Alternatif B"
    )

    top_a.insert(0, "Peringkat", range(1, len(top_a) + 1))
    top_b.insert(0, "Peringkat", range(1, len(top_b) + 1))

    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        with st.container(border=True):
            st.markdown(
                f"<p class='card-title'>Alternatif A — Top {top_n} Jumlah Kejadian Banjir</p>"
                "<p class='card-subtitle'>Memprioritaskan wilayah dengan frekuensi kejadian tertinggi</p>",
                unsafe_allow_html=True,
            )
            st.dataframe(
                top_a[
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
                        "kejadian_per_100k": "Kejadian / 100rb",
                        "rumah_terendam": "Rumah Terendam",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

    with col_b:
        with st.container(border=True):
            st.markdown(
                f"<p class='card-title'>Alternatif B — Top {top_n} Dampak per 100.000 Penduduk</p>"
                f"<p class='card-subtitle'>Definisi aktif: {impact_choice}</p>",
                unsafe_allow_html=True,
            )
            st.dataframe(
                top_b[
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
                        "dampak_per_100k": b_metric_label,
                        "korban_jiwa": "Korban",
                        "rumah_rusak": "Rusak",
                        "rumah_terendam": "Terendam",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

    overlap_names = top_a[top_a["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_a_names = top_a[~top_a["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_b_names = top_b[~top_b["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        with st.container(border=True):
            st.badge("Irisan A & B", color="orange")
            st.markdown(", ".join(overlap_names) if overlap_names else "Tidak ada")
    with c2:
        with st.container(border=True):
            st.badge("Hanya Alternatif A", color="yellow")
            st.markdown(", ".join(only_a_names) if only_a_names else "Tidak ada")
    with c3:
        with st.container(border=True):
            st.badge("Hanya Alternatif B", color="blue")
            st.markdown(", ".join(only_b_names) if only_b_names else "Tidak ada")


def render_alternative_c_and_sensitivity(
    df_raw: pd.DataFrame,
    df_pop: pd.DataFrame,
    agg: pd.DataFrame,
    top_n: int,
    impact_choice: str,
    selected_kab: list[str],
) -> None:
    """Tampilkan evaluasi Alternatif C (alokasi merata) serta uji sensitivitas definisi dan periode."""
    n_wilayah = max(len(agg), 1)
    even_share = min(top_n, n_wilayah) / n_wilayah * 100.0

    top_a = get_top_regions(agg, "jumlah_kejadian", top_n)
    top_b = get_top_regions(agg, "dampak_per_100k", top_n)

    metrics = [
        ("Kejadian Banjir", "jumlah_kejadian"),
        ("Korban Jiwa", "korban_jiwa"),
        ("Rumah Rusak", "rumah_rusak"),
        ("Rumah Terendam", "rumah_terendam"),
    ]
    share_rows = []
    for label, col in metrics:
        total_val = float(agg[col].sum())
        share_a = float(top_a[col].sum()) / total_val * 100.0 if total_val > 0 else 0.0
        share_b = float(top_b[col].sum()) / total_val * 100.0 if total_val > 0 else 0.0
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif B (Top {top_n})", "Pangsa (%)": round(share_b, 1)})
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif A (Top {top_n})", "Pangsa (%)": round(share_a, 1)})
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif C (Merata {min(top_n, n_wilayah)}/{n_wilayah})", "Pangsa (%)": round(even_share, 1)})

    with st.container(border=True):
        st.markdown(
            f"<p class='card-title'>Evaluasi Alternatif C (Alokasi Merata) vs Prioritas Top {top_n}</p>"
            f"<p class='card-subtitle'>Alokasi merata ke {n_wilayah} wilayah hanya memberi {even_share:.1f}% porsi untuk {min(top_n, n_wilayah)} wilayah teratas, jauh di bawah konsentrasi beban aktualnya.</p>",
            unsafe_allow_html=True,
        )
        share_df = pd.DataFrame(share_rows)
        fig_share = px.bar(
            share_df,
            x="Indikator",
            y="Pangsa (%)",
            color="Pendekatan",
            barmode="group",
            text="Pangsa (%)",
            color_discrete_sequence=[ACCENT_ORANGE, ACCENT_TEAL, "#57534e"],
            labels={"Pangsa (%)": "Pangsa Beban Provinsi (%)"},
            height=350,
        )
        apply_editorial_plotly_theme(fig_share)
        fig_share.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_share.update_layout(
            margin=dict(l=10, r=20, t=20, b=10),
            yaxis_range=[0, 100],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, title=""),
        )
        st.plotly_chart(fig_share, width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown(
            f"<p class='card-title'>Matriks Sensitivitas Definisi Alternatif B (Top {top_n})</p>"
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
                {"Kabupaten/Kota": nm, "Muncul di Definisi (dari 6)": cnt}
                for nm, cnt in sorted(appearance_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            ]
        )
        st.dataframe(freq_df, width="stretch", hide_index=True)

    with st.container(border=True):
        st.markdown(
            f"<p class='card-title'>Sensitivitas Periode terhadap Tahun Berjalan 2026 (Top {top_n})</p>"
            "<p class='card-subtitle'>Menguji kestabilan peringkat saat tahun berjalan 2026 (belum penuh) dikeluarkan.</p>",
            unsafe_allow_html=True,
        )
        df_scope = df_raw[df_raw["kabupaten_display"].isin(selected_kab)].copy() if selected_kab else df_raw.copy()

        period_rows = []
        for label, years in SENSITIVITY_PERIODS.items():
            sub = df_scope if years is None else df_scope[df_scope["tanggal"].dt.year.isin(years)]
            sub_agg = aggregate_by_region(sub, df_pop, impact_choice, selected_kab)
            top_a_p = get_top_regions(sub_agg, "jumlah_kejadian", top_n)["kabupaten_bps"].tolist()
            top_b_p = get_top_regions(sub_agg, "dampak_per_100k", top_n)["kabupaten_bps"].tolist()
            period_rows.append(
                {
                    "Skenario Periode": label,
                    "Jumlah Kejadian": len(sub),
                    f"Top {top_n} Alternatif A": ", ".join(top_a_p),
                    f"Top {top_n} Alternatif B ({impact_choice})": ", ".join(top_b_p),
                }
            )
        st.dataframe(pd.DataFrame(period_rows), width="stretch", hide_index=True)


def render_jateng_cross_check(df_raw: pd.DataFrame, df_pop: pd.DataFrame) -> None:
    """Tampilkan perbandingan data banjir BNPB vs Portal Data Jateng (2022–2023)."""
    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Validasi Silang Portal Data Jateng (`data/sampel/`) vs BNPB (2022–2023)</p>"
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
) -> None:
    """Tampilkan tab Asal & Mutu Data beserta tabel ringkasan siap unduh."""
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"

    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Cakupan Wilayah", f"{df_raw['id_kabupaten'].nunique()} / {len(df_pop)}", border=True)
    q2.metric("Duplikat Dibuang", "1 baris", delta="587 → 586 bersih", delta_color="off", delta_arrow="off", border=True)
    q3.metric("Kejadian Terakhir", str(max_date), delta=f"Ditarik {PULL_DATE_LABEL}", delta_color="off", delta_arrow="off", border=True)
    q4.metric("Bulan Kosong 2026", "Jul–Sep", delta="Tahun belum penuh", delta_color="off", delta_arrow="off", border=True)

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Asal Data, Lisensi, dan Cakupan</p>"
            "<p class='card-subtitle'>Seluruh angka bersumber dari data terbuka agregat tanpa PII.</p>",
            unsafe_allow_html=True,
        )
        sources_df = pd.DataFrame(
            [
                {
                    "Dataset": "Kejadian & Dampak Banjir Jawa Tengah",
                    "Berkas Lokal": "data/bnpb_jateng_banjir.csv",
                    "Sumber": "Portal Data Bencana BNPB (gis.bnpb.go.id/databencana/tabel/pencarian.php)",
                    "Cakupan & Tanggal": f"{len(df_raw)} kejadian bersih ({min_date} s.d. {max_date}; ditarik {PULL_DATE_LABEL})",
                    "Catatan / Lisensi": "Data terbuka pemerintah. 1 baris duplikat pasti dibuang dari 587 baris mentah.",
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
                    "Cakupan & Tanggal": "35 poligon kab/kota Jawa Tengah (digenerate 2026-02-16, 112 KB)",
                    "Catatan / Lisensi": "MIT License. Seluruh 35 kode BPS & nama wilayah cocok 100%.",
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
            "<p class='card-subtitle'>Transparansi sebelum menggunakan angka untuk keputusan anggaran</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<div class='brief-list'>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_ORANGE}'></span>"
            "<div><strong>Ketidaklengkapan Tahun 2026:</strong> Data 2026 hanya memuat kejadian hingga 31 Oktober 2026 "
            "(tanpa catatan Juli–September). Gunakan uji sensitivitas tahun penuh (2022–2025) saat membandingkan tren.</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_TEAL}'></span>"
            "<div><strong>Audit Duplikasi BNPB:</strong> Dari 7 <code>kode_identitas</code> ganda, 1 duplikat pasti "
            "(Wonosobo 2023-01-04, 33 rumah terendam) dibuang dan 6 sub-kejadian sah dipertahankan.</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{ACCENT_AMBER}'></span>"
            "<div><strong>Indeks Komposit Terstandar:</strong> Karena tabel BNPB tidak menyediakan kolom pengungsi dan "
            "penjumlahan mentah didominasi 99,26% oleh rumah terendam, Alternatif B menormalkan tiap komponen per 100.000 penduduk "
            "dengan skala proporsional maksimum (<code>x / max × 100</code>).</div></div>"
            f"<div class='brief-item'><span class='brief-dot' style='background:{MUTED_STONE}'></span>"
            "<div><strong>Outlier Pencatatan Tunggal:</strong> Kota Pekalongan mencatat 2.215 rumah rusak (2024-01-10) dan "
            "Kab. Rembang 1.881 rumah rusak (2022-10-14); sensitivitasnya dapat diperiksa di tab <em>Alternatif C & Sensitivitas</em>.</div></div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.markdown(
            "<p class='card-title'>Ringkasan Agregat 35 Kabupaten/Kota</p>"
            "<p class='card-subtitle'>Siap diunduh untuk lampiran laporan atau pengolahan lanjutan</p>",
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
            "rank_a",
            "rank_b",
            "status_prioritas",
        ]
        export_df = agg_ranked[export_cols].sort_values("rank_b").rename(
            columns={
                "id_kabupaten": "kode_bps",
                "kabupaten_bps": "kabupaten_kota",
                "dampak_per_100k": "skor_alternatif_b",
                "rank_a": "peringkat_alt_a",
                "rank_b": "peringkat_alt_b",
            }
        )
        st.download_button(
            label="Unduh Tabel Ringkasan 35 Kabupaten/Kota (CSV)",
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
        initial_sidebar_state="expanded",
    )
    inject_design_system()

    bnpb_path = resolve_bnpb_path()
    if not bnpb_path.exists():
        st.error(f"Berkas data banjir BNPB tidak ditemukan di `{DATA_BNPB_PATH}`.")
        st.stop()
    if not DATA_PENDUDUK_PATH.exists():
        st.error(f"Berkas data penduduk tidak ditemukan di `{DATA_PENDUDUK_PATH}`.")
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

    with st.sidebar:
        st.markdown(
            "<div class='brand-lockup'>"
            "<div class='brand-mark'>B</div>"
            "<div><span class='brand-name'>banjir</span>"
            "<span class='brand-tag'>JATENG · K7</span></div>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.caption("PARAMETER ANALISIS")

        date_range = st.date_input(
            "Rentang tanggal",
            value=(default_start, max_date),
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
            key="filter_kab",
            help="Kosongkan untuk menampilkan seluruh 35 kabupaten/kota Jawa Tengah.",
        )

        impact_choice = st.selectbox(
            "Definisi dampak (Alternatif B)",
            options=list(IMPACT_OPTIONS.keys()),
            index=0,
            key="filter_impact",
            help=(
                "Indeks Komposit Terstandar menyetarakan skala korban jiwa, rumah rusak, "
                "dan rumah terendam per 100.000 penduduk (x / max × 100)."
            ),
        )

        top_n = st.slider(
            "Jumlah teratas (Top-N)",
            min_value=3,
            max_value=15,
            value=5,
            key="filter_top_n",
        )

        st.divider()
        with st.expander("Pembaruan Data BNPB"):
            st.caption(
                "Dashboard berjalan luring dari CSV tersimpan. "
                "Gunakan tombol ini hanya jika ingin menarik ulang data banjir dari BNPB."
            )
            if st.button("Perbarui data dari BNPB", width="stretch"):
                try:
                    if str(ROOT_DIR) not in sys.path:
                        sys.path.insert(0, str(ROOT_DIR))
                    from scripts.fetch_bnpb import simpan_jateng

                    with st.spinner("Mengambil data banjir terbaru dari gis.bnpb.go.id..."):
                        simpan_jateng(output_path=DATA_BNPB_PATH)
                    st.cache_data.clear()
                    st.success("Data banjir berhasil diperbarui dari BNPB.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal memperbarui data dari BNPB: {exc}")

        st.caption(
            f"Data kejadian per `{max_date}` · ditarik `{PULL_DATE_LABEL}` · "
            "Kelompok 7 Lab Sains Data."
        )

    mask = (df_raw["tanggal"].dt.date >= tgl_awal) & (df_raw["tanggal"].dt.date <= tgl_akhir)
    if selected_kab:
        mask &= df_raw["kabupaten_display"].isin(selected_kab)

    df_filtered = df_raw[mask].copy()

    if df_filtered.empty:
        st.warning("Tidak ada data kejadian banjir yang sesuai dengan filter yang dipilih.")
        st.stop()

    agg = aggregate_by_region(df_filtered, df_pop, impact_choice, selected_kab=selected_kab)
    agg_ranked = enrich_with_ranks_and_status(agg, top_n=top_n)

    top_b_rec = get_top_regions(agg_ranked, "dampak_per_100k", top_n)
    rt_share = float(top_b_rec["rumah_terendam"].sum()) / max(float(agg["rumah_terendam"].sum()), 1.0) * 100.0
    rr_share = float(top_b_rec["rumah_rusak"].sum()) / max(float(agg["rumah_rusak"].sum()), 1.0) * 100.0
    kj_share = float(top_b_rec["korban_jiwa"].sum()) / max(float(agg["korban_jiwa"].sum()), 1.0) * 100.0
    ev_share = float(top_b_rec["jumlah_kejadian"].sum()) / max(float(agg["jumlah_kejadian"].sum()), 1.0) * 100.0

    # Compact hero header row (Cairn Lab style)
    h_left, h_right = st.columns([3.0, 1.0], vertical_alignment="center")
    with h_left:
        st.markdown(
            "<div class='hero-title'>Prioritas Mitigasi Banjir Jawa Tengah</div>"
            f"<p class='hero-subtitle'>{len(agg_ranked)} kabupaten/kota · "
            f"{fmt_int(len(df_filtered))} kejadian banjir ({tgl_awal} s.d. {tgl_akhir}) · "
            "Perbandingan Alternatif A, B, dan C</p>",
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
                "rank_a",
                "rank_b",
                "status_prioritas",
            ]
        ].sort_values("rank_b")
        st.download_button(
            label="Unduh Ringkasan CSV",
            data=export_quick.to_csv(index=False).encode("utf-8"),
            file_name="ringkasan_prioritas_banjir_jateng.csv",
            mime="text/csv",
            width="stretch",
        )

    # 4 Bordered KPI cards with embedded quarterly sparklines (Cairn Lab signature row)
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
            f"Fasum rusak: {fmt_int(total_fasum)}."
        ),
    )

    tab_map, tab_rank, tab_sens, tab_trend, tab_data, tab_meta = st.tabs(
        [
            "Peta & Profil Wilayah",
            "Peringkat (A vs B)",
            "Alternatif C & Sensitivitas",
            "Tren & Validasi Jateng",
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
                    "<p class='card-subtitle'>Sorotan oranye menandai wilayah Top-N sesuai metrik aktif.</p>",
                    unsafe_allow_html=True,
                )
            with r_right:
                metrik_ranking = st.segmented_control(
                    "Metrik grafik peringkat",
                    options=["Alternatif B (Dampak)", "Alternatif A (Kejadian)"],
                    default="Alternatif B (Dampak)",
                    selection_mode="single",
                    required=True,
                    label_visibility="collapsed",
                )

            if metrik_ranking == "Alternatif A (Kejadian)":
                sort_col = "jumlah_kejadian"
                x_label = "Jumlah Kejadian Banjir"
            else:
                sort_col = "dampak_per_100k"
                x_label = (
                    "Indeks Komposit Terstandar (0–100)"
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
                color_discrete_map={f"Top {top_n}": ACCENT_ORANGE, "Lainnya": "#3f3b36"},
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
        render_alternative_c_and_sensitivity(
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
                    f"<p class='card-subtitle'>Cakupan data kejadian `{min_date}` s.d. `{max_date}` (2026 belum 1 tahun penuh).</p>",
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
                fillcolor="rgba(224, 109, 51, 0.16)",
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
                label="Unduh Data Banjir Terfilter (CSV)",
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
        )

    pop_year = int(df_pop["tahun"].iloc[0]) if "tahun" in df_pop.columns else "-"
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    st.caption(
        f"Sumber data: Kejadian banjir BNPB (`gis.bnpb.go.id/databencana`, per `{min_date}` s.d. `{max_date}`, "
        f"ditarik `{PULL_DATE_LABEL}`) · Penduduk {pop_source} ({pop_year}) · "
        "Batas wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT) · "
        "Pembanding banjir 2022–2023 Portal Data Jateng (`data.jatengprov.go.id`). "
        "Disusun untuk kajian akademik Kelompok 7 Lab Sains Data; bukan dokumen resmi Pemerintah Provinsi Jawa Tengah."
    )


if __name__ == "__main__":
    main()
