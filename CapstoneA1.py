import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math
import calendar
from datetime import datetime

CHANNEL_ID = "3607926"
READ_API_KEY = "FUM1AGRRH426SGSW"

FIELD_TDS = "field1"
FIELD_EC = "field2"
FIELD_TURBIDITY = "field3"
FIELD_STATUS = "field4"
FIELD_SUHU = "field5"
FIELD_BATERAI = "field6"

BATAS_EC = 600
BATAS_TDS = 300
BATAS_TURBIDITY = 3
BATAS_SUHU_MIN = 15.0
BATAS_SUHU_MAX = 35.0
BATAS_BATERAI_RENDAH = 20.0

NAMA_BULAN_LIST = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
NAMA_HARI_DICT = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis", 4: "Jumat", 5: "Sabtu", 6: "Minggu"}
OPSI_NAMA_HARI = ["Semua Hari", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
DAFTAR_HALAMAN = ["Dashboard", "Detail Parameter", "Log Data", "Pengaturan"]

st.set_page_config(page_title="Sistem Pemantauan Kualitas Air Sumur FTG Unpad", page_icon="💧", layout="wide", initial_sidebar_state="collapsed")

CSS_STYLE = """<style>
:root, html, body, .stApp { color-scheme: light !important; --primary-color: #229954 !important; --background-color: #eef2f6 !important; --secondary-background-color: #ffffff !important; --text-color: #142638 !important; font-family: 'Segoe UI', Roboto, sans-serif !important; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background-color: #eef2f6 !important; color: #142638 !important; }
html, body, #root, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"], section.main, .main .block-container { overflow-x: hidden !important; overflow-y: auto !important; height: auto !important; min-height: 100vh !important; }
[data-testid="stHeader"] { height: 0.4rem !important; min-height: 0.4rem !important; background-color: transparent !important; }
[data-testid="stHeader"] *, [data-testid="stToolbar"] *, [data-testid="stDecoration"] { color: #142638 !important; }
.block-container { padding: 0.45rem 0.9rem 0.6rem 0.9rem !important; max-width: 100% !important; }
.main-title { font-size: 1.38rem; font-weight: 800; color: #142638 !important; letter-spacing: -0.4px; margin-bottom: 0px; line-height: 1.12; }
.sub-title { font-size: 0.72rem; font-weight: 600; color: #334155 !important; margin-bottom: 4px; line-height: 1.15; }
.st-key-halaman_aktif { margin-bottom: 4px !important; }
.st-key-halaman_aktif div[role="radiogroup"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap !important; align-items: center !important; gap: 24px !important; border-bottom: 1px solid #cbd5e1 !important; margin-bottom: 2px !important; }
.st-key-halaman_aktif div[role="radiogroup"] > label { background: transparent !important; border: none !important; border-bottom: 2.5px solid transparent !important; border-radius: 0 !important; padding: 2px 2px 6px 2px !important; margin: 0 !important; cursor: pointer !important; }
.st-key-halaman_aktif div[role="radiogroup"] > label > div:first-child, .st-key-halaman_aktif div[role="radiogroup"] > label input[type="radio"], .st-key-halaman_aktif div[role="radiogroup"] > label svg { display: none !important; width: 0 !important; height: 0 !important; opacity: 0 !important; }
.st-key-halaman_aktif div[role="radiogroup"] > label p { color: #1e293b !important; -webkit-text-fill-color: #1e293b !important; font-weight: 600 !important; font-size: 0.90rem !important; margin: 0 !important; }
.st-key-halaman_aktif div[role="radiogroup"] > label:has(input:checked) { border-bottom: 2.5px solid #b91c1c !important; }
.st-key-halaman_aktif div[role="radiogroup"] > label:has(input:checked) p { color: #b91c1c !important; -webkit-text-fill-color: #b91c1c !important; font-weight: 700 !important; }
.dash-content [data-testid="stVerticalBlock"] { gap: 0.30rem !important; }
.dash-content iframe { display: none !important; height: 0px !important; min-height: 0px !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p, [data-testid="stAlert"] p, [data-testid="stWidgetLabel"] p { color: #142638 !important; }
.stDownloadButton button, .stButton button { background-color: #ffffff !important; color: #142638 !important; border: 1px solid #cbd5e1 !important; font-weight: 700 !important; }
.mini-telemetry-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 3px; }
.mini-pill { background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 5px 10px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(15,23,42,0.04); }
.mini-pill-left { display: flex; align-items: center; gap: 6px; }
.mini-pill-title { font-size: 0.72rem; font-weight: 800; color: #334155 !important; }
.mini-pill-right { display: flex; align-items: center; gap: 6px; }
.mini-pill-val { font-size: 0.92rem; font-weight: 800; color: #142638 !important; }
.mini-badge-ok { background: #dcfce7; color: #166534 !important; border: 1px solid #bbf7d0; font-size: 0.62rem; font-weight: 800; padding: 1px 6px; border-radius: 999px; }
.mini-badge-warn { background: #fef3c7; color: #92400e !important; border: 1px solid #fde68a; font-size: 0.62rem; font-weight: 800; padding: 1px 6px; border-radius: 999px; }
.mini-badge-bad { background: #fee2e2; color: #991b1b !important; border: 1px solid #fecaca; font-size: 0.62rem; font-weight: 800; padding: 1px 6px; border-radius: 999px; }
.sensor-card { background-color: #ffffff; border-radius: 10px; padding: 7px 14px; box-shadow: 0 2px 6px rgba(15,23,42,0.05); border: 1px solid #e2e8f0; margin-bottom: 3px; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 800; font-size: 0.84rem; color: #142638 !important; margin-bottom: 1px; }
.card-body { display: flex; align-items: center; justify-content: space-between; margin: 1px 0 3px 0; }
.card-value { font-size: 1.48rem; font-weight: 800; color: #142638 !important; letter-spacing: -0.4px; padding-right: 4px; }
.card-footer { display: flex; justify-content: space-between; font-size: 0.68rem; font-weight: 700; color: #334155 !important; border-top: 1px solid #f1f5f9; padding-top: 3px; }
.status-ok { color: #1e8449 !important; }
.status-warn { color: #c0392b !important; }
.status-banner-ok { background-color: #229954; color: #ffffff !important; border-radius: 8px; padding: 7px 14px; text-align: center; margin: 2px 0 3px 0; }
.status-banner-bad { background-color: #c0392b; color: #ffffff !important; border-radius: 8px; padding: 7px 14px; text-align: center; margin: 2px 0 3px 0; }
.banner-main { font-size: 1.00rem; font-weight: 800; color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; line-height: 1.16; }
.banner-sub { font-size: 0.73rem; font-weight: 500; color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; opacity: 0.95; margin-top: 1px; line-height: 1.16; }
.rec-row { display: flex; align-items: center; gap: 8px; margin-bottom: 3px; }
.rec-arrow { font-size: 1.15rem; font-weight: 800; color: #229954 !important; line-height: 1; }
.rec-box-ok { flex: 1; background-color: #229954; color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; border-radius: 6px; padding: 6px 12px; font-size: 0.73rem; font-weight: 700; line-height: 1.18; }
.rec-box-bad { flex: 1; background-color: #c0392b; color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; border-radius: 6px; padding: 6px 12px; font-size: 0.73rem; font-weight: 700; line-height: 1.18; }
div[data-testid="stVerticalBlockBorderWrapper"] { background-color: #ffffff !important; border-radius: 10px !important; border: 1px solid #e2e8f0 !important; padding: 8px 10px 4px 10px !important; margin-bottom: 10px !important; }
.chart-title { font-size: 0.86rem; font-weight: 800; color: #142638 !important; margin-bottom: 2px; }
.compact-footer { text-align: center; margin-top: 6px; padding-top: 4px; border-top: 1px solid #cbd5e1; font-size: 0.70rem; font-weight: 600; color: #475569; }
</style>"""
st.markdown(CSS_STYLE, unsafe_allow_html=True)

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
    st.session_state.radio_mode_data = "Tampilkan Seluruh Data Log (Maks. 8000)" if st.session_state.tampilkan_semua else "Batasi Jumlah Data Terbaru (Slider)"
    st.cache_data.clear()

def konversi_baterai_persen(nilai_raw):
    if pd.isna(nilai_raw):
        return float("nan")
    val = float(nilai_raw)
    if val <= 0:
        return 0.0
    if val <= 5.0:
        return max(0.0, min(100.0, ((val - 3.0) / 1.2) * 100.0))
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
    df["Suhu"] = pd.to_numeric(df[FIELD_SUHU], errors="coerce").astype(float) if FIELD_SUHU in df.columns else float("nan")
    if FIELD_BATERAI in df.columns:
        df["Baterai_Raw"] = pd.to_numeric(df[FIELD_BATERAI], errors="coerce").astype(float)
        df["Baterai"] = df["Baterai_Raw"].apply(konversi_baterai_persen).astype(float)
    else:
        df["Baterai_Raw"] = float("nan")
        df["Baterai"] = float("nan")
    status_bawaan = df["Kode_Status"].apply(lambda x: "AMAN - Memenuhi baku mutu" if x == 0 else "TIDAK AMAN - Melewati ambang batas")
    df["Status_Teks"] = df["status"].replace("", pd.NA).fillna(status_bawaan) if "status" in df.columns else status_bawaan
    return df, total_channel

def buat_opsi_tanggal_bernama(tahun, bulan):
    jumlah_tanggal = calendar.monthrange(int(tahun), int(bulan))[1]
    return [f"{tgl:02d} ({NAMA_HARI_DICT[datetime(int(tahun), int(bulan), tgl).weekday()]})" for tgl in range(1, jumlah_tanggal + 1)]

def format_tanggal_indonesia(ts):
    return f"{NAMA_HARI_DICT[ts.weekday()]}, {ts.day:02d} {NAMA_BULAN_LIST[ts.month - 1]} {ts.year}"

def format_jam_indonesia(ts):
    return f"{ts.strftime('%H:%M:%S')} WIB"

def format_waktu_indonesia(ts):
    return f"{format_tanggal_indonesia(ts)} {format_jam_indonesia(ts)}"

def render_pita_suhu_baterai(suhu_val, baterai_val, baterai_raw):
    if pd.isna(suhu_val):
        teks_suhu, badge_suhu, kelas_suhu, warna_suhu = "-- °C", "MENUNGGU", "mini-badge-warn", "#64748b"
    else:
        suhu_f = float(suhu_val)
        teks_suhu = f"{suhu_f:.1f} °C"
        if BATAS_SUHU_MIN <= suhu_f <= BATAS_SUHU_MAX:
            badge_suhu, kelas_suhu, warna_suhu = "NORMAL", "mini-badge-ok", "#0284c7"
        else:
            badge_suhu = "TINGGI" if suhu_f > BATAS_SUHU_MAX else "RENDAH"
            kelas_suhu, warna_suhu = "mini-badge-warn", "#d97706"

    if pd.isna(baterai_val):
        teks_bat, badge_bat, kelas_bat, warna_bat, lebar_isi = "-- %", "MENUNGGU", "mini-badge-warn", "#64748b", 0
    else:
        bat_f = float(baterai_val)
        info_volt = f" ({float(baterai_raw):.2f}V)" if (pd.notna(baterai_raw) and float(baterai_raw) <= 5.0) else ""
        teks_bat = f"{bat_f:.0f}%{info_volt}"
        lebar_isi = max(1, int((bat_f / 100.0) * 14))
        if bat_f > 50:
            badge_bat, kelas_bat, warna_bat = "BAIK", "mini-badge-ok", "#16a34a"
        elif bat_f > BATAS_BATERAI_RENDAH:
            badge_bat, kelas_bat, warna_bat = "CUKUP", "mini-badge-warn", "#d97706"
        else:
            badge_bat, kelas_bat, warna_bat = "LEMAH", "mini-badge-bad", "#dc2626"

    ikon_suhu = f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="{warna_suhu}" stroke-width="2.2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>'
    ikon_bat = f'<svg width="18" height="13" viewBox="0 0 24 16" fill="none"><rect x="1" y="2" width="18" height="12" rx="2.5" stroke="{warna_bat}" stroke-width="2"/><rect x="3" y="4" width="{lebar_isi}" height="8" rx="1" fill="{warna_bat}"/><path d="M21 6V10" stroke="{warna_bat}" stroke-width="2.2"/></svg>'
    html_pita = f'<div class="mini-telemetry-row"><div class="mini-pill"><div class="mini-pill-left">{ikon_suhu}<span class="mini-pill-title">TEMPERATUR (SUHU)</span></div><div class="mini-pill-right"><span class="mini-pill-val">{teks_suhu}</span><span class="{kelas_suhu}">{badge_suhu}</span></div></div><div class="mini-pill"><div class="mini-pill-left">{ikon_bat}<span class="mini-pill-title">STATUS BATERAI</span></div><div class="mini-pill-right"><span class="mini-pill-val">{teks_bat}</span><span class="{kelas_bat}">{badge_bat}</span></div></div></div>'
    st.markdown(html_pita, unsafe_allow_html=True)

def buat_svg_gauge(nilai, maks_skala, warna_utama, warna_track):
    rasio = max(0.0, min(float(nilai) / float(maks_skala), 1.0))
    sudut_rad = math.pi * (1.0 - rasio)
    cx, cy, r = 56, 52, 40
    x_end = cx + r * math.cos(sudut_rad)
    y_end = cy - r * math.sin(sudut_rad)
    x_jarum = cx + (r - 8) * math.cos(sudut_rad)
    y_jarum = cy - (r - 8) * math.sin(sudut_rad)
    return f'<svg width="112" height="58" viewBox="0 0 112 58"><path d="M 16 52 A 40 40 0 0 1 96 52" fill="none" stroke="{warna_track}" stroke-width="10" stroke-linecap="round"/><path d="M 16 52 A 40 40 0 0 1 {x_end:.1f} {y_end:.1f}" fill="none" stroke="{warna_utama}" stroke-width="10" stroke-linecap="round"/><line x1="{cx}" y1="{cy}" x2="{x_jarum:.1f}" y2="{y_jarum:.1f}" stroke="{warna_utama}" stroke-width="3" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="4" fill="{warna_utama}"/></svg>'

def render_kartu_sensor(judul, ikon_svg, nilai_str, nilai_angka, maks_skala, batas_aman, teks_batas, warna_utama, warna_track):
    aman = nilai_angka <= batas_aman
    teks_status = "STATUS: BAIK (±5%)" if aman else "STATUS: MELEBIHI BATAS"
    kelas_status = "status-ok" if aman else "status-warn"
    gauge_svg = buat_svg_gauge(nilai_angka, maks_skala, warna_utama, warna_track)
    html_kartu = f'<div class="sensor-card"><div class="card-header"><span>{judul}</span><span>{ikon_svg}</span></div><div class="card-body"><div>{gauge_svg}</div><div class="card-value">{nilai_str}</div></div><div class="card-footer"><span class="{kelas_status}">{teks_status}</span><span>{teks_batas}</span></div></div>'
    st.markdown(html_kartu, unsafe_allow_html=True)

def render_grafik_tren(df_chart, tinggi_chart=250):
    g_kiri, g_kanan = st.columns(2)
    with g_kiri:
        with st.container(border=True):
            st.markdown('<div class="chart-title">TREN EC DAN TDS</div>', unsafe_allow_html=True)
            fig_ec_tds = make_subplots(specs=[[{"secondary_y": True}]])
            fig_ec_tds.add_hrect(y0=600, y1=1000, fillcolor="rgba(41, 128, 185, 0.12)", line_width=0, secondary_y=False)
            fig_ec_tds.add_trace(go.Scatter(x=df_chart["Waktu_WIB"], y=df_chart["EC"], mode="lines+markers", name="EC", line=dict(color="#2980b9", width=2.2, shape="spline"), marker=dict(size=4)), secondary_y=False)
            fig_ec_tds.add_trace(go.Scatter(
