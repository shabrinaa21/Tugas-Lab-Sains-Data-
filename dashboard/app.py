"""
Dashboard Prioritas Wilayah Mitigasi Banjir di Jawa Tengah (2022–2026).

Membaca data kejadian banjir bersih dari CSV lokal hasil pengambilan situs BNPB,
data jumlah penduduk per kabupaten/kota (35 wilayah kode BPS), batas wilayah
GeoJSON 35 kabupaten/kota Jawa Tengah, serta data pembanding banjir Portal Data
Jateng (2022–2023) untuk membandingkan Alternatif A (frekuensi kejadian banjir),
Alternatif B (dampak banjir per 100.000 penduduk), dan Alternatif C (alokasi merata).
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir.csv"
FALLBACK_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir_longsor.csv"
DATA_PENDUDUK_PATH = ROOT_DIR / "data" / "penduduk_jateng_bps.csv"
DATA_GEOJSON_PATH = ROOT_DIR / "data" / "jateng_kabkota.geojson"
DATA_SAMPEL_DIR = ROOT_DIR / "data" / "sampel"

PULL_DATE_LABEL = "2026-11-29"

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

QUINTILE_PALETTE = ["#dbeafe", "#93c5fd", "#3b82f6", "#1d4ed8", "#1e3a8a"]

PRIORITY_STATUS_COLORS = {
    "Masuk A & B (Irisan)": "#dc2626",
    "Hanya Alternatif B": "#1d4ed8",
    "Hanya Alternatif A": "#f59e0b",
    "Di luar Top-N": "#cbd5e1",
}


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


def assign_quintile_labels(series: pd.Series, decimals: int = 1) -> tuple[pd.Series, list[str]]:
    """Kelompokkan nilai numerik ke 5 kelompok sama banyak (kuintil) untuk koroplet."""
    if len(series) < 5 or series.nunique() < 5:
        return pd.Series(dtype="object"), []

    try:
        bins = pd.qcut(series, q=5, duplicates="drop")
    except ValueError:
        return pd.Series(dtype="object"), []

    categories = list(bins.cat.categories)
    if len(categories) < 3:
        return pd.Series(dtype="object"), []

    labels: list[str] = []
    mapping: dict[Any, str] = {}
    for idx, interval in enumerate(categories):
        low = max(0.0, float(interval.left))
        high = float(interval.right)
        tag = f"K{idx + 1}: {fmt_float(low, decimals)} – {fmt_float(high, decimals)}"
        labels.append(tag)
        mapping[interval] = tag

    return bins.map(mapping).astype(str), labels


def render_map_and_profile_tab(
    agg_ranked: pd.DataFrame,
    df_filtered: pd.DataFrame,
    geojson_data: dict[str, Any] | None,
    top_n: int,
    impact_choice: str,
) -> None:
    """Tampilkan Peta Koroplet 35 Kabupaten/Kota Jawa Tengah berdampingan dengan Kartu Profil Wilayah."""
    is_composite = impact_choice == COMPOSITE_OPTION
    b_short_label = "Indeks Komposit (0–100)" if is_composite else "Dampak / 100rb Penduduk"

    map_layers = {
        "Status Prioritas (A vs B)": ("status_prioritas", "categorical", 0),
        f"Alternatif B — {b_short_label}": ("dampak_per_100k", "numeric", 1),
        "Alternatif A — Jumlah Kejadian Banjir": ("jumlah_kejadian", "numeric", 0),
        "Rumah Terendam / 100rb Penduduk": ("terendam_per_100k", "numeric", 0),
        "Korban Jiwa / 100rb Penduduk": ("korban_per_100k", "numeric", 2),
    }

    ctrl_left, ctrl_right = st.columns([2.2, 1.0])
    with ctrl_left:
        selected_layer = st.radio(
            "Lapisan peta koroplet:",
            options=list(map_layers.keys()),
            horizontal=True,
        )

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

    with ctrl_right:
        chosen_region = st.selectbox(
            "Ketik atau pilih kabupaten/kota (kartu profil):",
            options=all_region_names,
            key="selected_profile_kab",
            help="Klik poligon di peta atau pilih langsung dari daftar untuk melihat kartu profil wilayah.",
        )

    col_map, col_card = st.columns([1.65, 1.0], gap="medium")

    with col_map:
        if geojson_data is None:
            st.warning(
                f"Berkas GeoJSON batas wilayah tidak ditemukan di `{DATA_GEOJSON_PATH}`. "
                "Peta koroplet tidak dapat ditampilkan."
            )
        else:
            metric_col, layer_kind, decimals = map_layers[selected_layer]
            map_df = agg_ranked.copy()
            map_df["korban_100k_str"] = map_df["korban_per_100k"].apply(lambda v: fmt_float(v, 2))
            map_df["terendam_100k_str"] = map_df["terendam_per_100k"].apply(lambda v: fmt_float(v, 1))

            hover_data = {
                "id_kabupaten": False,
                "status_prioritas": True,
                "rank_a": True,
                "rank_b": True,
                "jumlah_kejadian": True,
                "dampak_per_100k": ":.2f",
                "korban_jiwa": ":,",
                "rumah_rusak": ":,",
                "rumah_terendam": ":,",
                "jumlah_penduduk": ":,",
            }
            labels_map = {
                "status_prioritas": "Status Prioritas",
                "rank_a": "Peringkat Alt A",
                "rank_b": "Peringkat Alt B",
                "jumlah_kejadian": "Kejadian Banjir",
                "dampak_per_100k": b_short_label,
                "korban_jiwa": "Korban Jiwa",
                "rumah_rusak": "Rumah Rusak",
                "rumah_terendam": "Rumah Terendam",
                "jumlah_penduduk": "Penduduk (2025)",
                "kelompok_kuintil": "Kelompok (Kuintil)",
            }

            used_quintile = False
            if layer_kind == "categorical":
                fig_map = px.choropleth(
                    map_df,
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
                    hover_name="kabupaten_bps",
                    hover_data=hover_data,
                    labels=labels_map,
                )
            else:
                q_series, q_labels = assign_quintile_labels(map_df[metric_col], decimals=decimals)
                if q_labels:
                    used_quintile = True
                    map_df["kelompok_kuintil"] = q_series
                    palette = QUINTILE_PALETTE[-len(q_labels) :]
                    q_color_map = dict(zip(q_labels, palette))
                    hover_data["kelompok_kuintil"] = False
                    fig_map = px.choropleth(
                        map_df,
                        geojson=geojson_data,
                        locations="id_kabupaten",
                        featureidkey="properties.id_kabupaten",
                        color="kelompok_kuintil",
                        color_discrete_map=q_color_map,
                        category_orders={"kelompok_kuintil": q_labels},
                        hover_name="kabupaten_bps",
                        hover_data=hover_data,
                        labels=labels_map,
                    )
                else:
                    fig_map = px.choropleth(
                        map_df,
                        geojson=geojson_data,
                        locations="id_kabupaten",
                        featureidkey="properties.id_kabupaten",
                        color=metric_col,
                        color_continuous_scale="Blues",
                        hover_name="kabupaten_bps",
                        hover_data=hover_data,
                        labels=labels_map,
                    )

            fig_map.update_geos(
                fitbounds="locations",
                visible=False,
                bgcolor="rgba(0,0,0,0)",
            )
            fig_map.update_traces(
                marker_line_width=0.9,
                marker_line_color="#475569",
            )
            fig_map.update_layout(
                height=520,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(
                    title=dict(text=""),
                    orientation="h",
                    yanchor="top",
                    y=-0.02,
                    xanchor="left",
                    x=0.0,
                ),
            )

            event = st.plotly_chart(
                fig_map,
                width="stretch",
                key="peta_koroplet_jateng",
                on_select="rerun",
                selection_mode="points",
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

            if layer_kind == "categorical":
                legend_note = (
                    f"Menampilkan posisi Top {top_n} pada kedua pendekatan: merah = masuk A & B, "
                    "biru = hanya Alternatif B, kuning = hanya Alternatif A."
                )
            elif used_quintile:
                legend_note = (
                    "Klasifikasi 5 kelompok sama banyak (kuintil) · warna lebih gelap = nilai lebih tinggi. "
                    "Klik wilayah di peta untuk memperbarui kartu profil."
                )
            else:
                legend_note = (
                    "Skala warna kontinu · warna lebih gelap = nilai lebih tinggi. "
                    "Klik wilayah di peta untuk memperbarui kartu profil."
                )

            st.caption(
                f"{legend_note}  \n"
                "Sumber: BNPB (`gis.bnpb.go.id`), Penduduk 2025 (Kepmendagri/BPS), "
                "Batas Wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT)."
            )

    with col_card:
        row_sel = agg_ranked[agg_ranked["kabupaten_bps"] == chosen_region]
        if row_sel.empty:
            st.info("Pilih kabupaten/kota untuk melihat kartu profilnya.")
            return

        r = row_sel.iloc[0]
        n_wil = len(agg_ranked)
        status = str(r["status_prioritas"])

        with st.container(border=True):
            st.markdown(f"### {r['kabupaten_bps']}")
            st.caption(
                f"Kode BPS `{r['id_kabupaten']}` · Penduduk 2025: **{fmt_int(r['jumlah_penduduk'])} jiwa**"
            )

            if status == "Masuk A & B (Irisan)":
                st.error(f"**Status Prioritas (Top {top_n}):** {status}")
            elif status == "Hanya Alternatif B":
                st.info(f"**Status Prioritas (Top {top_n}):** {status}")
            elif status == "Hanya Alternatif A":
                st.warning(f"**Status Prioritas (Top {top_n}):** {status}")
            else:
                st.caption(f"Status Prioritas (Top {top_n}): {status}")

            p1, p2 = st.columns(2)
            p1.metric("Peringkat Alt A", f"#{int(r['rank_a'])} / {n_wil}")
            p2.metric("Peringkat Alt B", f"#{int(r['rank_b'])} / {n_wil}")

            m1, m2 = st.columns(2)
            m1.metric("Kejadian Banjir", fmt_int(r["jumlah_kejadian"]))
            m2.metric(
                "Skor Alt B",
                fmt_float(float(r["dampak_per_100k"]), 2),
                help=b_short_label,
            )

            m3, m4 = st.columns(2)
            m3.metric("Rumah Terendam", fmt_int(r["rumah_terendam"]))
            m4.metric("Rumah Rusak", fmt_int(r["rumah_rusak"]))

            m5, m6 = st.columns(2)
            m5.metric(
                "Korban Jiwa (M+H+L)",
                fmt_int(r["korban_jiwa"]),
                help=(
                    f"Meninggal: {fmt_int(r['meninggal'])}, "
                    f"Hilang: {fmt_int(r['hilang'])}, "
                    f"Terluka: {fmt_int(r['terluka'])}"
                ),
            )
            m6.metric("Fasum Rusak", fmt_int(r["fasum_rusak"]))

            tot_prov_k = max(int(agg_ranked["jumlah_kejadian"].sum()), 1)
            tot_prov_rt = max(int(agg_ranked["rumah_terendam"].sum()), 1)
            tot_prov_rr = max(int(agg_ranked["rumah_rusak"].sum()), 1)
            st.caption(
                f"Pangsa beban provinsi: **{r['jumlah_kejadian'] / tot_prov_k * 100:.1f}%** kejadian · "
                f"**{r['rumah_terendam'] / tot_prov_rt * 100:.1f}%** rumah terendam · "
                f"**{r['rumah_rusak'] / tot_prov_rr * 100:.1f}%** rumah rusak."
            )

            if is_composite:
                st.caption(
                    f"Komponen Indeks (skala 0–100): Korban `{fmt_float(float(r['skor_korban']), 1)}` · "
                    f"Rusak `{fmt_float(float(r['skor_rusak']), 1)}` · "
                    f"Terendam `{fmt_float(float(r['skor_terendam']), 1)}`."
                )

            sub_reg = df_filtered[df_filtered["id_kabupaten"] == r["id_kabupaten"]].copy()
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
                    height=170,
                    color_discrete_sequence=["#2563eb"],
                )
                fig_mini.update_traces(textposition="outside")
                fig_mini.update_layout(
                    margin=dict(l=0, r=0, t=22, b=0),
                    title=dict(text="Kejadian Banjir per Tahun", font=dict(size=13)),
                    xaxis_title="",
                    yaxis_title="",
                    yaxis=dict(showticklabels=False, range=[0, max(int(yr_counts["Kejadian"].max()) * 1.28, 1)]),
                )
                st.plotly_chart(fig_mini, width="stretch", config={"displayModeBar": False})

                top_events = (
                    sub_reg.sort_values(
                        by=["rumah_terendam", "rumah_rusak", "korban_jiwa"],
                        ascending=False,
                    )
                    .head(3)
                    .copy()
                )
                top_events["Tanggal"] = top_events["tanggal"].dt.strftime("%Y-%m-%d")
                st.markdown("**3 Kejadian Banjir Berdampak Terbesar:**")
                st.dataframe(
                    top_events[
                        ["Tanggal", "rumah_terendam", "rumah_rusak", "korban_jiwa"]
                    ].rename(
                        columns={
                            "rumah_terendam": "Terendam",
                            "rumah_rusak": "Rusak",
                            "korban_jiwa": "Korban",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )
            else:
                st.caption("Tidak ada kejadian banjir pada rentang tanggal terpilih.")


def render_comparison_section(agg: pd.DataFrame, top_n: int, impact_choice: str) -> None:
    """Tampilkan perbandingan peringkat Top-N Alternatif A dan Alternatif B berdampingan."""
    is_composite = impact_choice == COMPOSITE_OPTION
    b_metric_label = "Indeks Komposit (0–100)" if is_composite else "Dampak / 100rb"

    st.subheader(f"Perbandingan Alternatif A vs Alternatif B (Top {top_n} Banjir)")
    st.caption(
        "Alternatif A memprioritaskan frekuensi kejadian banjir terbanyak; "
        f"Alternatif B memprioritaskan dampak banjir per 100.000 penduduk ({impact_choice})."
    )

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

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"**Alternatif A — Top {top_n} Jumlah Kejadian Banjir**")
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
                    "jumlah_kejadian": "Kejadian Banjir",
                    "kejadian_per_100k": "Kejadian / 100rb",
                    "rumah_terendam": "Rumah Terendam",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    with col_b:
        st.markdown(f"**Alternatif B — Top {top_n} ({impact_choice})**")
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
                    "korban_jiwa": "Korban Jiwa",
                    "rumah_rusak": "Rumah Rusak",
                    "rumah_terendam": "Rumah Terendam",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    overlap_names = top_a[top_a["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_a_names = top_a[~top_a["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()
    only_b_names = top_b[~top_b["id_kabupaten"].isin(irisan)]["kabupaten_bps"].tolist()

    c1, c2, c3 = st.columns(3)
    c1.info(
        "**Masuk di Kedua Pendekatan (Irisan A & B):**\n"
        + (", ".join(overlap_names) if overlap_names else "Tidak ada")
    )
    c2.warning(
        "**Hanya di Alternatif A (Frekuensi Tinggi):**\n"
        + (", ".join(only_a_names) if only_a_names else "Tidak ada")
    )
    c3.success(
        "**Hanya di Alternatif B (Dampak / 100rb Tinggi):**\n"
        + (", ".join(only_b_names) if only_b_names else "Tidak ada")
    )


def render_alternative_c_and_sensitivity(
    df_raw: pd.DataFrame,
    df_pop: pd.DataFrame,
    agg: pd.DataFrame,
    top_n: int,
    impact_choice: str,
    selected_kab: list[str],
) -> None:
    """Tampilkan evaluasi Alternatif C (alokasi merata) serta uji sensitivitas definisi dan periode."""
    st.subheader(f"Evaluasi Alternatif C (Alokasi Merata) vs Prioritas Top {top_n} Banjir")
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
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif A (Top {top_n})", "Pangsa (%)": round(share_a, 1)})
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif B (Top {top_n})", "Pangsa (%)": round(share_b, 1)})
        share_rows.append({"Indikator": label, "Pendekatan": f"Alternatif C (Merata {min(top_n, n_wilayah)}/{n_wilayah})", "Pangsa (%)": round(even_share, 1)})

    share_df = pd.DataFrame(share_rows)
    fig_share = px.bar(
        share_df,
        x="Indikator",
        y="Pangsa (%)",
        color="Pendekatan",
        barmode="group",
        text="Pangsa (%)",
        labels={"Pangsa (%)": "Pangsa Beban Provinsi (%)"},
        height=360,
    )
    fig_share.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_share.update_layout(margin=dict(l=10, r=20, t=20, b=20), yaxis_range=[0, 100])
    st.plotly_chart(fig_share, width="stretch")
    st.caption(
        f"Jika anggaran dibagi rata ke seluruh {n_wilayah} wilayah (Alternatif C), {min(top_n, n_wilayah)} wilayah "
        f"hanya menerima **{even_share:.1f}%** porsi. Grafik menunjukkan seberapa besar konsentrasi kejadian dan "
        "dampak banjir yang berhasil ditargetkan oleh Top-N Alternatif A dan Alternatif B."
    )

    st.divider()
    st.subheader(f"Matriks Sensitivitas Definisi Alternatif B (Top {top_n})")
    st.caption(
        "Membandingkan daftar Top-N pada seluruh variasi definisi indikator dampak banjir. "
        "Penjumlahan mentah yang menyertakan `rumah_terendam` didominasi >99% oleh jumlah rumah terendam "
        "sehingga menekan bobot korban jiwa dan kerusakan rumah."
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

    st.divider()
    st.subheader(f"Sensitivitas Periode terhadap Tahun Berjalan 2026 (Top {top_n})")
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
    st.subheader("Validasi Silang Portal Data Jateng (`data/sampel/`) vs BNPB (Banjir 2022–2023)")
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

    tahun_cek = st.radio("Lihat detail per kabupaten/kota untuk tahun banjir:", options=[2022, 2023], horizontal=True)
    detail = comp[comp["Tahun"] == tahun_cek].sort_values(
        by=["Jateng Rumah Rusak", "BNPB Rumah Terendam"], ascending=False
    )
    st.dataframe(detail.rename(columns={"kabupaten_bps": "Kabupaten/Kota"}), width="stretch", hide_index=True)
    st.caption(
        "Catatan: Dataset Portal Data Jateng (`2022 Data Banjir.csv` & `2023 Data Banjir.csv`) memetakan seluruh 35 "
        "kabupaten/kota secara khusus untuk bencana banjir, tetapi hanya tersedia untuk tahun 2022–2023 dan tidak "
        "memuat jumlah korban jiwa/terdampak."
    )


def render_provenance_and_quality_tab(
    df_raw: pd.DataFrame,
    df_pop: pd.DataFrame,
    agg_ranked: pd.DataFrame,
    min_date: date,
    max_date: date,
) -> None:
    """Tampilkan tab Asal & Mutu Data beserta tabel ringkasan siap unduh."""
    st.subheader("Asal Data, Lisensi, dan Cakupan")

    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    sources_df = pd.DataFrame(
        [
            {
                "Dataset": "Kejadian & Dampak Banjir Jawa Tengah",
                "Berkas Lokal": "data/bnpb_jateng_banjir.csv",
                "Sumber": "Portal Data Bencana BNPB (gis.bnpb.go.id/databencana/tabel/pencarian.php)",
                "Cakupan & Tanggal": f"{len(df_raw)} kejadian bersih ({min_date} s.d. {max_date}; ditarik {PULL_DATE_LABEL})",
                "Catatan / Lisensi": "Data terbuka pemerintah (agregat kejadian). 1 baris duplikat pasti dibuang dari 587 baris mentah.",
            },
            {
                "Dataset": "Jumlah Penduduk 35 Kabupaten/Kota (2025)",
                "Berkas Lokal": "data/penduduk_jateng_bps.csv",
                "Sumber": pop_source,
                "Cakupan & Tanggal": f"{len(df_pop)} kabupaten/kota, kode wilayah BPS 3301–3376 (tahun referensi 2025)",
                "Catatan / Lisensi": "Perlu verifikasi lanjutan langsung ke publikasi primer BPS/Dukcapil (dicatat di 01-riset/audit-proyek.md).",
            },
            {
                "Dataset": "Batas Wilayah Kabupaten/Kota Jawa Tengah",
                "Berkas Lokal": "data/jateng_kabkota.geojson",
                "Sumber": "AlfianAliM/Indonesia-GeoJSON via Laravel Nusa / Peta Nusa v1.0 (Kepmendagri No. 300.2.2-2138 Tahun 2025)",
                "Cakupan & Tanggal": "35 poligon kab/kota Jawa Tengah (digenerate 2026-02-16, 112 KB)",
                "Catatan / Lisensi": "MIT License. Seluruh 35 kode BPS & nama wilayah cocok 100% dengan data penduduk.",
            },
            {
                "Dataset": "Pembanding Kerusakan Banjir Portal Jateng",
                "Berkas Lokal": "data/sampel/2022 Data Banjir.csv & 2023 Data Banjir.csv",
                "Sumber": "Portal Data Provinsi Jawa Tengah (data.jatengprov.go.id)",
                "Cakupan & Tanggal": "35 kabupaten/kota, khusus banjir tahun 2022–2023",
                "Catatan / Lisensi": "Digunakan sebagai validasi silang kerusakan rumah; tidak memuat jumlah korban jiwa.",
            },
        ]
    )
    st.dataframe(sources_df, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Ringkasan Mutu Data & Batasan Metodologi")

    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Cakupan Wilayah", f"{df_raw['id_kabupaten'].nunique()} / {len(df_pop)}")
    q2.metric("Duplikat Pasti Dibuang", "1 baris", help="Dari 587 baris banjir mentah → 586 baris bersih.")
    q3.metric("Kejadian Terakhir", str(max_date), help=f"Tanggal penarikan dari BNPB: {PULL_DATE_LABEL}")
    q4.metric("Bulan Kosong 2026", "Jul–Sep", help="Pada data 2026 yang tersedia, tidak ada catatan banjir pada Juli–September 2026.")

    with st.container(border=True):
        st.markdown(
            """
            **Hal-hal penting yang perlu diketahui sebelum membaca angka:**
            1. **Ketidaklengkapan Tahun 2026**: Data banjir 2026 hanya mencakup kejadian hingga **31 Oktober 2026** (ditarik 29 November 2026) dan belum satu tahun penuh. Gunakan tabel *Sensitivitas Periode* (tab **Alternatif C & Sensitivitas**) untuk melihat peringkat tahun penuh `2022–2025`.
            2. **Audit Duplikasi BNPB**: Pemeriksaan 7 `kode_identitas` ganda menemukan **1 duplikat pasti** (`3307 101 2023 01 04 1`, Kab. Wonosobo `2023-01-04`, `rumah_terendam = 33`) yang telah dibersihkan, sementara 6 pasangan lain dipertahankan karena merekam kecamatan/dampak berbeda pada hari yang sama.
            3. **Definisi Dampak Alternatif B**: Tabel pencarian BNPB tidak menyediakan kolom *jumlah korban terdampak/mengungsi*. Dampak diukur dari **korban jiwa (`meninggal + hilang + terluka`), `rumah_rusak`, dan `rumah_terendam`** per 100.000 penduduk. Karena `rumah_terendam` menyumbang **99,26%** dari penjumlahan mentah, **Indeks Komposit Terstandar** memakai rata-rata skala proporsional terhadap maksimum (`x / max × 100`) agar ketiga dimensi seimbang.
            4. **Outlier Pencatatan Tunggal**: Kota Pekalongan mencatat `2.215 rumah_rusak` pada satu kejadian (`2024-01-10`) dan Kab. Rembang `1.881 rumah_rusak` (`2022-10-14`). Uji sensitivitas di tab **Alternatif C & Sensitivitas** menunjukkan pengaruh outlier tersebut terhadap peringkat.
            5. **Catatan Sumber Penduduk**: Data penduduk 2025 mengacu Kepmendagri No. 300.2.2-2138 Tahun 2025 yang terkompilasi lewat Wikipedia; verifikasi langsung ke publikasi primer BPS/Dukcapil tetap menjadi catatan terbuka tim.
            """
        )

    st.divider()
    st.subheader("Unduh Ringkasan Agregat 35 Kabupaten/Kota")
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
    )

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

    st.title("Peta & Prioritas Wilayah Mitigasi Banjir Jawa Tengah")
    st.caption(
        f"**35 kabupaten/kota · {len(df_raw)} kejadian banjir bersih · "
        f"data kejadian per `{max_date}` · ditarik `{PULL_DATE_LABEL}`**"
    )
    st.markdown(
        "Analisis perbandingan **Alternatif A** (jumlah kejadian banjir terbanyak), "
        "**Alternatif B** (dampak banjir per 100.000 penduduk), dan **Alternatif C** (alokasi merata) "
        "untuk menetapkan 5 kabupaten/kota prioritas mitigasi banjir sebelum penyusunan anggaran."
    )

    with st.sidebar:
        st.header("Filter Analisis Banjir")
        date_range = st.date_input(
            "Rentang tanggal",
            value=(default_start, max_date),
            min_value=min_date,
            max_value=max_date,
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
            help="Kosongkan untuk menampilkan seluruh 35 kabupaten/kota di Jawa Tengah.",
        )

        metrik_ranking = st.radio(
            "Metrik ranking grafik batang",
            options=["Jumlah kejadian banjir", "Dampak banjir per 100.000 penduduk"],
            index=1,
        )

        impact_choice = st.selectbox(
            "Definisi dampak (Alternatif B)",
            options=list(IMPACT_OPTIONS.keys()),
            index=0,
            help=(
                "Tabel BNPB tidak menyediakan kolom jumlah korban terdampak/mengungsi. "
                "Indeks Komposit Terstandar menyetarakan skala korban jiwa, rumah rusak, "
                "dan rumah terendam per 100.000 penduduk (x / max × 100) agar rumah terendam "
                "tidak mendominasi skor secara sepihak."
            ),
        )

        top_n = st.slider("Jumlah teratas (Top-N)", min_value=3, max_value=15, value=5)

        st.divider()
        with st.expander("Pembaruan Data BNPB (Opsional)"):
            st.caption(
                "Dashboard berjalan luring dari CSV banjir tersimpan. "
                "Gunakan tombol ini hanya jika ingin menarik ulang data banjir terbaru dari situs BNPB."
            )
            if st.button("Perbarui data banjir dari BNPB"):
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

    mask = (df_raw["tanggal"].dt.date >= tgl_awal) & (df_raw["tanggal"].dt.date <= tgl_akhir)
    if selected_kab:
        mask &= df_raw["kabupaten_display"].isin(selected_kab)

    df_filtered = df_raw[mask].copy()

    if df_filtered.empty:
        st.warning("Tidak ada data kejadian banjir yang sesuai dengan filter yang dipilih.")
        st.stop()

    total_kejadian = len(df_filtered)
    total_rusak = int(df_filtered["rumah_rusak"].sum())
    total_terendam = int(df_filtered["rumah_terendam"].sum())
    total_korban = int(df_filtered["korban_jiwa"].sum())
    total_fasum = int(df_filtered["fasum_rusak"].sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Kejadian Banjir", fmt_int(total_kejadian))
    k2.metric("Rumah Rusak", fmt_int(total_rusak))
    k3.metric("Rumah Terendam", fmt_int(total_terendam))
    k4.metric(
        "Korban Jiwa (M+H+L)",
        fmt_int(total_korban),
        help=(
            f"Meninggal: {fmt_int(int(df_filtered['meninggal'].sum()))}, "
            f"Hilang: {fmt_int(int(df_filtered['hilang'].sum()))}, "
            f"Terluka: {fmt_int(int(df_filtered['terluka'].sum()))}. "
            f"Fasum rusak: {fmt_int(total_fasum)}."
        ),
    )

    agg = aggregate_by_region(df_filtered, df_pop, impact_choice, selected_kab=selected_kab)
    agg_ranked = enrich_with_ranks_and_status(agg, top_n=top_n)

    top_b_rec = get_top_regions(
        compute_impact_columns(agg, COMPOSITE_OPTION), "dampak_per_100k", top_n
    )
    top_a_rec = get_top_regions(agg, "jumlah_kejadian", top_n)
    irisan_rec = [
        nm
        for nm in top_b_rec["kabupaten_bps"].tolist()
        if nm in set(top_a_rec["kabupaten_bps"])
    ]
    rt_share = (
        float(top_b_rec["rumah_terendam"].sum()) / max(float(agg["rumah_terendam"].sum()), 1.0) * 100.0
    )
    rr_share = (
        float(top_b_rec["rumah_rusak"].sum()) / max(float(agg["rumah_rusak"].sum()), 1.0) * 100.0
    )
    kj_share = (
        float(top_b_rec["korban_jiwa"].sum()) / max(float(agg["korban_jiwa"].sum()), 1.0) * 100.0
    )
    even_pct = min(top_n, max(len(agg), 1)) / max(len(agg), 1) * 100.0

    st.info(
        f"**Temuan & Rekomendasi Utama (Alternatif B — {COMPOSITE_OPTION}, Top {top_n}):** "
        + ", ".join(top_b_rec["kabupaten_bps"].tolist())
        + f". Mencakup **{rt_share:.1f}%** rumah terendam, **{rr_share:.1f}%** rumah rusak, dan **{kj_share:.1f}%** "
        f"korban jiwa hanya dari **{even_pct:.1f}%** wilayah (jauh lebih tepat sasaran dibanding Alternatif C / merata)."
        + (
            f" **Irisan kuat A & B:** {', '.join(irisan_rec)}."
            if irisan_rec
            else ""
        )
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
        st.subheader("Peringkat Kabupaten/Kota")
        if metrik_ranking == "Jumlah kejadian banjir":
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
            color_discrete_map={f"Top {top_n}": "#d62728", "Lainnya": "#7f9bb3"},
            hover_data={
                "jumlah_kejadian": True,
                "korban_jiwa": ":,",
                "rumah_rusak": ":,",
                "rumah_terendam": ":,",
                "dampak_per_100k": ":.2f",
                "jumlah_penduduk": ":,",
                "Kategori": False,
            },
            labels={"kabupaten_bps": "Kabupaten/Kota", sort_col: x_label},
            height=max(460, 22 * len(chart_plot)),
        )
        fig_rank.update_layout(
            legend_title_text="",
            margin=dict(l=10, r=20, t=20, b=20),
        )
        st.plotly_chart(fig_rank, width="stretch")

        st.divider()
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
        st.subheader("Tren Kejadian Banjir")
        resolusi = st.radio(
            "Resolusi waktu",
            options=["Per Tahun", "Per Bulan"],
            horizontal=True,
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

        fig_trend = px.line(
            trend_df,
            x="periode",
            y="jumlah",
            markers=True,
            labels={"periode": "Periode", "jumlah": "Jumlah Kejadian Banjir"},
            color_discrete_sequence=["#1f77b4"],
        )
        fig_trend.update_layout(margin=dict(l=10, r=20, t=20, b=20))
        st.plotly_chart(fig_trend, width="stretch")
        st.caption(
            f"Catatan kualitas data: Data banjir pada berkas ini mencakup rentang `{min_date}` s.d. `{max_date}` "
            f"(ditarik pada `{PULL_DATE_LABEL}`). Tahun 2026 belum mencakup 1 tahun penuh sehingga perbandingan antar-tahun "
            "perlu melihat uji sensitivitas tahun penuh (2022–2025) di tab **Alternatif C & Sensitivitas**."
        )

        st.divider()
        render_jateng_cross_check(df_raw, df_pop)

    with tab_data:
        st.subheader("Data Kejadian Banjir Terfilter")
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

    st.divider()
    pop_year = int(df_pop["tahun"].iloc[0]) if "tahun" in df_pop.columns else "-"
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    st.caption(
        f"**Data:** Kejadian banjir BNPB (`gis.bnpb.go.id/databencana`, per `{min_date}` s.d. `{max_date}`, "
        f"ditarik `{PULL_DATE_LABEL}`) · Penduduk {pop_source} ({pop_year}) · "
        "Batas wilayah `AlfianAliM/Indonesia-GeoJSON` (Kepmendagri 2025, MIT) · "
        "Pembanding banjir 2022–2023 Portal Data Jateng (`data.jatengprov.go.id`). "
        "Angka berasal dari data terbuka per tanggal tertera beserta batasannya; disusun untuk kajian akademik "
        "Kelompok 7 Lab Sains Data dan bukan dokumen resmi Pemerintah Provinsi Jawa Tengah."
    )


if __name__ == "__main__":
    main()
