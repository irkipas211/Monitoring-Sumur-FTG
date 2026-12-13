import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math
import calendar
from datetime import datetime

# ==========================================
# 1. KONFIGURASI BANK DATA THINGSPEAK
# ==========================================
CHANNEL_ID = "3607926"
READ_API_KEY = "FUM1AGRRH426SGSW"

# Ambang Batas Aman
BATAS_EC = 600
BATAS_TDS = 300
BATAS_TURBIDITY = 3

# Referensi Nama Bulan & Hari Indonesia
NAMA_BULAN_LIST = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]
NAMA_HARI_DICT = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu"
}
OPSI_NAMA_HARI = ["Semua Hari", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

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

    /* Paksa ikon & teks toolbar kanan atas tetap gelap */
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

    /* Selektor langsung role="tab" agar teks tab selalu kontras di Dark maupun Light Mode */
    [role="tablist"] {
        gap: 24px !important;
        border-bottom: 1px solid #cbd5e1 !important;
        margin-bottom: 18px !important;
        background-color: transparent !important;
    }
    [role="tab"] {
        height: 40px !important;
        background-color: transparent !important;
        border: none !important;
        padding: 0 4px 8px 4px !important;
        color: #1e293b !important;
        opacity: 1 !important;
    }
    [role="tab"] *,
    [role="tab"] p,
    [role="tab"] span,
    [role="tab"] div {
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        font-weight: 600 !important;
        font-size: 0.98rem !important;
        opacity: 1 !important;
    }
    [role="tab"][aria-selected="true"] * {
        color: #b91c1c !important;
        -webkit-text-fill-color: #b91c1c !important;
        font-weight: 700 !important;
    }
    [data-baseweb="tab-highlight"] {
        background-color: #b91c1c !important;
    }

    /* Pastikan teks, input, & tombol di dalam tab Detail, Log, & Pengaturan tetap gelap */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p, .stMarkdown span,
    [data-testid="stAlert"] *, label, [data-testid="stWidgetLabel"] * {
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
# 3. STATE PENGATURAN JUMLAH DATA & REFRESH
# ==========================================
if "tampilkan_semua" not in st.session_state:
    st.session_state.tampilkan_semua = False
if "jumlah_tampil" not in st.session_state:
    st.session_state.jumlah_tampil = 100
if "auto_refresh" not in st.session_state:
    st.session_state.auto_refresh = True

# ==========================================
# 4. FUNGSI PENARIKAN DATA THINGSPEAK
# ==========================================
@st.cache_data(ttl=15)
def ambil_data_thingspeak(channel_id, api_key, results):
    url = f"https://api.thingspeak.com/channels/{channel_id}/feeds.json?results={results}&status=true"
    if api_key:
        url += f"&api_key={api_key}"

    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data_json = resp.json()
    feeds = data_json.get("feeds", [])
    total_channel = data_json.get("channel", {}).get("last_entry_id", len(feeds))

    if not feeds:
        return pd.DataFrame(), 0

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

    return df, total_channel

# ==========================================
# 5. HELPER SVG GAUGE, KARTU METRIK, & TANGGAL
# ==========================================
def buat_opsi_tanggal_bernama(tahun, bulan):
    jumlah_tanggal = calendar.monthrange(int(tahun), int(bulan))[1]
    opsi = []
    for tgl in range(1, jumlah_tanggal + 1):
        kode_hari = datetime(int(tahun), int(bulan), tgl).weekday()
        opsi.append(f"{tgl:02d} ({NAMA_HARI_DICT[kode_hari]})")
    return opsi

def format_tanggal_indonesia(ts):
    nama_hari = NAMA_HARI_DICT[ts.weekday()]
    nama_bulan = NAMA_BULAN_LIST[ts.month - 1]
    return f"{nama_hari}, {ts.day:02d} {nama_bulan} {ts.year}"

def format_jam_indonesia(ts):
    return f"{ts.strftime('%H:%M:%S')} WIB"

def format_waktu_indonesia(ts):
    return f"{format_tanggal_indonesia(ts)} {format_jam_indonesia(ts)}"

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
# 6. KONTROL SIDEBAR
# ==========================================
with st.sidebar:
    st.header("⚙️ Pengaturan Dashboard")
    st.session_state.tampilkan_semua = st.checkbox(
        "Tampilkan Seluruh Data Log (Maks. 8000)",
        value=st.session_state.tampilkan_semua,
        key="sb_semua"
    )
    if not st.session_state.tampilkan_semua:
        st.session_state.jumlah_tampil = st.slider(
            "Jumlah Data Historis",
            min_value=20,
            max_value=2000,
            value=st.session_state.jumlah_tampil,
            step=10,
            key="sb_slider"
        )
    st.session_state.auto_refresh = st.toggle(
        "Auto-Refresh (20 detik)",
        value=st.session_state.auto_refresh,
        key="sb_refresh"
    )
    if st.button("🔄 Refresh Sekarang", use_container_width=True, key="sb_btn"):
        st.cache_data.clear()
        st.rerun()

# ==========================================
# 7. PENARIKAN DATA & RENDER UTAMA (NON-BLOCKING FRAGMENT)
# ==========================================
interval_refresh = "20s" if st.session_state.auto_refresh else None

@st.fragment(run_every=interval_refresh)
def render_halaman_utama():
    jumlah_tarik = 8000 if st.session_state.tampilkan_semua else st.session_state.jumlah_tampil

    try:
        df, total_entri_channel = ambil_data_thingspeak(CHANNEL_ID, READ_API_KEY, jumlah_tarik)

        if df.empty:
            st.warning("Belum ada data di ThingSpeak Channel 3607926.")
            return

        terbaru = df.iloc[-1]
        dt_wib = terbaru["Waktu_WIB"]
        nama_hari_hdr = NAMA_HARI_DICT[dt_wib.weekday()].upper()
        nama_bulan_hdr = NAMA_BULAN_LIST[dt_wib.month - 1].upper()
        waktu_header = f"{nama_hari_hdr}, {dt_wib.day} {nama_bulan_hdr} {dt_wib.year}, {dt_wib.strftime('%H:%M:%S')} WIB"

        st.markdown('<div class="main-title">SISTEM PEMANTAUAN KUALITAS AIR SUMUR FTG UNPAD</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="sub-title">DATA REAL-TIME &nbsp;|&nbsp; LOKASI: FTG UNPAD JATINANGOR &nbsp;|&nbsp; '
            f'DATA DIMUAT: {len(df):,} DARI {total_entri_channel:,} ENTRI &nbsp;|&nbsp; TERAKHIR DIPERBARUI: {waktu_header}</div>',
            unsafe_allow_html=True
        )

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
                    batas_aman=BATAS_EC,
                    teks_batas=f"BATAS PERMENKES: {BATAS_EC} µS/cm",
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
                    batas_aman=BATAS_TDS,
                    teks_batas=f"BATAS PERMENKES: {BATAS_TDS} ppm",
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
                    batas_aman=BATAS_TURBIDITY,
                    teks_batas=f"BATAS PERMENKES: {BATAS_TURBIDITY} NTU",
                    warna_utama="#7d3c98",
                    warna_track="#ebdef0"
                )

            semua_aman = (terbaru["EC"] <= BATAS_EC) and (terbaru["TDS"] <= BATAS_TDS) and (terbaru["Turbidity"] <= BATAS_TURBIDITY)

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
                        tickformat="%H:%M:%S<br>%d %b %Y",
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
                        tickformat="%H:%M:%S<br>%d %b %Y",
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
            st.subheader(f"Ringkasan Statistik Pengukuran ({len(df):,} Data)")
            stat_df = pd.DataFrame({
                "Parameter": ["Daya Hantar Listrik (EC)", "Total Padatan Terlarut (TDS)", "Kekeruhan (Turbidity)"],
                "Satuan": ["µS/cm", "ppm", "NTU"],
                "Nilai Terkini": [round(terbaru["EC"], 2), round(terbaru["TDS"], 2), round(terbaru["Turbidity"], 2)],
                "Rata-rata": [round(df["EC"].mean(), 2), round(df["TDS"].mean(), 2), round(df["Turbidity"].mean(), 2)],
                "Minimum": [round(df["EC"].min(), 2), round(df["TDS"].min(), 2), round(df["Turbidity"].min(), 2)],
                "Maksimum": [round(df["EC"].max(), 2), round(df["TDS"].max(), 2), round(df["Turbidity"].max(), 2)],
                "Batas Permenkes": [f"≤ {BATAS_EC} µS/cm", f"≤ {BATAS_TDS} ppm", f"≤ {BATAS_TURBIDITY} NTU"]
            })
            st.dataframe(stat_df, use_container_width=True, hide_index=True)

        with tab_log:
            st.subheader("Riwayat Data Bank ThingSpeak (WIB)")
            waktu_awal_all = df["Waktu_WIB"].iloc[0]
            waktu_akhir_all = df["Waktu_WIB"].iloc[-1]
            st.info(
                f"Total data dimuat: **{len(df):,} entri** (dari **{total_entri_channel:,} entri** di Channel {CHANNEL_ID}) | "
                f"Rentang: **{format_waktu_indonesia(waktu_awal_all)}** s.d. **{format_waktu_indonesia(waktu_akhir_all)}**"
            )

            aktifkan_filter_waktu = st.checkbox(
                "🔍 Aktifkan Filter Waktu (Tahun, Nama Bulan, Tanggal, Jam, Menit, Detik)",
                value=False,
                key="chk_filter_waktu"
            )
            df_filtered = df.copy()

            # Wadah kosong agar elemen lama langsung terhapus bersih tanpa sisa abu-abu
            wadah_filter = st.empty()

            if aktifkan_filter_waktu:
                with wadah_filter.container(border=True):
                    tahun_tersedia = sorted(df["Waktu_WIB"].dt.year.unique().tolist())

                    filter_nama_hari = st.selectbox(
                        "Filter Berdasarkan Nama Hari:",
                        options=OPSI_NAMA_HARI,
                        index=0,
                        key="filter_hari_nama"
                    )

                    st.markdown("**Filter Waktu Mulai (WIB)**")
                    c_m1, c_m2, c_m3, c_m4, c_m5, c_m6 = st.columns([1.2, 1.5, 1.8, 1.0, 1.0, 1.0])
                    with c_m1:
                        thn_mulai = st.selectbox("Tahun Mulai", tahun_tersedia, index=0, key="thn_m")
                    with c_m2:
                        nama_bln_mulai = st.selectbox(
                            "Bulan Mulai", NAMA_BULAN_LIST, index=waktu_awal_all.month - 1, key="bln_m"
                        )
                        bln_mulai = NAMA_BULAN_LIST.index(nama_bln_mulai) + 1
                    with c_m3:
                        opsi_tgl_m = buat_opsi_tanggal_bernama(thn_mulai, bln_mulai)
                        idx_tgl_m = min(waktu_awal_all.day - 1, len(opsi_tgl_m) - 1)
                        pilih_tgl_m = st.selectbox("Tanggal Mulai", opsi_tgl_m, index=idx_tgl_m, key="tgl_m")
                        tgl_mulai = int(pilih_tgl_m.split(" ")[0])
                    with c_m4:
                        jam_mulai = st.number_input("Jam Mulai", min_value=0, max_value=23, value=waktu_awal_all.hour, key="jm_m")
                    with c_m5:
                        mnt_mulai = st.number_input("Menit Mulai", min_value=0, max_value=59, value=waktu_awal_all.minute, key="mn_m")
                    with c_m6:
                        dtk_mulai = st.number_input("Detik Mulai", min_value=0, max_value=59, value=waktu_awal_all.second, key="dt_m")

                    st.markdown("**Filter Waktu Akhir (WIB)**")
                    c_a1, c_a2, c_a3, c_a4, c_a5, c_a6 = st.columns([1.2, 1.5, 1.8, 1.0, 1.0, 1.0])
                    with c_a1:
                        thn_akhir = st.selectbox("Tahun Akhir", tahun_tersedia, index=len(tahun_tersedia) - 1, key="thn_a")
                    with c_a2:
                        nama_bln_akhir = st.selectbox(
                            "Bulan Akhir", NAMA_BULAN_LIST, index=waktu_akhir_all.month - 1, key="bln_a"
                        )
                        bln_akhir = NAMA_BULAN_LIST.index(nama_bln_akhir) + 1
                    with c_a3:
                        opsi_tgl_a = buat_opsi_tanggal_bernama(thn_akhir, bln_akhir)
                        idx_tgl_a = min(waktu_akhir_all.day - 1, len(opsi_tgl_a) - 1)
                        pilih_tgl_a = st.selectbox("Tanggal Akhir", opsi_tgl_a, index=idx_tgl_a, key="tgl_a")
                        tgl_akhir = int(pilih_tgl_a.split(" ")[0])
                    with c_a4:
                        jam_akhir = st.number_input("Jam Akhir", min_value=0, max_value=23, value=waktu_akhir_all.hour, key="jm_a")
                    with c_a5:
                        mnt_akhir = st.number_input("Menit Akhir", min_value=0, max_value=59, value=waktu_akhir_all.minute, key="mn_a")
                    with c_a6:
                        dtk_akhir = st.number_input("Detik Akhir", min_value=0, max_value=59, value=waktu_akhir_all.second, key="dt_a")

                    ts_mulai = pd.Timestamp(
                        year=int(thn_mulai), month=int(bln_mulai), day=int(tgl_mulai),
                        hour=int(jam_mulai), minute=int(mnt_mulai), second=int(dtk_mulai),
                        tz="Asia/Jakarta"
                    )
                    ts_akhir = pd.Timestamp(
                        year=int(thn_akhir), month=int(bln_akhir), day=int(tgl_akhir),
                        hour=int(jam_akhir), minute=int(mnt_akhir), second=int(dtk_akhir),
                        tz="Asia/Jakarta"
                    )

                    df_filtered = df[(df["Waktu_WIB"] >= ts_mulai) & (df["Waktu_WIB"] <= ts_akhir)]

                    if filter_nama_hari != "Semua Hari":
                        kode_hari_target = OPSI_NAMA_HARI.index(filter_nama_hari) - 1
                        df_filtered = df_filtered[df_filtered["Waktu_WIB"].dt.weekday == kode_hari_target]

                    st.caption(
                        f"Menampilkan **{len(df_filtered):,} data** ({filter_nama_hari}) pada rentang "
                        f"**{format_waktu_indonesia(ts_mulai)}** s.d. **{format_waktu_indonesia(ts_akhir)}**."
                    )
            else:
                wadah_filter.empty()

            # Pisahkan kolom Tanggal dan Jam serta ubah nama kolom menjadi Tanggal, Jam, dan Status
            df_urut = df_filtered.sort_values(by="entry_id", ascending=False).copy()
            df_tampil = pd.DataFrame({
                "entry_id": df_urut["entry_id"],
                "Tanggal": df_urut["Waktu_WIB"].apply(format_tanggal_indonesia),
                "Jam": df_urut["Waktu_WIB"].apply(format_jam_indonesia),
                "EC": df_urut["EC"],
                "TDS": df_urut["TDS"],
                "Turbidity": df_urut["Turbidity"],
                "Status": df_urut["Status_Teks"]
            })

            col_log1, col_log2 = st.columns([2, 1])
            with col_log1:
                csv_data = df_tampil.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label=f"⬇️ Unduh Log Data ({len(df_tampil):,} Baris .CSV)",
                    data=csv_data,
                    file_name="log_kualitas_air_ftg_unpad.csv",
                    mime="text/csv"
                )
            with col_log2:
                if not st.session_state.tampilkan_semua:
                    if st.button("📋 Muat Semua Data Log (Maks. 8000)", use_container_width=True):
                        st.session_state.tampilkan_semua = True
                        st.cache_data.clear()
                        st.rerun()

            st.dataframe(
                df_tampil,
                use_container_width=True,
                hide_index=True,
                height=520,
                column_config={
                    "entry_id": st.column_config.NumberColumn("entry_id", width=75),
                    "Tanggal": st.column_config.TextColumn("Tanggal", width=210),
                    "Jam": st.column_config.TextColumn("Jam", width=110),
                    "EC": st.column_config.NumberColumn("EC", width=80),
                    "TDS": st.column_config.NumberColumn("TDS", width=80),
                    "Turbidity": st.column_config.NumberColumn("Turbidity", width=90),
                    "Status": st.column_config.TextColumn("Status", width=380),
                }
            )

        with tab_menu:
            st.subheader("Kontrol Pembaruan & Jumlah Data Historis")
            st.info(f"Terhubung ke ThingSpeak Channel ID: **{CHANNEL_ID}** | Total rekaman historis di server: **{total_entri_channel:,} titik**.")

            opsi_tampil = st.radio(
                "Pilih Mode Jumlah Data Historis:",
                options=["Batasi Jumlah Data Terbaru (Slider)", "Tampilkan Seluruh Data Log (Maks. 8000)"],
                index=1 if st.session_state.tampilkan_semua else 0,
                key="radio_mode_data"
            )

            wadah_slider_pengaturan = st.empty()
            if opsi_tampil == "Batasi Jumlah Data Terbaru (Slider)":
                st.session_state.tampilkan_semua = False
                with wadah_slider_pengaturan.container():
                    st.session_state.jumlah_tampil = st.slider(
                        "Geser atau tentukan berapa banyak data terbaru yang ditampilkan:",
                        min_value=20,
                        max_value=2000,
                        value=st.session_state.jumlah_tampil,
                        step=10,
                        key="slider_pengaturan_data"
                    )
            else:
                st.session_state.tampilkan_semua = True
                wadah_slider_pengaturan.empty()

            st.session_state.auto_refresh = st.toggle(
                "Auto-Refresh Otomatis (setiap 20 detik)",
                value=st.session_state.auto_refresh,
                key="toggle_auto_refresh"
            )

            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("✅ Terapkan Jumlah Data", use_container_width=True):
                    st.cache_data.clear()
                    st.rerun()
            with col_btn2:
                if st.button("🔄 Paksa Muat Ulang Data dari ThingSpeak", use_container_width=True):
                    st.cache_data.clear()
                    st.rerun()

    except Exception as e:
        st.error(f"Terjadi kendala koneksi ke ThingSpeak: {e}")

render_halaman_utama()

# Footer Kredit Pembuat Aplikasi
st.markdown("""
<div style="text-align: center; margin-top: 28px; padding-top: 12px; border-top: 1px solid #cbd5e1; font-size: 0.85rem; font-weight: 600; color: #475569;">
    Created by Kelompok Capstone A1 2026 — Teknik Geologi FTG Unpad &nbsp;|&nbsp; Sistem Pemantauan Kualitas Air Sumur
</div>
""", unsafe_allow_html=True)
