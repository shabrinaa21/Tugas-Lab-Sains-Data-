"""
Dashboard Prioritas Wilayah Mitigasi Banjir dan Tanah Longsor di Jawa Tengah (2022–2026).

Membaca data kejadian bencana dari CSV lokal hasil pengambilan situs BNPB dan
data jumlah penduduk per kabupaten/kota dari BPS Provinsi Jawa Tengah untuk
membandingkan Alternatif A (frekuensi kejadian) dan Alternatif B (dampak per
100.000 penduduk).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_BNPB_PATH = ROOT_DIR / "data" / "bnpb_jateng_banjir_longsor.csv"
FALLBACK_BNPB_PATH = ROOT_DIR / "bnpb_jateng_banjir_longsor.csv"
DATA_PENDUDUK_PATH = ROOT_DIR / "data" / "penduduk_jateng_bps.csv"

NUMERIC_COLS = [
    "meninggal",
    "hilang",
    "terluka",
    "rumah_rusak",
    "rumah_terendam",
    "fasum_rusak",
]

IMPACT_OPTIONS = {
    "Korban + Rumah Rusak + Rumah Terendam": (
        "meninggal + hilang + terluka + rumah_rusak + rumah_terendam"
    ),
    "Korban + Rumah Rusak": "meninggal + hilang + terluka + rumah_rusak",
    "Rumah Terdampak (Rusak + Terendam)": "rumah_rusak + rumah_terendam",
    "Rumah Rusak Saja": "rumah_rusak",
    "Korban Jiwa (Meninggal + Hilang + Terluka)": "meninggal + hilang + terluka",
}


def resolve_bnpb_path() -> Path:
    """Kembalikan lokasi berkas CSV BNPB yang tersedia."""
    if DATA_BNPB_PATH.exists():
        return DATA_BNPB_PATH
    return FALLBACK_BNPB_PATH


@st.cache_data
def load_bencana(csv_path: str) -> pd.DataFrame:
    """Muat dan bersihkan data kejadian bencana BNPB dari CSV."""
    df = pd.read_csv(csv_path, dtype={"id_kabupaten": str, "kode_identitas": str})
    df["id_kabupaten"] = df["id_kabupaten"].astype(str).str.strip()
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    df = df.dropna(subset=["tanggal"]).copy()

    df["kejadian"] = df["kejadian"].astype(str).str.strip().str.upper()
    df["kabupaten_norm"] = df["kabupaten"].astype(str).str.strip().str.title()
    df["provinsi"] = df["provinsi"].astype(str).str.strip().str.upper()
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


def compute_impact_series(df: pd.DataFrame, impact_choice: str) -> pd.Series:
    """Hitung nilai dampak sesuai pilihan definisi indikator Alternatif B."""
    if impact_choice == "Korban + Rumah Rusak + Rumah Terendam":
        return df["korban_jiwa"] + df["rumah_rusak"] + df["rumah_terendam"]
    if impact_choice == "Korban + Rumah Rusak":
        return df["korban_jiwa"] + df["rumah_rusak"]
    if impact_choice == "Rumah Terdampak (Rusak + Terendam)":
        return df["rumah_rusak"] + df["rumah_terendam"]
    if impact_choice == "Rumah Rusak Saja":
        return df["rumah_rusak"]
    return df["korban_jiwa"]


def aggregate_by_region(
    df_filtered: pd.DataFrame,
    df_pop: pd.DataFrame,
    impact_choice: str,
) -> pd.DataFrame:
    """Agregasi data bencana per kabupaten/kota dan gabungkan dengan data penduduk BPS."""
    work = df_filtered.copy()
    work["dampak_terpilih"] = compute_impact_series(work, impact_choice)

    agg = (
        work.groupby("id_kabupaten", as_index=False)
        .agg(
            jumlah_kejadian=("kejadian", "size"),
            kejadian_banjir=("kejadian", lambda s: int((s == "BANJIR").sum())),
            kejadian_longsor=("kejadian", lambda s: int((s == "TANAH LONGSOR").sum())),
            meninggal=("meninggal", "sum"),
            hilang=("hilang", "sum"),
            terluka=("terluka", "sum"),
            korban_jiwa=("korban_jiwa", "sum"),
            rumah_rusak=("rumah_rusak", "sum"),
            rumah_terendam=("rumah_terendam", "sum"),
            fasum_rusak=("fasum_rusak", "sum"),
            total_dampak=("dampak_terpilih", "sum"),
        )
    )

    merged = df_pop.merge(agg, on="id_kabupaten", how="inner")
    merged["dampak_per_100k"] = (
        merged["total_dampak"] / merged["jumlah_penduduk"] * 100_000
    ).round(2)
    merged["kejadian_per_100k"] = (
        merged["jumlah_kejadian"] / merged["jumlah_penduduk"] * 100_000
    ).round(2)
    return merged


def render_comparison_section(agg: pd.DataFrame, top_n: int, impact_choice: str) -> None:
    """Tampilkan perbandingan peringkat Top-N Alternatif A dan Alternatif B berdampingan."""
    st.subheader(f"Perbandingan Alternatif A vs Alternatif B (Top {top_n})")
    st.caption(
        "Alternatif A memprioritaskan frekuensi kejadian terbanyak; "
        f"Alternatif B memprioritaskan dampak per 100.000 penduduk ({impact_choice})."
    )

    top_a = (
        agg.sort_values(
            by=["jumlah_kejadian", "total_dampak", "kabupaten_bps"],
            ascending=[False, False, True],
        )
        .head(top_n)
        .copy()
    )
    top_b = (
        agg.sort_values(
            by=["dampak_per_100k", "total_dampak", "kabupaten_bps"],
            ascending=[False, False, True],
        )
        .head(top_n)
        .copy()
    )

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
        st.markdown(f"**Alternatif A — Top {top_n} Jumlah Kejadian**")
        st.dataframe(
            top_a[
                [
                    "Peringkat",
                    "kabupaten_bps",
                    "jumlah_kejadian",
                    "kejadian_banjir",
                    "kejadian_longsor",
                    "Status",
                ]
            ].rename(
                columns={
                    "kabupaten_bps": "Kabupaten/Kota",
                    "jumlah_kejadian": "Total Kejadian",
                    "kejadian_banjir": "Banjir",
                    "kejadian_longsor": "Longsor",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with col_b:
        st.markdown(f"**Alternatif B — Top {top_n} Dampak per 100.000 Penduduk**")
        st.dataframe(
            top_b[
                [
                    "Peringkat",
                    "kabupaten_bps",
                    "dampak_per_100k",
                    "total_dampak",
                    "jumlah_penduduk",
                    "Status",
                ]
            ].rename(
                columns={
                    "kabupaten_bps": "Kabupaten/Kota",
                    "dampak_per_100k": "Dampak / 100rb",
                    "total_dampak": "Total Dampak",
                    "jumlah_penduduk": "Penduduk",
                }
            ),
            use_container_width=True,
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


def main() -> None:
    """Jalankan aplikasi Streamlit dashboard mitigasi bencana Jawa Tengah."""
    st.set_page_config(
        page_title="Prioritas Mitigasi Bencana Jawa Tengah",
        page_icon="🌊",
        layout="wide",
    )

    st.title("Prioritas Wilayah Mitigasi Banjir & Tanah Longsor di Jawa Tengah")
    st.markdown(
        "Analisis perbandingan **Alternatif A** (jumlah kejadian terbanyak) dan "
        "**Alternatif B** (dampak per 100.000 penduduk) untuk mendukung penetapan "
        "5 kabupaten/kota prioritas mitigasi sebelum penyusunan anggaran."
    )

    bnpb_path = resolve_bnpb_path()
    if not bnpb_path.exists():
        st.error(f"Berkas data BNPB tidak ditemukan di `{DATA_BNPB_PATH}`.")
        st.stop()
    if not DATA_PENDUDUK_PATH.exists():
        st.error(f"Berkas data penduduk BPS tidak ditemukan di `{DATA_PENDUDUK_PATH}`.")
        st.stop()

    df_raw = load_bencana(str(bnpb_path))
    df_pop = load_penduduk(str(DATA_PENDUDUK_PATH))

    # Gabungkan nama resmi BPS ke data transaksi agar konsisten (mis. Kab. vs Kota)
    pop_lookup = df_pop.set_index("id_kabupaten")["kabupaten_bps"].to_dict()
    df_raw["kabupaten_display"] = df_raw["id_kabupaten"].map(pop_lookup).fillna(
        df_raw["kabupaten_norm"]
    )

    min_date = df_raw["tanggal"].min().date()
    max_date = df_raw["tanggal"].max().date()
    default_start = max(min_date, date(2022, 1, 1))

    with st.sidebar:
        st.header("Filter Analisis")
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

        jenis_opsi = sorted(df_raw["kejadian"].unique().tolist())
        selected_jenis = st.multiselect(
            "Jenis bencana",
            options=jenis_opsi,
            default=jenis_opsi,
        )

        kab_opsi = sorted(df_pop["kabupaten_bps"].unique().tolist())
        selected_kab = st.multiselect(
            "Kabupaten/kota",
            options=kab_opsi,
            default=[],
            help="Kosongkan untuk menampilkan seluruh 35 kabupaten/kota di Jawa Tengah.",
        )

        metrik_ranking = st.radio(
            "Metrik ranking grafik utama",
            options=["Jumlah kejadian", "Dampak per 100.000 penduduk"],
            index=0,
        )

        impact_choice = st.selectbox(
            "Definisi dampak (Alternatif B)",
            options=list(IMPACT_OPTIONS.keys()),
            index=0,
            help=(
                "Tabel BNPB tidak menyediakan kolom korban terdampak/mengungsi, "
                "sehingga indikator dampak dihitung dari kolom yang tersedia."
            ),
        )

        top_n = st.slider("Jumlah teratas (Top-N)", min_value=3, max_value=15, value=5)

        st.divider()
        with st.expander("Pembaruan Data BNPB (Opsional)"):
            st.caption(
                "Dashboard berjalan luring dari CSV tersimpan. "
                "Gunakan tombol ini hanya jika ingin menarik ulang data terbaru dari situs BNPB."
            )
            if st.button("Perbarui data dari BNPB"):
                try:
                    if str(ROOT_DIR) not in sys.path:
                        sys.path.insert(0, str(ROOT_DIR))
                    from scripts.fetch_bnpb import simpan_jateng

                    with st.spinner("Mengambil data terbaru dari gis.bnpb.go.id..."):
                        simpan_jateng(output_path=DATA_BNPB_PATH)
                    st.cache_data.clear()
                    st.success("Data berhasil diperbarui dari BNPB.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal memperbarui data dari BNPB: {exc}")

    mask = (
        (df_raw["tanggal"].dt.date >= tgl_awal)
        & (df_raw["tanggal"].dt.date <= tgl_akhir)
        & (df_raw["kejadian"].isin(selected_jenis))
    )
    if selected_kab:
        mask &= df_raw["kabupaten_display"].isin(selected_kab)

    df_filtered = df_raw[mask].copy()

    if df_filtered.empty:
        st.warning("Tidak ada data kejadian yang sesuai dengan filter yang dipilih.")
        st.stop()

    # Kartu ringkasan
    total_kejadian = len(df_filtered)
    total_rusak = int(df_filtered["rumah_rusak"].sum())
    total_terendam = int(df_filtered["rumah_terendam"].sum())
    total_korban = int(df_filtered["korban_jiwa"].sum())
    total_fasum = int(df_filtered["fasum_rusak"].sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Kejadian", f"{total_kejadian:,}".replace(",", "."))
    k2.metric("Rumah Rusak", f"{total_rusak:,}".replace(",", "."))
    k3.metric("Rumah Terendam", f"{total_terendam:,}".replace(",", "."))
    k4.metric(
        "Korban Jiwa (M+H+L)",
        f"{total_korban:,}".replace(",", "."),
        help=(
            f"Meninggal: {int(df_filtered['meninggal'].sum()):,}, "
            f"Hilang: {int(df_filtered['hilang'].sum()):,}, "
            f"Terluka: {int(df_filtered['terluka'].sum()):,}. "
            f"Fasum rusak: {total_fasum:,}."
        ).replace(",", "."),
    )

    agg = aggregate_by_region(df_filtered, df_pop, impact_choice)

    # Bar chart ranking kabupaten/kota
    st.subheader("Peringkat Kabupaten/Kota")
    if metrik_ranking == "Jumlah kejadian":
        sort_col = "jumlah_kejadian"
        x_label = "Jumlah Kejadian"
    else:
        sort_col = "dampak_per_100k"
        x_label = f"Dampak per 100.000 Penduduk ({impact_choice})"

    chart_df = agg.sort_values(
        by=[sort_col, "total_dampak", "kabupaten_bps"],
        ascending=[False, False, True],
    ).copy()
    chart_df["Kategori"] = [
        f"Top {top_n}" if idx < top_n else "Lainnya" for idx in range(len(chart_df))
    ]
    chart_plot = chart_df.sort_values(by=sort_col, ascending=True)

    fig_rank = px.bar(
        chart_plot,
        x=sort_col,
        y="kabupaten_bps",
        color="Kategori",
        orientation="h",
        color_discrete_map={f"Top {top_n}": "#d62728", "Lainnya": "#7f9bb3"},
        hover_data={
            "jumlah_kejadian": True,
            "total_dampak": ":,",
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
    st.plotly_chart(fig_rank, use_container_width=True)

    st.divider()
    render_comparison_section(agg, top_n=top_n, impact_choice=impact_choice)

    st.divider()
    st.subheader("Tren Kejadian Bencana")
    resolusi = st.radio(
        "Resolusi waktu",
        options=["Per Tahun", "Per Bulan"],
        horizontal=True,
    )

    trend_work = df_filtered.copy()
    if resolusi == "Per Tahun":
        trend_work["periode"] = trend_work["tanggal"].dt.year.astype(str)
        trend_df = (
            trend_work.groupby(["periode", "kejadian"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah"})
        )
    else:
        trend_work["periode"] = trend_work["tanggal"].dt.to_period("M").astype(str)
        trend_df = (
            trend_work.groupby(["periode", "kejadian"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah"})
        )

    fig_trend = px.line(
        trend_df.sort_values("periode"),
        x="periode",
        y="jumlah",
        color="kejadian",
        markers=True,
        labels={"periode": "Periode", "jumlah": "Jumlah Kejadian", "kejadian": "Jenis Bencana"},
        color_discrete_map={"BANJIR": "#1f77b4", "TANAH LONGSOR": "#ff7f0e"},
    )
    fig_trend.update_layout(margin=dict(l=10, r=20, t=20, b=20))
    st.plotly_chart(fig_trend, use_container_width=True)
    st.caption(
        "Catatan kualitas data: (1) Data tahun 2026 baru mencakup hingga November 2026 "
        "(belum 1 tahun penuh). (2) Tanah longsor tahun 2024 hanya tercatat 19 kejadian "
        "di Jawa Tengah, jauh di bawah 2023 (129) dan 2025 (45), sehingga perlu diperhatikan "
        "saat membandingkan tren antar-tahun."
    )

    st.divider()
    st.subheader("Data Kejadian Terfilter")
    display_cols = [
        "tanggal",
        "kejadian",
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
        label="Unduh Data Terfilter (CSV)",
        data=csv_bytes,
        file_name="bnpb_jateng_terfilter.csv",
        mime="text/csv",
    )
    st.dataframe(df_table, use_container_width=True, hide_index=True)

    st.divider()
    pop_year = int(df_pop["tahun"].iloc[0]) if "tahun" in df_pop.columns else "-"
    pop_source = str(df_pop["sumber"].iloc[0]) if "sumber" in df_pop.columns else "BPS Provinsi Jawa Tengah"
    st.caption(
        f"**Sumber Data:** Kejadian bencana dari BNPB (`gis.bnpb.go.id/databencana`, "
        f"rentang data tersedia `{min_date}` s.d. `{max_date}`; data 2026 belum satu tahun penuh). "
        f"Jumlah penduduk dari {pop_source} (tahun referensi {pop_year}, 35 kabupaten/kota Jawa Tengah)."
    )


if __name__ == "__main__":
    main()
