import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math
import time

# ==========================================
# 1. KONFIGURASI BANK DATA THINGSPEAK
# ==========================================
CHANNEL_ID = "3607926"
READ_API_KEY = "FUM1AGRRH426SGSW"

st.set_page_config(
    page_title="Sistem Pemantauan Kualitas Air Sumur FTG Unpad",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. CUSTOM CSS: PAKSA MODE TERANG DI SEMUA PERANGKAT
# ==========================================
st.markdown("""
<style>
    /* Kunci skema warna terang pada level browser & variabel akar Streamlit */
    :root, html, body, .stApp {
        color-scheme: light !important;
        --primary-color: #229954 !important;
        --background-color: #eef2f6 !important;
        --secondary-background-color: #ffffff !important;
        --text-color: #142638 !important;
        --font: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
    }

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #eef2f6 !important;
        color: #142638 !important;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }

    /* Paksa ikon & teks toolbar kanan atas (Stop, Share, GitHub, dll.) tetap gelap */
    [data-testid="stHeader"] *,
    [data-testid="stToolbar"] *,
    [data-testid="stDecoration"] {
        color: #142638 !important;
    }
    [data-testid="stToolbar"] svg {
        fill: #142638 !important;
        color: #142638 !important;
    }

    .block-container {
        padding-top: 3.8rem !important;
        padding-bottom: 2rem;
        max-width: 1380px;
    }
    .main-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #142638 !important;
        letter-spacing: -0.5px;
        margin-bottom: 2px;
        line-height: 1.2;
    }
    .sub-title {
        font-size: 0.92rem;
        font-weight: 600;
        color: #334155 !important;
        margin-bottom: 14px;
    }

    /* Kunci warna teks Tab Navigasi agar selalu kontras baik di Dark maupun Light Mode */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #cbd5e1 !important;
        margin-bottom: 18px;
        background-color: transparent !important;
    }
    .stTabs button[data-baseweb="tab"] {
        height: 40px;
        background-color: transparent !important;
        border: none !important;
        padding: 0 4px 8px 4px !important;
        opacity: 1 !important;
    }
    .stTabs button[data-baseweb="tab"] *,
    .stTabs button[data-baseweb="tab"] p,
    .stTabs button[data-baseweb="tab"] span,
    .stTabs button[data-baseweb="tab"] div {
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        font-weight: 600 !important;
        font-size: 0.98rem !important;
        opacity: 1 !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] * {
        color: #b91c1c !important;
        -webkit-text-fill-color: #b91c1c !important;
        font-weight: 700 !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #b91c1c !important;
    }

    /* Pastikan teks di dalam tab Detail, Log, & Pengaturan tetap gelap */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p, .stMarkdown span,
    [data-testid="stAlert"] * {
        color: #142638 !important;
    }
    .stDownloadButton button, .stButton button {
        background-color: #ffffff !important;
        color: #142638 !important;
        border: 1px solid #cbd5e1 !important;
        font-weight: 700 !important;
    }
    .stDownloadButton button *, .stButton button * {
        color: #142638 !important;
        -webkit-text-fill-color: #142638 !important;
    }

    /* Kartu Parameter Atas */
    .sensor-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06);
        border: 1px solid #e2e8f0;
        margin-bottom: 14px;
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-weight: 800;
        font-size: 1.02rem;
        color: #142638 !important;
        margin-bottom: 4px;
    }
    .card-body {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 6px 0 8px 0;
    }
    .card-value {
        font-size: 2.15rem;
        font-weight: 800;
        color: #142638 !important;
        letter-spacing: -0.5px;
        padding-right: 8px;
    }
    .card-footer {
        display: flex;
        justify-content: space-between;
        font-size: 0.80rem;
        font-weight: 700;
        color: #334155 !important;
        border-top: 1px solid #f1f5f9;
        padding-top: 8px;
    }
    .status-ok { color: #1e8449 !important; }
    .status-warn { color: #c0392b !important; }

    /* Banner Status Utama */
    .status-banner-ok {
        background-color: #229954;
        color: #ffffff !important;
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(34, 153, 84, 0.25);
        margin: 6px 0 12px 0;
    }
    .status-banner-bad {
        background-color: #c0392b;
        color: #ffffff !important;
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(192, 57, 43, 0.25);
        margin: 6px 0 12px 0;
    }
    .banner-main {
        font-size: 1.45rem;
        font-weight: 800;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        letter-spacing: 0.3px;
    }
    .banner-sub {
        font-size: 0.90rem;
        font-weight: 500;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 0.95;
        margin-top: 2px;
    }
    .rec-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 18px;
    }
    .rec-arrow {
        font-size: 1.7rem;
        font-weight: 800;
        color: #229954 !important;
        line-height: 1;
    }
    .rec-box-ok {
        flex: 1;
        background-color: #229954;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-radius: 8px;
        padding: 10px 18px;
        font-size: 0.88rem;
        font-weight: 700;
        letter-spacing: 0.2px;
    }
    .rec-box-bad {
        flex: 1;
        background-color: #c0392b;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-radius: 8px;
        padding: 10px 18px;
        font-size: 0.88rem;
        font-weight: 700;
        letter-spacing: 0.2px;
    }

    /* Kartu Putih untuk Grafik Bawah */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border-radius: 12px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06) !important;
        padding: 10px 14px 4px 14px !important;
    }
    .chart-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: #142638 !important;
        margin-bottom: 2px;
        padding-left: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. FUNGSI PENARIKAN DATA THINGSPEAK
# ==========================================
@st.cache_data(ttl=15)
def ambil_data_thingspeak(channel_id, api_key, results):
    url = f"https://api.thingspeak.com/channels/{channel_id}/feeds.json?results={results}&status=true"
    if api_key:
        url += f"&api_key={api_key}"

    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    feeds = resp.json().get("feeds", [])

    if not feeds:
        return pd.DataFrame()

    df = pd.DataFrame(feeds)
    df["Waktu_WIB"] = pd.to_datetime(df["created_at"]).dt.tz_convert("Asia/Jakarta")
    df["TDS"] = pd.to_numeric(df.get("field1", 0.0), errors="coerce").fillna(0.0)
    df["EC"] = pd.to_numeric(df.get("field2", 0.0), errors="coerce").fillna(0.0)
    df["Turbidity"] = pd.to_numeric(df.get("field3", 0.0), errors="coerce").fillna(0.0)
    df["Kode_Status"] = pd.to_numeric(df.get("field4", 0), errors="coerce").fillna(0).astype(int)

    status_bawaan = df["Kode_Status"].apply(
        lambda x: "AMAN - Memenuhi baku mutu" if x == 0 else "TIDAK AMAN - Melewati ambang batas"
    )
    if "status" in df.columns:
        df["Status_Teks"] = df["status"].replace("", pd.NA).fillna(status_bawaan)
    else:
        df["Status_Teks"] = status_bawaan

    return df

# ==========================================
# 4. HELPER SVG GAUGE & KARTU METRIK
# ==========================================
def buat_svg_gauge(nilai, maks_skala, warna_utama, warna_track):
    rasio = max(0.0, min(float(nilai) / float(maks_skala), 1.0))
    sudut_rad = math.pi * (1.0 - rasio)
    cx, cy, r = 75, 72, 54
    x_end = cx + r * math.cos(sudut_rad)
    y_end = cy - r * math.sin(sudut_rad)
    x_jarum = cx + (r - 12) * math.cos(sudut_rad)
    y_jarum = cy - (r - 12) * math.sin(sudut_rad)

    return f"""
    <svg width="150" height="84" viewBox="0 0 150 84">
        <path d="M 21 72 A 54 54 0 0 1 129 72" fill="none" stroke="{warna_track}" stroke-width="14" stroke-linecap="round"/>
        <path d="M 21 72 A 54 54 0 0 1 {x_end:.1f} {y_end:.1f}" fill="none" stroke="{warna_utama}" stroke-width="14" stroke-linecap="round"/>
        <line x1="{cx}" y1="{cy}" x2="{x_jarum:.1f}" y2="{y_jarum:.1f}" stroke="{warna_utama}" stroke-width="4" stroke-linecap="round"/>
        <circle cx="{cx}" cy="{cy}" r="5" fill="{warna_utama}"/>
    </svg>
    """

def render_kartu_sensor(judul, ikon_svg, nilai_str, nilai_angka, maks_skala, batas_aman, teks_batas, warna_utama, warna_track):
    aman = nilai_angka <= batas_aman
    teks_status = "STATUS: BAIK (±5%)" if aman else "STATUS: MELEBIHI BATAS"
    kelas_status = "status-ok" if aman else "status-warn"
    gauge_svg = buat_svg_gauge(nilai_angka, maks_skala, warna_utama, warna_track)

    html_kartu = f"""
    <div class="sensor-card">
        <div class="card-header">
            <span>{judul}</span>
            <span>{ikon_svg}</span>
        </div>
        <div class="card-body">
            <div>{gauge_svg}</div>
            <div class="card-value">{nilai_str}</div>
        </div>
        <div class="card-footer">
            <span class="{kelas_status}">{teks_status}</span>
            <span>{teks_batas}</span>
        </div>
    </div>
    """
    st.markdown(html_kartu, unsafe_allow_html=True)

# ==========================================
# 5. PENARIKAN DATA & RENDER UTAMA
# ==========================================
with st.sidebar:
    st.header("⚙️ Pengaturan Dashboard")
    jumlah_tampil = st.slider("Jumlah Data Historis", min_value=20, max_value=300, value=100, step=10)
    auto_refresh = st.toggle("Auto-Refresh (20 detik)", value=True)
    if st.button("🔄 Refresh Sekarang", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

try:
    df = ambil_data_thingspeak(CHANNEL_ID, READ_API_KEY, jumlah_tampil)

    if df.empty:
        st.warning("Belum ada data di ThingSpeak Channel 3607926.")
        st.stop()

    terbaru = df.iloc[-1]
    bulan_id = {
        1: "JANUARI", 2: "FEBRUARI", 3: "MARET", 4: "APRIL", 5: "MEI", 6: "JUNI",
        7: "JULI", 8: "AGUSTUS", 9: "SEPTEMBER", 10: "OKTOBER", 11: "NOVEMBER", 12: "DESEMBER"
    }
    dt_wib = terbaru["Waktu_WIB"]
    waktu_header = f"{dt_wib.day} {bulan_id[dt_wib.month]} {dt_wib.year}, {dt_wib.strftime('%H:%M')} WIB"

    st.markdown('<div class="main-title">SISTEM PEMANTAUAN KUALITAS AIR SUMUR FTG UNPAD</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-title">DATA REAL-TIME &nbsp;|&nbsp; LOKASI: FTG UNPAD JATINANGOR &nbsp;|&nbsp; TERAKHIR DIPERBARUI: {waktu_header}</div>', unsafe_allow_html=True)

    tab_dash, tab_detail, tab_log, tab_menu = st.tabs(["Dashboard", "Detail Parameter", "Log Data", "Pengaturan"])

    with tab_dash:
        col1, col2, col3 = st.columns(3)

        ikon_ec = '<svg width="22" height="22" viewBox="0 0 24 24" fill="#2980b9"><path d="M13 2L3 14h7l-1 8 10-12h-7l1-8z"/></svg>'
        ikon_tds = '<svg width="22" height="22" viewBox="0 0 24 24" fill="#27ae60"><path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>'
        ikon_turb = '<svg width="22" height="22" viewBox="0 0 24 24" fill="#7d3c98"><circle cx="12" cy="12" r="7"/><circle cx="6" cy="17" r="2"/><circle cx="18" cy="7" r="1.5"/></svg>'

        with col1:
            render_kartu_sensor(
                judul="DAYA HANTAR LISTRIK (EC)",
                ikon_svg=ikon_ec,
                nilai_str=f"{terbaru['EC']:.0f} µS/cm",
                nilai_angka=terbaru["EC"],
                maks_skala=1200,
                batas_aman=600,
                teks_batas="BATAS PERMENKES: 600 µS/cm",
                warna_utama="#2980b9",
                warna_track="#d6eaf8"
            )

        with col2:
            render_kartu_sensor(
                judul="TOTAL PADATAN TERLARUT (TDS)",
                ikon_svg=ikon_tds,
                nilai_str=f"{terbaru['TDS']:.0f} ppm",
                nilai_angka=terbaru["TDS"],
                maks_skala=600,
                batas_aman=300,
                teks_batas="BATAS PERMENKES: 300 ppm",
                warna_utama="#27ae60",
                warna_track="#d4efdf"
            )

        with col3:
            render_kartu_sensor(
                judul="KEKERUHAN (TURBIDITY)",
                ikon_svg=ikon_turb,
                nilai_str=f"{terbaru['Turbidity']:.1f} NTU",
                nilai_angka=terbaru["Turbidity"],
                maks_skala=6,
                batas_aman=3,
                teks_batas="BATAS PERMENKES: 3 NTU",
                warna_utama="#7d3c98",
                warna_track="#ebdef0"
            )

        semua_aman = (terbaru["EC"] <= 1000) and (terbaru["TDS"] <= 500) and (terbaru["Turbidity"] <= 5)

        if semua_aman:
            st.markdown("""
            <div class="status-banner-ok">
                <div class="banner-main">STATUS KUALITAS AIR: BAIK (AMAN DIGUNAKAN)</div>
                <div class="banner-sub">PARAMETER MEMENUHI SYARAT (Permenkes No. 2 Tahun 2023)</div>
            </div>
            <div class="rec-row">
                <div class="rec-arrow">↳</div>
                <div class="rec-box-ok">REKOMENDASI: AIR DAPAT DIGUNAKAN UNTUK KEPERLUAN DOMESTIK. PERTAHANKAN PEMANTAUAN RUTIN DAN PERAWATAN SUMUR.</div>
            </div>
            """, unsafe_allow_html=True)

            # Reset status alarm Android saat air kembali aman
            components.html("""
            <script>
                if (window.parent && window.parent.AndroidAlarmBridge) {
                    window.parent.AndroidAlarmBridge.resetWaterAlert();
                }
            </script>
            """, height=0)
        else:
            st.markdown(f"""
            <div class="status-banner-bad">
                <div class="banner-main">STATUS KUALITAS AIR: TIDAK MEMENUHI SYARAT (WASPADA)</div>
                <div class="banner-sub">{terbaru['Status_Teks']} (Permenkes No. 2 Tahun 2023)</div>
            </div>
            <div class="rec-row">
                <div class="rec-arrow" style="color:#c0392b !important;">↳</div>
                <div class="rec-box-bad">REKOMENDASI: LAKUKAN PENYARINGAN / FILTRASI SEBELUM DIGUNAKAN UNTUK KEPERLUAN DOMESTIK DAN PERIKSA KONDISI SUMUR.</div>
            </div>
            """, unsafe_allow_html=True)

            # Kirim sinyal getar & alarm ke aplikasi Android saat air tidak aman
            components.html("""
            <script>
                if (window.parent && window.parent.AndroidAlarmBridge) {
                    window.parent.AndroidAlarmBridge.triggerWaterAlert(
                        "PERINGATAN KUALITAS AIR!",
                        "Parameter air sumur FTG melewati batas aman Permenkes!"
                    );
                }
            </script>
            """, height=0)

        g_kiri, g_kanan = st.columns(2)

        with g_kiri:
            with st.container(border=True):
                st.markdown('<div class="chart-title">TREN EC DAN TDS</div>', unsafe_allow_html=True)
                fig_ec_tds = make_subplots(specs=[[{"secondary_y": True}]])

                fig_ec_tds.add_hrect(y0=600, y1=1000, fillcolor="rgba(41, 128, 185, 0.12)", line_width=0, secondary_y=False)
                fig_ec_tds.add_hrect(y0=600, y1=800, fillcolor="rgba(39, 174, 96, 0.10)", line_width=0, secondary_y=False)

                fig_ec_tds.add_trace(
                    go.Scatter(
                        x=df["Waktu_WIB"], y=df["EC"],
                        mode="lines+markers", name="EC",
                        line=dict(color="#2980b9", width=2.5, shape="spline"),
                        marker=dict(size=5, color="#2980b9")
                    ),
                    secondary_y=False
                )
                fig_ec_tds.add_trace(
                    go.Scatter(
                        x=df["Waktu_WIB"], y=df["TDS"],
                        mode="lines+markers", name="TDS",
                        line=dict(color="#27ae60", width=2.5, shape="spline"),
                        marker=dict(size=5, color="#27ae60")
                    ),
                    secondary_y=True
                )

                fig_ec_tds.update_layout(
                    height=330,
                    margin=dict(l=65, r=65, t=38, b=50),
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    font=dict(color="#142638", size=12),
                    legend=dict(
                        orientation="h", yanchor="bottom", y=1.03, xanchor="center", x=0.5,
                        font=dict(color="#142638", size=12)
                    ),
                    hovermode="x unified"
                )
                fig_ec_tds.update_xaxes(
                    showgrid=False,
                    tickformat="%H:%M<br>%d %b",
                    nticks=6,
                    tickfont=dict(color="#142638", size=11),
                    automargin=True
                )
                fig_ec_tds.update_yaxes(
                    title_text="EC (µS/cm)",
                    title_font=dict(color="#142638", size=12),
                    title_standoff=10,
                    tickfont=dict(color="#142638", size=11),
                    range=[0, 1200],
                    dtick=200,
                    gridcolor="#e2e8f0",
                    automargin=True,
                    secondary_y=False
                )
                fig_ec_tds.update_yaxes(
                    title_text="TDS (ppm)",
                    title_font=dict(color="#142638", size=12),
                    title_standoff=10,
                    tickfont=dict(color="#142638", size=11),
                    range=[0, 600],
                    dtick=100,
                    showgrid=False,
                    automargin=True,
                    secondary_y=True
                )

                st.plotly_chart(fig_ec_tds, use_container_width=True, theme=None)

        with g_kanan:
            with st.container(border=True):
                st.markdown('<div class="chart-title">TREN KEKERUHAN</div>', unsafe_allow_html=True)
                fig_turb = go.Figure()
                fig_turb.add_trace(
                    go.Scatter(
                        x=df["Waktu_WIB"], y=df["Turbidity"],
                        mode="lines+markers", name="Turbidity",
                        line=dict(color="#7d3c98", width=2.5, shape="spline"),
                        marker=dict(size=5, color="#7d3c98")
                    )
                )
                fig_turb.update_layout(
                    height=330,
                    margin=dict(l=60, r=25, t=38, b=50),
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    font=dict(color="#142638", size=12),
                    showlegend=False,
                    hovermode="x unified"
                )
                fig_turb.update_xaxes(
                    showgrid=False,
                    tickformat="%H:%M<br>%d %b",
                    nticks=6,
                    tickfont=dict(color="#142638", size=11),
                    automargin=True
                )
                fig_turb.update_yaxes(
                    title_text="Kekeruhan (NTU)",
                    title_font=dict(color="#142638", size=12),
                    title_standoff=10,
                    tickfont=dict(color="#142638", size=11),
                    range=[0, 6],
                    dtick=1,
                    gridcolor="#e2e8f0",
                    automargin=True
                )

                st.plotly_chart(fig_turb, use_container_width=True, theme=None)

    with tab_detail:
        st.subheader("Ringkasan Statistik Pengukuran")
        stat_df = pd.DataFrame({
            "Parameter": ["Daya Hantar Listrik (EC)", "Total Padatan Terlarut (TDS)", "Kekeruhan (Turbidity)"],
            "Satuan": ["µS/cm", "ppm", "NTU"],
            "Nilai Terkini": [round(terbaru["EC"], 2), round(terbaru["TDS"], 2), round(terbaru["Turbidity"], 2)],
            "Rata-rata": [round(df["EC"].mean(), 2), round(df["TDS"].mean(), 2), round(df["Turbidity"].mean(), 2)],
            "Minimum": [round(df["EC"].min(), 2), round(df["TDS"].min(), 2), round(df["Turbidity"].min(), 2)],
            "Maksimum": [round(df["EC"].max(), 2), round(df["TDS"].max(), 2), round(df["Turbidity"].max(), 2)],
            "Batas Permenkes": ["≤ 600 µS/cm", "≤ 300 ppm", "≤ 3 NTU"]
        })
        st.dataframe(stat_df, use_container_width=True, hide_index=True)

    with tab_log:
        st.subheader("Riwayat Data Bank ThingSpeak (WIB)")
        df_tampil = df[["entry_id", "Waktu_WIB", "EC", "TDS", "Turbidity", "Status_Teks"]].sort_values(by="entry_id", ascending=False)
        csv_data = df_tampil.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Unduh Log Data (.CSV)",
            data=csv_data,
            file_name="log_kualitas_air_ftg_unpad.csv",
            mime="text/csv"
        )
        st.dataframe(df_tampil, use_container_width=True, hide_index=True)

    with tab_menu:
        st.subheader("Kontrol Pembaruan Data")
        st.info(f"Terhubung ke ThingSpeak Channel ID: **{CHANNEL_ID}** | Total data dimuat: **{len(df)}** titik.")
        if st.button("🔄 Paksa Muat Ulang Data dari ThingSpeak"):
            st.cache_data.clear()
            st.rerun()

except Exception as e:
    st.error(f"Terjadi kendala koneksi ke ThingSpeak: {e}")

# Footer Kredit Pembuat Aplikasi
st.markdown("""
<div style="text-align: center; margin-top: 28px; padding-top: 12px; border-top: 1px solid #cbd5e1; font-size: 0.85rem; font-weight: 600; color: #475569;">
    Created by Kelompok Capstone A1 2026 — Teknik Geologi FTG Unpad &nbsp;|&nbsp; Sistem Pemantauan Kualitas Air Sumur
</div>
""", unsafe_allow_html=True)

if auto_refresh:
    time.sleep(20)
    st.rerun()
