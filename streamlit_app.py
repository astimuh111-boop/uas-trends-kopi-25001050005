"""
streamlit_app.py
Aplikasi Web Analisis Google Trends
Mata Kuliah Pemrograman Python (Basic Programming)

Menjalankan di laptop:   streamlit run streamlit_app.py
                          (Mac: python3 -m streamlit run streamlit_app.py)
Versi online:            unggah ke GitHub, lalu deploy di share.streamlit.io
                          (langkah lengkap: PANDUAN_ONLINE.md)

Susunan file ini:
    BAGIAN 1  Pengaturan (nama aplikasi, nama tab)   <- paling sering diubah
    BAGIAN 2  Fungsi bantu
    BAGIAN 3  Panel kiri (sidebar): memilih data
    BAGIAN 4  Membaca data
    BAGIAN 5  Angka utama
    BAGIAN 6  Isi setiap tab
"""
import os
import tempfile

import streamlit as st

from utilitas import baca_trends_teks, daftar_kata_kunci, format_tanggal
from analisis import ringkasan, temuan
from grafik import figure_tren, figure_perbandingan, figure_bulanan, figure_dashboard
from laporan import teks_laporan, simpan_semua


# =============================================================================
# BAGIAN 1. PENGATURAN (boleh diubah)
# =============================================================================
NAMA_APLIKASI = "Tren Kopi Kekinian Indonesia"
SUBJUDUL = "Perbandingan minat pencarian Kopi Kenangan, Janji Jiwa, Fore Coffee, Point Coffee, dan Tomoro Coffee di Google Trends."
NAMA_TAB = ["Ringkasan", "Grafik Tren", "Perbandingan", "Per Bulan", "Data", "Unduh Laporan"]

FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

st.set_page_config(page_title=NAMA_APLIKASI, layout="wide")
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: "Source Sans Pro", "Inter", system-ui, sans-serif;
    }

    .judul-pill {
        display: inline-block;
        background-color: #EFE9DF;
        border: 1px solid #DFD5C5;
        color: #845309;
        font-weight: 700;
        font-size: 0.90rem;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }

[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5DEC9;
        border-left: 4px solid #C8B69B;
        border-radius: 10px;
        padding: 14px 16px;
        min-height: 118px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 1px 2px rgba(31, 41, 55, 0.04);
    }

    [data-testid="stMetricLabel"] > div {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        color: #6B5E4C;
        font-weight: 600;
        font-size: 0.88rem;
    }

    [data-testid="stMetricValue"] {
        color: #1F2937;
        font-size: 1.45rem;
        font-weight: 700;
        line-height: 1.25;
        margin-top: 6px;
    }

    [data-testid="stMetricDelta"] {
        color: #15803D !important;
        font-weight: 600;
        font-size: 0.86rem;
        margin-top: 4px;
    }
    [data-testid="stMetricDelta"] svg {
        fill: #15803D !important;
    }
    [data-testid="stMetricDelta"] svg {
        fill: #15803D !important;
    }

    /* Baris tab ke tengah & rapi */
    [data-testid="stTabs"] [data-baseweb="tab-highlight"],
    [data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }
    [data-testid="stTabs"] [role="tablist"] {
        display: flex !important;
        justify-content: center !important;
        flex-wrap: wrap;
        gap: 8px;
        width: fit-content !important;
        max-width: 100% !important;
        margin-inline: auto !important;
        border-bottom: 1px solid #E5DEC9 !important;
        padding-bottom: 4px !important;
    }
    [data-testid="stTabs"] button[role="tab"] {
        padding: 8px 14px;
        font-weight: 600;
    }
# =============================================================================
# BAGIAN 2. FUNGSI BANTU
# =============================================================================
@st.cache_data
def muat_data(teks):
    """Membaca isi file CSV Google Trends. Hasilnya disimpan (cache) agar tidak dihitung ulang."""
    return baca_trends_teks(teks)


def daftar_file_contoh():
    """Nama-nama file CSV di folder data/."""
    if not os.path.isdir(FOLDER_DATA):
        return []
    return sorted(f for f in os.listdir(FOLDER_DATA) if f.lower().endswith(".csv"))


@st.cache_data
def buat_file_laporan(df, nama_sumber):
    """Membuat laporan TXT, Excel, dan PNG, lalu mengembalikan isinya (bytes) untuk diunduh."""
    with tempfile.TemporaryDirectory() as folder:
        hasil = {}
        for path in simpan_semua(df, folder, nama_sumber):
            with open(path, "rb") as f:
                hasil[os.path.basename(path)] = f.read()
    return hasil


# =============================================================================
# BAGIAN 3. PANEL KIRI (SIDEBAR): MEMILIH DATA
# =============================================================================
with st.sidebar:
    st.header("Data")
    sumber = st.radio("Sumber data", ["File di folder data", "Unggah file CSV"])

    teks, nama_file = None, ""
    if sumber == "File di folder data":
        pilihan_file = daftar_file_contoh()
        if pilihan_file:
            nama_file = st.selectbox("Pilih file", pilihan_file)
            with open(os.path.join(FOLDER_DATA, nama_file), encoding="utf-8-sig") as f:
                teks = f.read()
        else:
            st.warning("Folder data/ belum berisi file CSV.")
    else:
        unggahan = st.file_uploader("File CSV dari Google Trends", type=["csv"])
        if unggahan is not None:
            teks = unggahan.getvalue().decode("utf-8-sig", errors="replace")
            nama_file = unggahan.name

    halus = st.checkbox("Haluskan grafik tren (rata-rata 4 periode)")

    with st.expander("Cara mengambil data"):
        st.markdown(
            "1. Buka **trends.google.com**, isi sampai 5 kata kunci.\n"
            "2. Pilih wilayah dan periode.\n"
            "3. Di kotak **Minat seiring waktu**, klik ikon unduh (CSV).\n"
            "4. Unggah file tersebut di sini.\n\n"
            "Nilai Google Trends bersifat relatif (0-100), bukan jumlah pencarian."
        )


# =============================================================================
# BAGIAN 4. MEMBACA DATA
# =============================================================================
st.caption("Dibuat oleh: Asti Muharani (25001050005) - Bisnis Digital")
if "buka_dashboard" not in st.session_state:
    st.session_state.buka_dashboard = False

if not st.session_state.buka_dashboard:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, #FAF7F2 0%, #EFE9DF 100%); border: 1px solid #DFD5C5; border-radius: 16px; padding: 28px 32px; margin: 12px 0 18px 0;">
            <div style="display: inline-block; background-color: #FFFFFF; border: 1px solid #DFD5C5; color: #845309; font-weight: 700; font-size: 0.82rem; padding: 4px 12px; border-radius: 999px; margin-bottom: 12px;">UAS PEMROGRAMAN PYTHON • BISNIS DIGITAL</div>
            <h1 style="margin: 0 0 8px 0; color: #1F2937; font-size: 2.1rem;">Tren Kopi Kekinian Indonesia</h1>
            <p style="margin: 0 0 10px 0; color: #44403C; font-size: 1rem;">Perbandingan minat pencarian Kopi Kenangan, Janji Jiwa, Fore Coffee, Point Coffee, dan Tomoro Coffee di Google Trends.</p>
            <p style="margin: 0; color: #78716C; font-size: 0.9rem;">Dibuat oleh: Asti Muharani (25001050005) • File: kopi_trends.csv</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Dashboard", type="primary"):
        st.session_state.buka_dashboard = True
        st.rerun()
    st.stop()

if st.button("← Kembali ke Halaman Awal"):
    st.session_state.buka_dashboard = False
    st.rerun()
if not st.session_state.buka_dashboard:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, #FAF7F2 0%, #EFE9DF 100%); border: 1px solid #DFD5C5; border-radius: 16px; padding: 28px 32px; margin: 12px 0 18px 0;">
            <div style="display: inline-block; background-color: #FFFFFF; border: 1px solid #DFD5C5; color: #845309; font-weight: 700; font-size: 0.82rem; padding: 4px 12px; border-radius: 999px; margin-bottom: 12px;">UAS PEMROGRAMAN PYTHON • BISNIS DIGITAL</div>
            <h1 style="margin: 0 0 8px 0; color: #1F2937; font-size: 2.1rem;">Tren Kopi Kekinian Indonesia</h1>
            <p style="margin: 0 0 10px 0; color: #44403C; font-size: 1rem;">Perbandingan minat pencarian Kopi Kenangan, Janji Jiwa, Fore Coffee, Point Coffee, dan Tomoro Coffee di Google Trends.</p>
            <p style="margin: 0; color: #78716C; font-size: 0.9rem;">Dibuat oleh: Asti Muharani (25001050005) • File: kopi_trends.csv</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Dashboard", type="primary"):
        st.session_state.buka_dashboard = True
        st.rerun()
    st.stop()

if st.button("← Kembali ke Halaman Awal"):
    st.session_state.buka_dashboard = False
    st.rerun()

if teks is None:
    st.info("Pilih file di panel kiri, atau unggah file CSV dari Google Trends.")
    st.stop()

try:
    df = muat_data(teks)
except ValueError as e:
    st.error(f"File tidak bisa dibaca: {e}")
    st.stop()

kata_kunci = daftar_kata_kunci(df)
ring = ringkasan(df)

st.caption(f"File: {nama_file}  |  {len(df)} periode, {format_tanggal(df['Tanggal'].min())} - "
           f"{format_tanggal(df['Tanggal'].max())}  |  Kata kunci: {', '.join(kata_kunci)}")


# =============================================================================
# BAGIAN 5. ANGKA UTAMA
# =============================================================================
k1, k2, k3, k4 = st.columns(4)
k1.metric("Kata kunci", len(kata_kunci))
k2.metric("Periode", len(df))
k3.metric(f"Paling dicari (rata-rata {ring.iloc[0]['Rata-rata']})", ring.iloc[0]["Kata Kunci"])
naik = ring.sort_values("Kemiringan", ascending=False).iloc[0]
k4.metric("Tren paling naik", naik["Kata Kunci"], f"{naik['Kemiringan']:+.2f} poin/periode")


# =============================================================================
# BAGIAN 6. ISI SETIAP TAB
# =============================================================================
tabs = st.tabs(NAMA_TAB)

with tabs[0]:   # Ringkasan
        kol_kiri, kol_kanan = st.columns([1.85, 1], gap="medium")

        with kol_kiri:
            tabel = ring.copy()
            tabel["Tanggal Puncak"] = tabel["Tanggal Puncak"].map(format_tanggal)
            st.dataframe(
                tabel.drop(columns=["Kemiringan"]),
                hide_index=True,
                width="stretch",
            )

        with kol_kanan:
            merek_teratas = ring.iloc[0]
            merek_terendah = ring.iloc[-1]
            selisih_rata = float(
                merek_teratas["Rata-rata"] - merek_terendah["Rata-rata"]
            )
            with st.container(border=True):
                st.markdown('<span class="judul-pill">Quick Insight</span>', unsafe_allow_html=True)
                st.write(
                    f"Selisih rata-rata **{merek_teratas['Kata Kunci']}** vs "
                    f"**{merek_terendah['Kata Kunci']}** sebesar "
                    f"**{selisih_rata:.1f} poin**."
                )

        with st.container(border=True):
            st.markdown('<span class="judul-pill">Temuan</span>', unsafe_allow_html=True)
            for kalimat in temuan(df):
                st.markdown(f"- {kalimat}")
with tabs[1]:   # Grafik Tren
    st.pyplot(figure_tren(df, halus))

with tabs[2]:   # Perbandingan
    st.pyplot(figure_perbandingan(df))

with tabs[3]:   # Per Bulan
    st.pyplot(figure_bulanan(df))

with tabs[4]:   # Data
    data_tampil = df.copy()
    data_tampil["Tanggal"] = data_tampil["Tanggal"].map(format_tanggal)
    st.dataframe(data_tampil, hide_index=True, width="stretch")

with tabs[5]:   # Unduh Laporan
    st.write("Unduh hasil analisis untuk laporan.")
    file_laporan = buat_file_laporan(df, nama_file)
    jenis = {".txt": "text/plain",
             ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
             ".png": "image/png"}
    kolom = st.columns(len(file_laporan))
    for (nama, isi), kol in zip(file_laporan.items(), kolom):
        ekstensi = os.path.splitext(nama)[1]
        kol.download_button(f"Unduh {ekstensi.upper()[1:]}", data=isi, file_name=nama,
                            mime=jenis.get(ekstensi, "application/octet-stream"), width="stretch")
    st.subheader("Pratinjau laporan")
    st.code(teks_laporan(df, nama_file), language=None)
    st.subheader("Dashboard")
    st.pyplot(figure_dashboard(df))
