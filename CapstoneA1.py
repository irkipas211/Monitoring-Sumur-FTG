import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import plotly.graph_objects as go
import math
import calendar
from datetime import datetime

# ==========================================
# 1. KONFIGURASI BANK DATA THINGSPEAK
# ==========================================
CHANNEL_ID = "3607926"
READ_API_KEY = "FUM1AGRRH426SGSW"

# Pemetaan Field ThingSpeak
FIELD_TDS = "field1"
FIELD_EC = "field2"
FIELD_TURBIDITY = "field3"
FIELD_SUHU = "field4"       # Temperatur (°C)
FIELD_STATUS = "field5"     # Kode Status
FIELD_BATERAI = "field6"    # Baterai (% atau Volt)

# Ambang Batas Aman
BATAS_EC = 600
BATAS_TDS = 300
BATAS_TURBIDITY = 3
TOLERANSI_SUHU_UDARA = 3.0        # Batas suhu air = suhu udara + 3 °C
DEFAULT_SUHU_UDARA = 25.0         # Nilai awal suhu udara (°C) bila belum diubah user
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
# 2. CUSTOM CSS: MODE TERANG & POSISI NAIK KE ATAS
# ==========================================
st.markdown("""<style>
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
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
    max-width: 100% !important;
}
.main-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #142638 !important;
    letter-spacing: -0.3px;
    margin-bottom: 1px;
    line-height: 1.15;
}
.sub-title {
    font-size: 0.68rem;
    font-weight: 600;
    color: #334155 !important;
    margin-bottom: 4px;
    line-height: 1.18;
}
.st-key-halaman_aktif {
    margin-bottom: 4px !important;
}
.st-key-halaman_aktif div[role="radiogroup"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 14px !important;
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
    padding: 2px 2px 5px 2px !important;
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
    font-size: 0.82rem !important;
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
.dash-content [data-testid="stVerticalBlock"] {
    gap: 0.28rem !important;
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

/* Pita Mini Status Temperatur & Baterai */
.mini-telemetry-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-bottom: 3px;
}
.mini-pill {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 5px 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
}
.mini-pill-left {
    display: flex;
    align-items: center;
    gap: 5px;
}
.mini-pill-title {
    font-size: 0.66rem;
    font-weight: 800;
    color: #334155 !important;
    line-height: 1.1;
}
.mini-pill-right {
    display: flex;
    align-items: center;
    gap: 4px;
}
.mini-pill-val {
    font-size: 0.86rem;
    font-weight: 800;
    color: #142638 !important;
}
.mini-badge-ok {
    background-color: #dcfce7;
    color: #166534 !important;
    border: 1px solid #bbf7d0;
    font-size: 0.56rem;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 999px;
}
.mini-badge-warn {
    background-color: #fef3c7;
    color: #92400e !important;
    border: 1px solid #fde68a;
    font-size: 0.56rem;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 999px;
}
.mini-badge-bad {
    background-color: #fee2e2;
    color: #991b1b !important;
    border: 1px solid #fecaca;
    font-size: 0.56rem;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 999px;
}

/* Kartu Parameter (Ukuran Ringkas Potret HP) */
.sensor-card {
    background-color: #ffffff;
    border-radius: 10px;
    padding: 6px 12px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
    border: 1px solid #e2e8f0;
    margin-bottom: 3px;
}
.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 800;
    font-size: 0.78rem;
    color: #142638 !important;
    margin-bottom: 1px;
}
.card-body {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 1px 0 2px 0;
}
.card-value {
    font-size: 1.32rem;
    font-weight: 800;
    color: #142638 !important;
    letter-spacing: -0.3px;
    padding-right: 2px;
}
.card-footer {
    display: flex;
    justify-content: space-between;
    font-size: 0.64rem;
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
    padding: 7px 10px;
    text-align: center;
    box-shadow: 0 2px 6px rgba(34, 153, 84, 0.2);
    margin: 2px 0 3px 0;
}
.status-banner-bad {
    background-color: #c0392b;
    color: #ffffff !important;
    border-radius: 8px;
    padding: 7px 10px;
    text-align: center;
    box-shadow: 0 2px 6px rgba(192, 57, 43, 0.2);
    margin: 2px 0 3px 0;
}
.banner-main {
    font-size: 0.92rem;
    font-weight: 800;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    letter-spacing: 0.2px;
    line-height: 1.18;
}
.banner-sub {
    font-size: 0.68rem;
    font-weight: 500;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 0.95;
    margin-top: 2px;
    line-height: 1.18;
}
.rec-row {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 3px;
}
.rec-arrow {
    font-size: 1.05rem;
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
    padding: 6px 10px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1px;
    line-height: 1.22;
}
.rec-box-bad {
    flex: 1;
    background-color: #c0392b;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1px;
    line-height: 1.22;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border-radius: 10px !important;
    border: 1px solid #e2e8f0 !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05) !important;
    padding: 8px 10px 4px 10px !important;
    margin-bottom: 10px !important;
}
.chart-title {
    font-size: 0.84rem;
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
    font-size: 0.66rem;
    font-weight: 600;
    color: #475569;
    line-height: 1.2;
}
</style>""", unsafe_allow_html=True)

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
if "suhu_udara" not in st.session_state:
    st.session_state.suhu_udara = DEFAULT_SUHU_UDARA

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

def hitung_batas_suhu_maks(suhu_udara):
    return float(suhu_udara) + TOLERANSI_SUHU_UDARA

def evaluasi_status_baris(row, batas_suhu_maks):
    pelanggaran = []
    if row["EC"] > BATAS_EC:
        pelanggaran.append(f"EC ({row['EC']:.0f} > {BATAS_EC} µS/cm)")
    if row["TDS"] > BATAS_TDS:
        pelanggaran.append(f"TDS ({row['TDS']:.0f} > {BATAS_TDS} ppm)")
    if row["Turbidity"] > BATAS_TURBIDITY:
        pelanggaran.append(f"Turbidity ({row['Turbidity']:.1f} > {BATAS_TURBIDITY} NTU)")
    if pd.notna(row["Suhu"]) and row["Suhu"] > batas_suhu_maks:
        pelanggaran.append(f"Suhu ({row['Suhu']:.1f} > {batas_suhu_maks:.1f} °C)")

    if not pelanggaran:
        return "AMAN - Memenuhi baku mutu"
    return "TIDAK AMAN - " + ", ".join(pelanggaran)

# ==========================================
# 4. FUNGSI PENARIKAN DATA THINGSPEAK
# ==========================================
def konversi_baterai_persen(nilai_raw):
    if pd.isna(nilai_raw):
        return float("nan")
    val = float(nilai_raw)
    if val <= 5.0:
        if val <= 0.0:
            return float("nan")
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

    if FIELD_SUHU in df.columns:
        df["Suhu"] = pd.to_numeric(df[FIELD_SUHU], errors="coerce").astype(float)
    else:
        df["Suhu"] = float("nan")

    if FIELD_BATERAI in df.columns:
        df["Baterai_Raw"] = pd.to_numeric(df[FIELD_BATERAI], errors="coerce").astype(float)
        df["Baterai"] = df["Baterai_Raw"].apply(konversi_baterai_persen).astype(float)
    else:
        df["Baterai_Raw"] = float("nan")
        df["Baterai"] = float("nan")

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

def render_pita_suhu_baterai(suhu_val, baterai_val, baterai_raw, batas_suhu_maks):
    if pd.isna(suhu_val):
        teks_suhu = "-- °C"
        badge_suhu = "MENUNGGU"
        kelas_suhu = "mini-badge-warn"
        warna_suhu = "#64748b"
    else:
        suhu_f = float(suhu_val)
        teks_suhu = f"{suhu_f:.1f} °C"
        if suhu_f <= batas_suhu_maks:
            badge_suhu = "NORMAL"
            kelas_suhu = "mini-badge-ok"
            warna_suhu = "#0284c7"
        else:
            badge_suhu = "TINGGI"
            kelas_suhu = "mini-badge-bad"
            warna_suhu = "#dc2626"

    if pd.isna(baterai_val):
        teks_bat = "-- %"
        badge_bat = "MENUNGGU"
        kelas_bat = "mini-badge-warn"
        warna_bat = "#64748b"
        lebar_isi = 0
    else:
        bat_f = float(baterai_val)
        info_volt = f" ({float(baterai_raw):.2f}V)" if (pd.notna(baterai_raw) and float(baterai_raw) <= 5.0) else ""
        teks_bat = f"{bat_f:.0f}%{info_volt}"
        lebar_isi = max(1, int((bat_f / 100.0) * 14))
        if bat_f > 50:
            badge_bat = "BAIK"
            kelas_bat = "mini-badge-ok"
            warna_bat = "#16a34a"
        elif bat_f > BATAS_BATERAI_RENDAH:
            badge_bat = "CUKUP"
            kelas_bat = "mini-badge-warn"
            warna_bat = "#d97706"
        else:
            badge_bat = "LEMAH"
            kelas_bat = "mini-badge-bad"
            warna_bat = "#dc2626"

    ikon_suhu = f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="{warna_suhu}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>'
    ikon_baterai = f'<svg width="16" height="12" viewBox="0 0 24 16" fill="none"><rect x="1" y="2" width="18" height="12" rx="2.5" stroke="{warna_bat}" stroke-width="2"/><rect x="3" y="4" width="{lebar_isi}" height="8" rx="1" fill="{warna_bat}"/><path d="M21 6V10" stroke="{warna_bat}" stroke-width="2.2" stroke-linecap="round"/></svg>'

    html_pita = f"""<div class="mini-telemetry-row">
<div class="mini-pill">
<div class="mini-pill-left">{ikon_suhu}<span class="mini-pill-title">TEMPERATUR (≤ {batas_suhu_maks:.1f}°C)</span></div>
<div class="mini-pill-right"><span class="mini-pill-val">{teks_suhu}</span><span class="{kelas_suhu}">{badge_suhu}</span></div>
</div>
<div class="mini-pill">
<div class="mini-pill-left">{ikon_baterai}<span class="mini-pill-title">BATERAI</span></div>
<div class="mini-pill-right"><span class="mini-pill-val">{teks_bat}</span><span class="{kelas_bat}">{badge_bat}</span></div>
</div>
</div>"""
    st.markdown(html_pita, unsafe_allow_html=True)

def buat_svg_gauge(nilai, maks_skala, warna_utama, warna_track):
    rasio = max(0.0, min(float(nilai) / float(maks_skala), 1.0))
    sudut_rad = math.pi * (1.0 - rasio)
    cx, cy, r = 48, 44, 34
    x_end = cx + r * math.cos(sudut_rad)
    y_end = cy - r * math.sin(sudut_rad)
    x_jarum = cx + (r - 7) * math.cos(sudut_rad)
    y_jarum = cy - (r - 7) * math.sin(sudut_rad)

    return f"""<svg width="96" height="50" viewBox="0 0 96 50">
<path d="M 14 44 A 34 34 0 0 1 82 44" fill="none" stroke="{warna_track}" stroke-width="9" stroke-linecap="round"/>
<path d="M 14 44 A 34 34 0 0 1 {x_end:.1f} {y_end:.1f}" fill="none" stroke="{warna_utama}" stroke-width="9" stroke-linecap="round"/>
<line x1="{cx}" y1="{cy}" x2="{x_jarum:.1f}" y2="{y_jarum:.1f}" stroke="{warna_utama}" stroke-width="2.5" stroke-linecap="round"/>
<circle cx="{cx}" cy="{cy}" r="3.5" fill="{warna_utama}"/>
</svg>"""

def render_kartu_sensor(judul, ikon_svg, nilai_str, nilai_angka, maks_skala, batas_aman, teks_batas, warna_utama, warna_track):
    aman = nilai_angka <= batas_aman
    teks_status = "STATUS: BAIK (±5%)" if aman else "STATUS: MELEBIHI BATAS"
    kelas_status = "status-ok" if aman else "status-warn"
    gauge_svg = buat_svg_gauge(nilai_angka, maks_skala, warna_utama, warna_track)

    html_kartu = f"""<div class="sensor-card">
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
</div>"""
    st.markdown(html_kartu, unsafe_allow_html=True)

def _siapkan_sumbu_x_berurutan(df_chart):
    if df_chart.empty:
        return pd.DataFrame(), [], ([], [], [])

    df_s = df_chart.copy()
    df_s["Waktu_WIB"] = pd.to_datetime(df_s["Waktu_WIB"], errors="coerce")
    if "entry_id" in df_s.columns:
        df_s["_ord"] = pd.to_numeric(df_s["entry_id"], errors="coerce")
        df_s = df_s.sort_values(["_ord", "Waktu_WIB"], na_position="last").reset_index(drop=True)
    else:
        df_s = df_s.sort_values("Waktu_WIB", na_position="last").reset_index(drop=True)

    n = len(df_s)
    x_idx = list(range(1, n + 1))
    step = max(1, n // 6)
    tick_vals = [x_idx[i] for i in range(0, n, step)]
    if x_idx[-1] not in tick_vals:
        tick_vals.append(x_idx[-1])

    tick_text = [
        df_s.loc[v - 1, "Waktu_WIB"].strftime("%H:%M<br>%d %b")
        if pd.notna(df_s.loc[v - 1, "Waktu_WIB"]) else f"#{v}"
        for v in tick_vals
    ]
    hover_waktu = [
        df_s.loc[v - 1, "Waktu_WIB"].strftime("%d %b %Y %H:%M:%S WIB")
        if pd.notna(df_s.loc[v - 1, "Waktu_WIB"]) else "-"
        for v in x_idx
    ]
    return df_s, x_idx, (tick_vals, tick_text, hover_waktu)

def render_grafik_tren(df_chart, tinggi_chart=250):
    df_s, x_idx, (tick_vals, tick_text, hover_waktu) = _siapkan_sumbu_x_berurutan(df_chart)
    if df_s.empty:
        st.info("Tidak ada data untuk ditampilkan pada grafik.")
        return

    g_kiri, g_kanan = st.columns(2)

    with g_kiri:
        with st.container(border=True):
            st.markdown('<div class="chart-title">TREN EC DAN TDS</div>', unsafe_allow_html=True)
            fig_ec_tds = go.Figure()

            ec_tds_max = float(
                pd.concat([
                    pd.to_numeric(df_s["EC"], errors="coerce"),
                    pd.to_numeric(df_s["TDS"], errors="coerce")
                ]).max()
            )
            y_top = max(1200.0, ec_tds_max * 1.1) if pd.notna(ec_tds_max) else 1200.0

            fig_ec_tds.add_hrect(y0=600, y1=1000, fillcolor="rgba(41, 128, 185, 0.12)", line_width=0)
            fig_ec_tds.add_hrect(y0=300, y1=600, fillcolor="rgba(39, 174, 96, 0.10)", line_width=0)

            fig_ec_tds.add_trace(
                go.Scatter(
                    x=x_idx, y=df_s["EC"], customdata=hover_waktu,
                    mode="lines+markers", name="EC (µS/cm)",
                    line=dict(color="#2980b9", width=2.2, shape="linear"),
                    marker=dict(size=4.5, color="#2980b9"),
                    hovertemplate="%{customdata}<br><b>EC</b>: %{y:.2f} µS/cm<extra></extra>"
                )
            )
            fig_ec_tds.add_trace(
                go.Scatter(
                    x=x_idx, y=df_s["TDS"], customdata=hover_waktu,
                    mode="lines+markers", name="TDS (ppm)",
                    line=dict(color="#27ae60", width=2.2, shape="linear"),
                    marker=dict(size=4.5, color="#27ae60"),
                    hovertemplate="%{customdata}<br><b>TDS</b>: %{y:.2f} ppm<extra></extra>"
                )
            )

            fig_ec_tds.update_layout(
                height=tinggi_chart,
                margin=dict(l=52, r=20, t=24, b=38),
                plot_bgcolor="white", paper_bgcolor="white",
                font=dict(color="#142638", size=10),
                legend=dict(
                    orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
                    font=dict(color="#142638", size=10)
                ),
                hovermode="x unified"
            )
            fig_ec_tds.update_xaxes(
                tickmode="array", tickvals=tick_vals, ticktext=tick_text,
                showgrid=False, tickfont=dict(color="#142638", size=9), automargin=True
            )
            fig_ec_tds.update_yaxes(
                title_text="EC (µS/cm) / TDS (ppm)",
                range=[0, y_top],
                dtick=300 if y_top <= 1200 else None,
                gridcolor="#e2e8f0",
                automargin=True
            )
            st.plotly_chart(fig_ec_tds, use_container_width=True, theme=None)

    with g_kanan:
        with st.container(border=True):
            st.markdown('<div class="chart-title">TREN KEKERUHAN</div>', unsafe_allow_html=True)
            turb_max = float(pd.to_numeric(df_s["Turbidity"], errors="coerce").max())
            y_turb_top = max(6.0, turb_max * 1.15) if pd.notna(turb_max) else 6.0

            fig_turb = go.Figure()
            fig_turb.add_trace(
                go.Scatter(
                    x=x_idx, y=df_s["Turbidity"], customdata=hover_waktu,
                    mode="lines+markers", name="Turbidity",
                    line=dict(color="#7d3c98", width=2.0, shape="linear"),
                    marker=dict(size=5, color="#7d3c98"),
                    hovertemplate="%{customdata}<br><b>Turbidity</b>: %{y:.2f} NTU<extra></extra>"
                )
            )
            fig_turb.update_layout(
                height=tinggi_chart,
                margin=dict(l=50, r=20, t=24, b=38),
                plot_bgcolor="white", paper_bgcolor="white",
                font=dict(color="#142638", size=10),
                showlegend=False, hovermode="closest"
            )
            fig_turb.update_xaxes(
                tickmode="array", tickvals=tick_vals, ticktext=tick_text,
                showgrid=False, tickfont=dict(color="#142638", size=9), automargin=True
            )
            fig_turb.update_yaxes(
                title_text="Kekeruhan (NTU)", range=[0, y_turb_top],
                gridcolor="#e2e8f0", automargin=True
            )
            st.plotly_chart(fig_turb, use_container_width=True, theme=None)

    with st.container(border=True):
        st.markdown(
            '<div style="text-align:center;font-weight:600;font-size:0.95rem;color:#2b7bb9;margin-bottom:2px;">Suhu</div>',
            unsafe_allow_html=True
        )
        suhu_series = (
            pd.to_numeric(df_s["Suhu"], errors="coerce")
            if "Suhu" in df_s.columns
            else pd.Series([float("nan")] * len(df_s))
        )
        fig_suhu = go.Figure()
        fig_suhu.add_trace(
            go.Scatter(
                x=x_idx, y=suhu_series, customdata=hover_waktu,
                mode="lines+markers", name="Suhu",
                line=dict(color="#c0392b", width=1.6, shape="linear"),
                marker=dict(size=6, color="#c0392b"),
                hovertemplate="%{customdata}<br><b>Suhu</b>: %{y:.1f} °C<extra></extra>"
            )
        )
        fig_suhu.update_layout(
            height=tinggi_chart,
            margin=dict(l=52, r=20, t=12, b=42),
            plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
            font=dict(color="#2b7bb9", size=10),
            showlegend=False, hovermode="closest"
        )
        fig_suhu.update_xaxes(
            title_text="Date", title_font=dict(color="#2b7bb9", size=11, weight="bold"),
            tickmode="array", tickvals=tick_vals, ticktext=tick_text,
            showgrid=False, showline=True, linecolor="#94a3b8",
            tickfont=dict(color="#334155", size=9.5), automargin=True
        )
        fig_suhu.update_yaxes(
            title_text="Suhu", title_font=dict(color="#2b7bb9", size=11, weight="bold"),
            autorange=True, tickformat=".1f",
            showgrid=True, gridcolor="#e2e8f0", showline=True, linecolor="#94a3b8",
            tickfont=dict(color="#334155", size=9.5), automargin=True
        )
        st.plotly_chart(fig_suhu, use_container_width=True, theme=None)

# ==========================================
# 6. KONTROL SIDEBAR
# ==========================================
with st.sidebar:
    st.header("⚙️ Pengaturan Dashboard")
    st.session_state.suhu_udara = st.number_input(
        "Suhu Udara Acuan (°C)",
        min_value=0.0,
        max_value=60.0,
        value=float(st.session_state.suhu_udara),
        step=0.5,
        key="sb_suhu_udara",
        help="Batas suhu air Permenkes dihitung sebagai Suhu Udara + 3 °C"
    )
    st.caption(f"Batas suhu air aktif: ≤ {hitung_batas_suhu_maks(st.session_state.suhu_udara):.1f} °C")
    st.checkbox(
        "Tampilkan Seluruh Data Log (Maks. 8000)",
        value=st.session_state.tampilkan_semua,
        key="sb_semua",
        on_change=ubah_mode_dari_sidebar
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
# 7. PENARIKAN DATA & RENDER UTAMA
# ==========================================
jumlah_tarik = 8000 if st.session_state.tampilkan_semua else st.session_state.jumlah_tampil
batas_suhu_maks = hitung_batas_suhu_maks(st.session_state.suhu_udara)

try:
    df, total_entri_channel = ambil_data_thingspeak(CHANNEL_ID, READ_API_KEY, jumlah_tarik)

    if df.empty:
        st.warning("Belum ada data di ThingSpeak Channel 3607926.")
        st.stop()

    df["Status_Teks"] = df.apply(lambda r: evaluasi_status_baris(r, batas_suhu_maks), axis=1)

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

    halaman = st.radio(
        "Navigasi Halaman",
        options=DAFTAR_HALAMAN,
        key="halaman_aktif",
        horizontal=True,
        label_visibility="collapsed"
    )

    components.html("""<script>
(function() {
    const doc = window.parent.document;
    function bersihkanRadioNavigasi() {
        const groups = doc.querySelectorAll('div[data-testid="stRadio"] div[role="radiogroup"]');
        groups.forEach((group) => {
            const labels = group.querySelectorAll('label');
            const isNav = Array.from(labels).some(lbl =>
                ["Dashboard", "Detail Parameter", "Log Data", "Pengaturan"].includes(lbl.innerText.trim())
            );
            if (!isNav) return;

            labels.forEach((lbl) => {
                const children = Array.from(lbl.children);
                children.forEach((ch) => {
                    const txt = (ch.innerText || "").trim();
                    const hasInput = ch.querySelector && ch.querySelector('input[type="radio"]');
                    if (hasInput || (!txt && ch.tagName !== "P")) {
                        ch.style.setProperty("display", "none", "important");
                        ch.style.setProperty("width", "0px", "important");
                        ch.style.setProperty("height", "0px", "important");
                        ch.style.setProperty("margin", "0px", "important");
                        ch.style.setProperty("padding", "0px", "important");
                    }
                });
                const inp = lbl.querySelector('input[type="radio"]');
                if (inp) {
                    inp.style.setProperty("display", "none", "important");
                }
            });
        });
    }
    bersihkanRadioNavigasi();
    const observer = new MutationObserver(bersihkanRadioNavigasi);
    observer.observe(doc.body, { childList: true, subtree: true });
})();
</script>""", height=0)

    if halaman == "Dashboard":
        interval_dash = "20s" if st.session_state.auto_refresh else None

        @st.fragment(run_every=interval_dash)
        def render_tab_dashboard():
            st.markdown('<div class="dash-content">', unsafe_allow_html=True)

            df_live, _ = ambil_data_thingspeak(CHANNEL_ID, READ_API_KEY, jumlah_tarik)
            if df_live.empty:
                st.markdown('</div>', unsafe_allow_html=True)
                return

            batas_suhu_live = hitung_batas_suhu_maks(st.session_state.suhu_udara)
            df_live["Status_Teks"] = df_live.apply(lambda r: evaluasi_status_baris(r, batas_suhu_live), axis=1)
            terbaru_live = df_live.iloc[-1]

            render_pita_suhu_baterai(
                terbaru_live["Suhu"],
                terbaru_live["Baterai"],
                terbaru_live["Baterai_Raw"],
                batas_suhu_live
            )

            col1, col2, col3 = st.columns(3)

            ikon_ec = '<svg width="15" height="15" viewBox="0 0 24 24" fill="#2980b9"><path d="M13 2L3 14h7l-1 8 10-12h-7l1-8z"/></svg>'
            ikon_tds = '<svg width="15" height="15" viewBox="0 0 24 24" fill="#27ae60"><path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>'
            ikon_turb = '<svg width="15" height="15" viewBox="0 0 24 24" fill="#7d3c98"><circle cx="12" cy="12" r="7"/><circle cx="6" cy="17" r="2"/><circle cx="18" cy="7" r="1.5"/></svg>'

            with col1:
                render_kartu_sensor(
                    judul="DAYA HANTAR LISTRIK (EC)",
                    ikon_svg=ikon_ec,
                    nilai_str=f"{terbaru_live['EC']:.0f} µS/cm",
                    nilai_angka=terbaru_live["EC"],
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
                    nilai_str=f"{terbaru_live['TDS']:.0f} ppm",
                    nilai_angka=terbaru_live["TDS"],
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
                    nilai_str=f"{terbaru_live['Turbidity']:.1f} NTU",
                    nilai_angka=terbaru_live["Turbidity"],
                    maks_skala=6,
                    batas_aman=BATAS_TURBIDITY,
                    teks_batas=f"BATAS PERMENKES: {BATAS_TURBIDITY} NTU",
                    warna_utama="#7d3c98",
                    warna_track="#ebdef0"
                )

            suhu_aman = pd.isna(terbaru_live["Suhu"]) or (float(terbaru_live["Suhu"]) <= batas_suhu_live)
            semua_aman = (
                (terbaru_live["EC"] <= BATAS_EC)
                and (terbaru_live["TDS"] <= BATAS_TDS)
                and (terbaru_live["Turbidity"] <= BATAS_TURBIDITY)
                and suhu_aman
            )

            if semua_aman:
                st.markdown("""<div class="status-banner-ok">
<div class="banner-main">STATUS KUALITAS AIR: BAIK (AMAN DIGUNAKAN)</div>
<div class="banner-sub">PARAMETER MEMENUHI SYARAT (Permenkes No. 2 Tahun 2023)</div>
</div>
<div class="rec-row">
<div class="rec-arrow">↳</div>
<div class="rec-box-ok">REKOMENDASI: AIR DAPAT DIGUNAKAN UNTUK KEPERLUAN DOMESTIK. PERTAHANKAN PEMANTAUAN RUTIN DAN PERAWATAN SUMUR.</div>
</div>""", unsafe_allow_html=True)

                components.html("""<script>
if (window.parent && window.parent.AndroidAlarmBridge) {
    window.parent.AndroidAlarmBridge.resetWaterAlert();
}
</script>""", height=0)
            else:
                st.markdown(f"""<div class="status-banner-bad">
<div class="banner-main">STATUS KUALITAS AIR: TIDAK MEMENUHI SYARAT (WASPADA)</div>
<div class="banner-sub">{terbaru_live['Status_Teks']} (Permenkes No. 2 Tahun 2023)</div>
</div>
<div class="rec-row">
<div class="rec-arrow" style="color:#c0392b !important;">↳</div>
<div class="rec-box-bad">REKOMENDASI: LAKUKAN PENYARINGAN / FILTRASI SEBELUM DIGUNAKAN UNTUK KEPERLUAN DOMESTIK DAN PERIKSA KONDISI SUMUR.</div>
</div>""", unsafe_allow_html=True)

                components.html("""<script>
if (window.parent && window.parent.AndroidAlarmBridge) {
    window.parent.AndroidAlarmBridge.triggerWaterAlert(
        "PERINGATAN KUALITAS AIR!",
        "Parameter air sumur FTG melewati batas aman Permenkes!"
    );
}
</script>""", height=0)

            st.markdown('</div>', unsafe_allow_html=True)

        render_tab_dashboard()

    elif halaman == "Detail Parameter":
        st.subheader(f"Ringkasan Statistik Pengukuran ({len(df):,} Data)")
        suhu_valid = pd.to_numeric(df["Suhu"], errors="coerce").dropna()
        bat_valid = pd.to_numeric(df["Baterai"], errors="coerce").dropna()

        stat_df = pd.DataFrame({
            "Parameter": [
                "Daya Hantar Listrik (EC)",
                "Total Padatan Terlarut (TDS)",
                "Kekeruhan (Turbidity)",
                "Temperatur Air (Suhu)",
                "Status Baterai Perangkat"
            ],
            "Satuan": ["µS/cm", "ppm", "NTU", "°C", "%"],
            "Nilai Terkini": [
                round(terbaru["EC"], 2),
                round(terbaru["TDS"], 2),
                round(terbaru["Turbidity"], 2),
                round(float(terbaru["Suhu"]), 2) if pd.notna(terbaru["Suhu"]) else None,
                round(float(terbaru["Baterai"]), 1) if pd.notna(terbaru["Baterai"]) else None
            ],
            "Rata-rata": [
                round(df["EC"].mean(), 2),
                round(df["TDS"].mean(), 2),
                round(df["Turbidity"].mean(), 2),
                round(suhu_valid.mean(), 2) if not suhu_valid.empty else None,
                round(bat_valid.mean(), 1) if not bat_valid.empty else None
            ],
            "Minimum": [
                round(df["EC"].min(), 2),
                round(df["TDS"].min(), 2),
                round(df["Turbidity"].min(), 2),
                round(suhu_valid.min(), 2) if not suhu_valid.empty else None,
                round(bat_valid.min(), 1) if not bat_valid.empty else None
            ],
            "Maksimum": [
                round(df["EC"].max(), 2),
                round(df["TDS"].max(), 2),
                round(df["Turbidity"].max(), 2),
                round(suhu_valid.max(), 2) if not suhu_valid.empty else None,
                round(bat_valid.max(), 1) if not bat_valid.empty else None
            ],
            "Batas Permenkes": [
                f"≤ {BATAS_EC} µS/cm",
                f"≤ {BATAS_TDS} ppm",
                f"≤ {BATAS_TURBIDITY} NTU",
                f"≤ {batas_suhu_maks:.1f} °C (Suhu udara {st.session_state.suhu_udara:.1f} + 3)",
                f"> {BATAS_BATERAI_RENDAH:.0f}%"
            ]
        })
        st.dataframe(stat_df, use_container_width=True, hide_index=True)

    elif halaman == "Log Data":
        st.subheader("Riwayat & Grafik Data Bank ThingSpeak (WIB)")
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

        # Bagian Grafik Data Log
        st.markdown("### Grafik Tren Data Log")
        render_grafik_tren(df_filtered, tinggi_chart=250)

        # Bagian Tabel Log Data
        st.markdown("### Tabel Data Log")
        df_urut = df_filtered.sort_values(by="entry_id", ascending=False).reset_index(drop=True)
        df_tampil = pd.DataFrame({
            "entry_id": df_urut["entry_id"].astype(int),
            "Tanggal": df_urut["Waktu_WIB"].apply(format_tanggal_indonesia).astype(str),
            "Jam": df_urut["Waktu_WIB"].apply(format_jam_indonesia).astype(str),
            "EC": df_urut["EC"].astype(float),
            "TDS": df_urut["TDS"].astype(float),
            "Turbidity": df_urut["Turbidity"].astype(float),
            "Suhu (°C)": pd.to_numeric(df_urut["Suhu"], errors="coerce"),
            "Baterai (%)": pd.to_numeric(df_urut["Baterai"], errors="coerce"),
            "Status": df_urut["Status_Teks"].astype(str)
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
                st.button(
                    "📋 Muat Semua Data Log (Maks. 8000)",
                    use_container_width=True,
                    on_click=aktifkan_semua_data,
                    key="btn_muat_semua_log"
                )

        st.dataframe(
            df_tampil,
            use_container_width=True,
            hide_index=True,
            height=420,
            key="tabel_log_data_utama",
            column_config={
                "entry_id": st.column_config.NumberColumn("entry_id", width="small", pinned=True),
                "Tanggal": st.column_config.TextColumn("Tanggal", width="medium"),
                "Jam": st.column_config.TextColumn("Jam", width="small"),
                "EC": st.column_config.NumberColumn("EC", width="small", format="%.2f"),
                "TDS": st.column_config.NumberColumn("TDS", width="small", format="%.2f"),
                "Turbidity": st.column_config.NumberColumn("Turbidity", width="small", format="%.2f"),
                "Suhu (°C)": st.column_config.NumberColumn("Suhu (°C)", width="small", format="%.1f"),
                "Baterai (%)": st.column_config.NumberColumn("Baterai (%)", width="small", format="%.0f%%"),
                "Status": st.column_config.TextColumn("Status", width="large"),
            }
        )

    elif halaman == "Pengaturan":
        st.subheader("Kontrol Pembaruan & Jumlah Data Historis")
        st.info(f"Terhubung ke ThingSpeak Channel ID: **{CHANNEL_ID}** | Total rekaman historis di server: **{total_entri_channel:,} titik**.")

        st.session_state.suhu_udara = st.number_input(
            "Suhu Udara Acuan (°C) — Batas Permenkes Suhu Air = Suhu Udara + 3 °C:",
            min_value=0.0,
            max_value=60.0,
            value=float(st.session_state.suhu_udara),
            step=0.5,
            key="input_suhu_udara_pengaturan"
        )
        st.caption(
            f"Ambang batas suhu air aktif: **≤ {batas_suhu_maks:.1f} °C** "
            f"({st.session_state.suhu_udara:.1f} °C + {TOLERANSI_SUHU_UDARA:.1f} °C)."
        )

        opsi_radio = ["Batasi Jumlah Data Terbaru (Slider)", "Tampilkan Seluruh Data Log (Maks. 8000)"]
        if "radio_mode_data" not in st.session_state:
            st.session_state.radio_mode_data = opsi_radio[1] if st.session_state.tampilkan_semua else opsi_radio[0]

        st.radio(
            "Pilih Mode Jumlah Data Historis:",
            options=opsi_radio,
            key="radio_mode_data",
            on_change=ubah_mode_dari_radio
        )

        wadah_slider_pengaturan = st.empty()
        if not st.session_state.tampilkan_semua:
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
            wadah_slider_pengaturan.empty()

        st.session_state.auto_refresh = st.toggle(
            "Auto-Refresh Otomatis (setiap 20 detik)",
            value=st.session_state.auto_refresh,
            key="toggle_auto_refresh"
        )

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("✅ Terapkan Jumlah Data", use_container_width=True, key="btn_terapkan_data"):
                st.cache_data.clear()
                st.rerun()
        with col_btn2:
            if st.button("🔄 Paksa Muat Ulang Data dari ThingSpeak", use_container_width=True, key="btn_muat_ulang_ts"):
                st.cache_data.clear()
                st.rerun()

except Exception as e:
    st.error(f"Terjadi kendala koneksi ke ThingSpeak: {e}")

# Footer Kredit Pembuat Aplikasi
st.markdown("""<div class="compact-footer">Created by Kelompok Capstone A1 2026 — Teknik Geologi FTG Unpad &nbsp;|&nbsp; Sistem Pemantauan Kualitas Air Sumur</div>""", unsafe_allow_html=True)
