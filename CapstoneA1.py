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

# Pemetaan Field ThingSpeak (Sesuaikan jika urutan field di channel berbeda)
FIELD_TDS = "field1"
FIELD_EC = "field2"
FIELD_TURBIDITY = "field3"
FIELD_STATUS = "field4"
FIELD_SUHU = "field5"       # Temperatur (°C)
FIELD_BATERAI = "field6"    # Baterai (% atau Volt)

# Ambang Batas Aman
BATAS_EC = 600
BATAS_TDS = 300
BATAS_TURBIDITY = 3
BATAS_SUHU_MIN = 15.0
BATAS_SUHU_MAX = 35.0
BATAS_BATERAI_RENDAH = 20.0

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
DAFTAR_HALAMAN = ["Dashboard", "Detail Parameter", "Log Data", "Pengaturan"]

st.set_page_config(
    page_title="Sistem Pemantauan Kualitas Air Sumur FTG Unpad",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. CUSTOM CSS: MODE TERANG & POSISI RINGKAS
# ==========================================
st.markdown("""
<style>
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

    /* Default: scroll aktif normal untuk Detail Parameter, Log Data, dan Pengaturan */
    html, body, #root, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    section.main,
    .main .block-container {
        overflow-x: hidden !important;
        overflow-y: auto !important;
        height: auto !important;
        min-height: 100vh !important;
    }

    [data-testid="stHeader"] {
        height: 0.4rem !important;
        min-height: 0.4rem !important;
        background-color: transparent !important;
    }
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
        padding-top: 0.45rem !important;
        padding-bottom: 0.6rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        max-width: 100% !important;
    }

    .main-title {
        font-size: 1.38rem;
        font-weight: 800;
        color: #142638 !important;
        letter-spacing: -0.4px;
        margin-bottom: 0px;
        line-height: 1.12;
    }
    .sub-title {
        font-size: 0.72rem;
        font-weight: 600;
        color: #334155 !important;
        margin-bottom: 4px;
        line-height: 1.15;
    }

    /* Navigasi langsung nama saja tanpa lingkaran radio */
    .st-key-halaman_aktif {
        margin-bottom: 4px !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        gap: 24px !important;
        border-bottom: 1px solid #cbd5e1 !important;
        padding-bottom: 0px !important;
        margin-bottom: 2px !important;
        background-color: transparent !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] > label {
        position: relative !important;
        background-color: transparent !important;
        border: none !important;
        border-bottom: 2.5px solid transparent !important;
        border-radius: 0px !important;
        padding: 2px 2px 6px 2px !important;
        margin: 0 !important;
        cursor: pointer !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] > label > div:first-child,
    .st-key-halaman_aktif div[role="radiogroup"] > label div[data-baseweb="radio"] > div:first-child,
    .st-key-halaman_aktif div[role="radiogroup"] > label input[type="radio"],
    .st-key-halaman_aktif div[role="radiogroup"] > label svg {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        min-width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] > label p {
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        font-weight: 600 !important;
        font-size: 0.90rem !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] > label:has(input:checked) {
        border-bottom: 2.5px solid #b91c1c !important;
    }
    .st-key-halaman_aktif div[role="radiogroup"] > label:has(input:checked) p {
        color: #b91c1c !important;
        -webkit-text-fill-color: #b91c1c !important;
        font-weight: 700 !important;
    }

    /* Rapatkan jarak antar blok pada halaman Dashboard */
    .dash-content [data-testid="stVerticalBlock"] {
        gap: 0.30rem !important;
    }
    .dash-content iframe {
        display: none !important;
        height: 0px !important;
        min-height: 0px !important;
    }

    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p,
    [data-testid="stAlert"] p, [data-testid="stWidgetLabel"] p {
        color: #142638 !important;
    }
    .stDownloadButton button, .stButton button {
        background-color: #ffffff !important;
        color: #142638 !important;
        border: 1px solid #cbd5e1 !important;
        font-weight: 700 !important;
    }
    .stDownloadButton button p, .stButton button p {
        color: #142638 !important;
        -webkit-text-fill-color: #142638 !important;
    }

    /* Pita Mini Status Temperatur & Baterai (Ringkas, Jelas, Tidak Memakan Ruang) */
    .mini-telemetry-row {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-bottom: 3px;
    }
    .mini-pill {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 5px 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .mini-pill-left {
        display: flex;
        align-items: center;
        gap: 7px;
    }
    .mini-pill-title {
        font-size: 0.75rem;
        font-weight: 800;
        color: #334155 !important;
        letter-spacing: 0.2px;
    }
    .mini-pill-right {
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .mini-pill-val {
        font-size: 0.96rem;
        font-weight: 800;
        color: #142638 !important;
    }
    .mini-badge-ok {
        background-color: #dcfce7;
        color: #166534 !important;
        border: 1px solid #bbf7d0;
        font-size: 0.65rem;
        font-weight: 800;
        padding: 1px 7px;
        border-radius: 999px;
    }
    .mini-badge-warn {
        background-color: #fef3c7;
        color: #92400e !important;
        border: 1px solid #fde68a;
        font-size: 0.65rem;
        font-weight: 800;
        padding: 1px 7px;
        border-radius: 999px;
    }
    .mini-badge-bad {
        background-color: #fee2e2;
        color: #991b1b !important;
        border: 1px solid #fecaca;
        font-size: 0.65rem;
        font-weight: 800;
        padding: 1px 7px;
        border-radius: 999px;
    }

    /* Kartu Parameter */
    .sensor-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 7px 14px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
        border: 1px solid #e2e8f0;
        margin-bottom: 3px;
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-weight: 800;
        font-size: 0.84rem;
        color: #142638 !important;
        margin-bottom: 1px;
    }
    .card-body {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 1px 0 3px 0;
    }
    .card-value {
        font-size: 1.48rem;
        font-weight: 800;
        color: #142638 !important;
        letter-spacing: -0.4px;
        padding-right: 4px;
    }
    .card-footer {
        display: flex;
        justify-content: space-between;
        font-size: 0.68rem;
        font-weight: 700;
        color: #334155 !important;
        border-top: 1px solid #f1f5f9;
        padding-top: 3px;
    }
    .status-ok { color: #1e8449 !important; }
    .status-warn { color: #c0392b !important; }

    /* Banner Status Utama & Rekomendasi */
    .status-banner-ok {
        background-color: #229954;
        color: #ffffff !important;
        border-radius: 8px;
        padding: 7px 14px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(34, 153, 84, 0.2);
        margin: 2px 0 3px 0;
    }
    .status-banner-bad {
        background-color: #c0392b;
        color: #ffffff !important;
        border-radius: 8px;
        padding: 7px 14px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(192, 57, 43, 0.2);
        margin: 2px 0 3px 0;
    }
    .banner-main {
        font-size: 1.00rem;
        font-weight: 800;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        letter-spacing: 0.2px;
        line-height: 1.16;
    }
    .banner-sub {
        font-size: 0.73rem;
        font-weight: 500;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 0.95;
        margin-top: 1px;
        line-height: 1.16;
    }
    .rec-row {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 3px;
    }
    .rec-arrow {
        font-size: 1.15rem;
        font-weight: 800;
        color: #229954 !important;
        line-height: 1;
    }
    .rec-box-ok {
        flex: 1;
        background-color: #229954;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-radius: 6px;
        padding: 6px 12px;
        font-size: 0.73rem;
        font-weight: 700;
        letter-spacing: 0.1px;
        line-height: 1.18;
    }
    .rec-box-bad {
        flex: 1;
        background-color: #c0392b;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-radius: 6px;
        padding: 6px 12px;
        font-size: 0.73rem;
        font-weight: 700;
        letter-spacing: 0.1px;
        line-height: 1.18;
    }

    /* Kartu Putih untuk Grafik */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05) !important;
        padding: 8px 10px 4px 10px !important;
        margin-bottom: 10px !important;
    }
    .chart-title {
        font-size: 0.86rem;
        font-weight: 800;
        color: #142638 !important;
        margin-bottom: 2px;
        padding-left: 2px;
        line-height: 1.2;
    }
    .compact-footer {
        text-align: center;
        margin-top: 6px;
        padding-top: 4px;
        border-top: 1px solid #cbd5e1;
        font-size: 0.70rem;
        font-weight: 600;
        color: #475569;
        line-height: 1.2;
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
if "halaman_aktif" not in st.session_state:
    st.session_state.halaman_aktif = "Dashboard"

def aktifkan_semua_data():
    st.session_state.tampilkan_semua = True
    st.session_state.radio_mode_data = "Tampilkan Seluruh Data Log (Maks. 8000)"
    st.cache_data.clear()

def ubah_mode_dari_radio():
    pilihan = st.session_state.radio_mode_data
    st.session_state.tampilkan_semua = (pilihan == "Tampilkan Seluruh Data Log (Maks. 8000)")
    st.cache_data.clear()

def ubah_mode_dari_sidebar():
    st.session_state.tampilkan_semua = st.session_state.sb_semua
    st.session_state.radio_mode_data = (
        "Tampilkan Seluruh Data Log (Maks. 8000)"
        if st.session_state.tampilkan_semua
        else "Batasi Jumlah Data Terbaru (Slider)"
    )
    st.cache_data.clear()

# ==========================================
# 4. FUNGSI PENARIKAN DATA THINGSPEAK
# ==========================================
def konversi_baterai_persen(nilai_raw):
    """Mendukung pembacaan langsung 0-100% maupun tegangan baterai Li-Ion 3.0V-4.2V."""
    val = float(nilai_raw)
    if val <= 0:
        return 0.0
    if val <= 5.0:
        persen = ((val - 3.0) / (4.2 - 3.0)) * 100.0
        return max(0.0, min(100.0, persen))
    return max(0.0, min(100.0, val))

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
    df["TDS"] = pd.to_numeric(df.get(FIELD_TDS, 0.0), errors="coerce").fillna(0.0)
    df["EC"] = pd.to_numeric(df.get(FIELD_EC, 0.0), errors="coerce").fillna(0.0)
    df["Turbidity"] = pd.to_numeric(df.get(FIELD_TURBIDITY, 0.0), errors="coerce").fillna(0.0)
    df["Kode_Status"] = pd.to_numeric(df.get(FIELD_STATUS, 0), errors="coerce").fillna(0).astype(int)

    # Pembacaan Temperatur & Baterai
    if FIELD_SUHU in df.columns:
        df["Suhu"] = pd.to_numeric(df[FIELD_SUHU], errors="coerce")
    else:
        df["Suhu"] = pd.NA

    if FIELD_BATERAI in df.columns:
        df["Baterai_Raw"] = pd.to_numeric(df[FIELD_BATERAI], errors="coerce")
        df["Baterai"] = df["Baterai_Raw"].apply(
            lambda x: konversi_baterai_persen(x) if pd.notna(x) else pd.NA
        )
    else:
        df["Baterai_Raw"] = pd.NA
        df["Baterai"] = pd.NA

    status_bawaan = df["Kode_Status"].apply(
        lambda x: "AMAN - Memenuhi baku mutu" if x == 0 else "TIDAK AMAN - Melewati ambang batas"
    )
    if "status" in df.columns:
