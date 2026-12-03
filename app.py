
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import psycopg2
from io import BytesIO
from pathlib import Path
import base64

# ==========================================
# 1. KONFIGURASI WEBSITE
# ==========================================

st.set_page_config(
    page_title="SIKOPI SUMUT",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

LOGO = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><rect width='80' height='80' rx='20' fill='#547442'/><ellipse cx='40' cy='43' rx='17' ry='25' transform='rotate(35 40 43)' fill='#E8C98C'/><path d='M25 63 Q49 47 55 22' stroke='#493124' stroke-width='4' fill='none'/><path d='M40 20 Q40 4 65 10 Q62 26 40 20' fill='#DCE8C9'/></svg>"""
logo_uri = "data:image/svg+xml;base64," + base64.b64encode(LOGO.encode()).decode()

WARNA = ["#547442", "#946B45", "#C6A66B", "#493124"]

st.markdown("""
<style>
    .block-container {
        padding-top: 2.8rem;
        max-width: 1500px;
        padding-bottom: 2rem;
    }

    .hero {
        background: linear-gradient(
            120deg, #493124, #795548, #547442
        );
        color: white;
        padding: 48px 36px;
        box-shadow: 0 12px 30px #49312420;
        overflow: hidden;
        border-radius: 18px;
        margin-bottom: 25px;
    }

    .hero h1, .hero h2, .hero p {
        color: white !important;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E2D7C7;
        border-top: 4px solid #547442;
        box-shadow: 0 4px 14px #4931240c;
    }

    [data-testid="stSidebar"] { border-right: 1px solid #D8C7B1; }
    [data-testid="stSidebar"] label { padding: 4px 0; }
    .brand { display:flex; align-items:center; gap:12px; margin:12px 0; }
    .brand img { width:54px; height:54px; }
    .brand strong { font-size:21px; }
    .eyebrow { letter-spacing:2px; font-size:12px; font-weight:700; }
    .hero h1 { font-size:clamp(28px,4vw,48px); margin:8px 0; }
    .hero p { max-width:780px; }
    .pipeline { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:12px 0 24px; }
    .pipeline span { background:#fff; border:1px solid #D8C7B1; border-radius:12px; padding:16px; flex:1; min-width:145px; }
    .footer {
        text-align: center;
        color: #795548;
        padding: 20px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. KONEKSI DATABASE NEON
# ==========================================

@st.cache_data(ttl=60)
def ambil_data():

    conn = psycopg2.connect(
        st.secrets["DATABASE_URL"],
        connect_timeout=15
    )

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT *
                FROM kopi_arabika_pusat
                ORDER BY kabupaten_kota, tahun;
            """)

            data = cur.fetchall()

            kolom = [
                desc[0] for desc in cur.description
            ]

            df = pd.DataFrame(data, columns=kolom)

    finally:
        conn.close()

    for kolom in ["luas_areal", "luas_tm", "produksi"]:
        df[kolom] = pd.to_numeric(
            df[kolom], errors="coerce"
        )

    df["tahun"] = df["tahun"].astype(int)

    df["produktivitas"] = (
        df["produksi"] /
        df["luas_tm"].where(df["luas_tm"] > 0)
    )

    return df


try:
    df = ambil_data()

except Exception:
    st.error(
        "Koneksi database belum berhasil. "
        "Periksa pengaturan DATABASE_URL "
        "pada Streamlit Secrets."
    )
    st.stop()

if df.empty:
    st.warning("Database pusat belum berisi data.")
    st.stop()


# ==========================================
# 3. VARIABEL DAN FUNGSI PENDUKUNG
# ==========================================

indikator = {
    "Luas Areal (Ha)": "luas_areal",
    "Luas Tanaman Menghasilkan (Ha)": "luas_tm",
    "Produksi (Ton)": "produksi"
}

kolom_indikator = [
    "luas_areal",
    "luas_tm",
    "produksi"
]

tahun_list = sorted(df["tahun"].unique())

wilayah_list = sorted(
    df["kabupaten_kota"].unique()
)

kelengkapan = (
    df[kolom_indikator].notna().sum().sum()
    / df[kolom_indikator].size * 100
)


def format_angka(nilai, desimal=0):

    if pd.isna(nilai):
        return "Tidak tersedia"

    return (
        f"{nilai:,.{desimal}f}"
        .replace(",", "@")
        .replace(".", ",")
        .replace("@", ".")
    )


def tampilkan_grafik(fig):

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font_color="#493124",
        margin=dict(l=20, r=20, t=30, b=20),
        hoverlabel=dict(bgcolor="#FFFFFF", font_color="#493124")
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def judul(teks, deskripsi):

    st.title(teks)
    st.caption(deskripsi)
    st.divider()


# ==========================================
# 4. SIDEBAR NAVIGASI
# ==========================================

with st.sidebar:

    st.markdown(f'<div class="brand"><img src="{logo_uri}" alt="Logo SIKOPI"><strong>SIKOPI SUMUT</strong></div>', unsafe_allow_html=True)

    st.caption(
        "Sistem Informasi Kopi Arabika "
        "Sumatera Utara"
    )

    st.divider()

    menu = st.radio(
        "MENU UTAMA",
        [
            "🏠 Beranda",
            "📊 Dashboard",
            "📈 Tren Tahunan",
            "📉 Perbandingan Wilayah",
            "🌱 Produktivitas",
            "⚠️ Peringatan Penurunan",
            "📍 Detail Wilayah",
            "🗄️ Kualitas Data",
            "📥 Unduh Data"
        ]
    )

    st.divider()

    st.success("Database terhubung")

    st.caption("PostgreSQL — Neon")
    st.caption("Perbarui Data membaca ulang database pusat, bukan menjalankan integrasi Colab.")

    if st.button(
        "🔄 Perbarui Data",
        use_container_width=True
    ):
        st.cache_data.clear()
        st.rerun()

    st.caption("Periode 2020–2023")
    st.caption("Sumber: BPS Sumatera Utara")


# ==========================================
# 5. MENU BERANDA
# ==========================================

if menu == "🏠 Beranda":

    foto = Path(__file__).parent / "assets" / "kopi.jpg"
    hero_style = ""
    if foto.is_file():
        foto_uri = base64.b64encode(foto.read_bytes()).decode()
        hero_style = f'background:linear-gradient(90deg, #302016ed, #30201699),url(data:image/jpeg;base64,{foto_uri}) center/cover;'
    st.markdown(f"""
    <div class="hero" style="{hero_style}">
        <p class="eyebrow">SISTEM INFORMASI PERKEBUNAN • SUMATERA UTARA</p>
        <img src="{logo_uri}" width="68" alt="Logo SIKOPI">
        <h1>SIKOPI SUMUT</h1>
        <h2>Potensi Kopi Arabika Sumatera Utara</h2>
        <p>
        Pengintegrasian data luas areal,
        luas tanaman menghasilkan, dan produksi
        kopi Arabika menurut kabupaten/kota
        di Provinsi Sumatera Utara.
        </p>
        <p>Periode Data 2020–2023</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Kabupaten/Kota",
        df["kabupaten_kota"].nunique()
    )

    c2.metric("Total Data", len(df))

    c3.metric("Database Dirancang", 34)

    c4.metric(
        "Kelengkapan Data",
        f"{kelengkapan:.2f}%"
    )

    st.subheader("Tentang SIKOPI SUMUT")

    st.write("""
    SIKOPI SUMUT merupakan sistem informasi
    berbasis web untuk menyajikan data perkebunan
    kopi Arabika di Provinsi Sumatera Utara.

    Sistem ini dibangun menggunakan PostgreSQL
    pada Neon, Python, Google Colab, GitHub,
    dan Streamlit.
    """)

    st.subheader("Indikator Penelitian")

    a, b, c = st.columns(3)

    with a:
        st.info("""
        **🌿 Luas Areal**

        Luas keseluruhan areal perkebunan
        kopi Arabika dalam satuan hektare.
        """)

    with b:
        st.info("""
        **🌱 Luas Tanaman Menghasilkan**

        Luas tanaman kopi Arabika yang
        telah menghasilkan produksi.
        """)

    with c:
        st.info("""
        **☕ Produksi**

        Jumlah produksi kopi Arabika
        dalam satuan ton.
        """)

    st.subheader("Arsitektur Sistem")

    st.markdown("""
    <div class="pipeline">
    <span><b>01 · Sumber</b><br>33 database kabupaten/kota</span>
    <span><b>02 · Integrasi</b><br>Python / Google Colab</span>
    <span><b>03 · Penyimpanan</b><br>PostgreSQL / Neon</span>
    <span><b>04 · Visualisasi</b><br>GitHub / Streamlit</span>
    </div>
    """, unsafe_allow_html=True)
    st.caption("Alur integrasi data dari wilayah menuju website informasi.")


# ==========================================
# 6. MENU DASHBOARD
# ==========================================

elif menu == "📊 Dashboard":

    judul(
        "📊 Dashboard Kopi Arabika",
        "Ringkasan indikator perkebunan kopi."
    )

    tahun = st.selectbox(
        "Pilih Tahun",
        tahun_list,
        index=len(tahun_list)-1
    )

    data = df[df["tahun"] == tahun]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Luas Areal (Ha)",
        format_angka(
            data["luas_areal"].sum(min_count=1), 2
        )
    )

    c2.metric(
        "Luas TM (Ha)",
        format_angka(
            data["luas_tm"].sum(min_count=1), 2
        )
    )

    c3.metric(
        "Produksi (Ton)",
        format_angka(
            data["produksi"].sum(min_count=1), 2
        )
    )

    pasangan = data[
        data["produksi"].notna()
        & data["luas_tm"].notna()
        & (data["luas_tm"] > 0)
    ]

    total_tm = pasangan["luas_tm"].sum()

    produktivitas = (
        pasangan["produksi"].sum() / total_tm
        if total_tm > 0 else np.nan
    )

    c4.metric(
        "Produktivitas (Ton/Ha)",
        format_angka(produktivitas, 2)
    )

    st.caption(
        "Total merupakan penjumlahan nilai "
        "yang tersedia. NULL tidak dianggap nol."
    )

    st.subheader("10 Wilayah Produksi Tertinggi")

    ranking = (
        data.dropna(subset=["produksi"])
        .nlargest(10, "produksi")
        .sort_values("produksi")
    )

    fig = px.bar(
        ranking,
        x="produksi",
        y="kabupaten_kota",
        orientation="h",
        color="produksi",
        color_continuous_scale=[
            "#D8C7B1", "#547442"
        ],
        labels={
            "produksi": "Produksi (Ton)",
            "kabupaten_kota": "Kabupaten/Kota"
        }
    )

    tampilkan_grafik(fig)

    st.subheader("Ringkasan Data Wilayah")

    st.dataframe(
        data[
            ["kabupaten_kota"] + kolom_indikator
        ],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 7. MENU TREN TAHUNAN
# ==========================================

elif menu == "📈 Tren Tahunan":

    judul(
        "📈 Tren Tahunan",
        "Perkembangan kopi Arabika 2020–2023."
    )

    wilayah = st.selectbox(
        "Pilih Wilayah",
        ["Seluruh Sumatera Utara"] + wilayah_list
    )

    pilihan = st.selectbox(
        "Pilih Indikator",
        list(indikator.keys())
    )

    kolom = indikator[pilihan]

    if wilayah == "Seluruh Sumatera Utara":

        tren = (
            df.groupby("tahun")[kolom]
            .sum(min_count=1)
            .reset_index()
        )

        st.caption(
            "Agregasi berdasarkan data yang tersedia."
        )

    else:

        tren = df[
            df["kabupaten_kota"] == wilayah
        ][["tahun", kolom]]

    tren = tren.sort_values("tahun")

    fig = px.line(
        tren,
        x="tahun",
        y=kolom,
        markers=True,
        color_discrete_sequence=["#547442"],
        labels={
            "tahun": "Tahun",
            kolom: pilihan
        }
    )

    fig.update_traces(
        connectgaps=False,
        line=dict(width=4),
        marker=dict(size=10)
    )

    fig.update_xaxes(dtick=1)

    tampilkan_grafik(fig)

    st.dataframe(
        tren,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 8. MENU PERBANDINGAN WILAYAH
# ==========================================

elif menu == "📉 Perbandingan Wilayah":

    judul(
        "📉 Perbandingan Wilayah",
        "Membandingkan indikator antarwilayah."
    )

    tahun = st.selectbox(
        "Pilih Tahun",
        tahun_list,
        index=len(tahun_list)-1
    )

    pilihan = st.selectbox(
        "Pilih Indikator",
        list(indikator.keys())
    )

    wilayah = st.multiselect(
        "Pilih Kabupaten/Kota",
        wilayah_list,
        default=[
            w for w in [
                "Karo",
                "Dairi",
                "Tapanuli Utara",
                "Simalungun"
            ] if w in wilayah_list
        ]
    )

    kolom = indikator[pilihan]

    data = df[
        (df["tahun"] == tahun)
        & df["kabupaten_kota"].isin(wilayah)
    ].sort_values(kolom, ascending=False)

    if data.empty:
        st.warning("Silakan pilih wilayah.")

    else:

        fig = px.bar(
            data,
            x="kabupaten_kota",
            y=kolom,
            color="kabupaten_kota",
            color_discrete_sequence=WARNA,
            labels={
                "kabupaten_kota": "Kabupaten/Kota",
                kolom: pilihan
            }
        )

        tampilkan_grafik(fig)

        st.dataframe(
            data[["kabupaten_kota", "tahun", kolom]],
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# 9. MENU PRODUKTIVITAS
# ==========================================

elif menu == "🌱 Produktivitas":

    judul(
        "🌱 Produktivitas Kopi Arabika",
        "Analisis produksi per hektare tanaman menghasilkan."
    )

    st.latex(
        r"Produktivitas = "
        r"\frac{Produksi\ (Ton)}{Luas\ TM\ (Ha)}"
    )

    tahun = st.selectbox(
        "Pilih Tahun",
        tahun_list,
        index=len(tahun_list)-1
    )

    data = df[df["tahun"] == tahun].copy()

    ranking = (
        data.dropna(subset=["produktivitas"])
        .sort_values(
            "produktivitas",
            ascending=False
        )
    )

    st.caption(
        "Produktivitas hanya dihitung apabila "
        "produksi tersedia dan luas TM lebih dari nol."
    )

    fig = px.bar(
        ranking.head(10).sort_values("produktivitas"),
        x="produktivitas",
        y="kabupaten_kota",
        orientation="h",
        color_discrete_sequence=["#547442"],
        labels={
            "produktivitas": "Produktivitas (Ton/Ha)",
            "kabupaten_kota": "Kabupaten/Kota"
        }
    )

    tampilkan_grafik(fig)

    st.dataframe(
        ranking[
            [
                "kabupaten_kota",
                "luas_tm",
                "produksi",
                "produktivitas"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 10. MENU PERINGATAN PENURUNAN
# ==========================================

elif menu == "⚠️ Peringatan Penurunan":

    judul(
        "⚠️ Peringatan Penurunan",
        "Identifikasi penurunan indikator antar tahun."
    )

    pilihan = st.selectbox(
        "Pilih Indikator",
        list(indikator.keys())
    )

    tahun = st.selectbox(
        "Tahun Evaluasi",
        tahun_list[1:],
        index=len(tahun_list)-2
    )

    batas = st.slider(
        "Batas Penurunan (%)",
        min_value=0,
        max_value=50,
        value=5
    )

    kolom = indikator[pilihan]

    data = df.sort_values(
        ["kabupaten_kota", "tahun"]
    ).copy()

    data["nilai_sebelumnya"] = (
        data.groupby("kabupaten_kota")[kolom]
        .shift(1)
    )

    data["tahun_sebelumnya"] = (
        data.groupby("kabupaten_kota")["tahun"]
        .shift(1)
    )

    data["perubahan"] = (
        (
            data[kolom] - data["nilai_sebelumnya"]
        )
        / data["nilai_sebelumnya"].where(
            data["nilai_sebelumnya"] > 0
        ) * 100
    )

    evaluasi = data[
        (data["tahun"] == tahun)
        & (data["tahun_sebelumnya"] == tahun-1)
    ]

    turun = evaluasi[
        (evaluasi["perubahan"] < 0)
        & (evaluasi["perubahan"] <= -batas)
    ].sort_values("perubahan")

    c1, c2 = st.columns(2)

    c1.metric(
        "Wilayah Mengalami Penurunan",
        len(turun)
    )

    c2.metric(
        "Wilayah Tidak Dapat Dievaluasi",
        df["kabupaten_kota"].nunique()
        - evaluasi["perubahan"].notna().sum()
    )

    if turun.empty:

        st.info(
            "Tidak ditemukan penurunan yang "
            "memenuhi batas pada data yang dapat dievaluasi."
        )

    else:

        st.warning(
            f"Terdapat {len(turun)} wilayah "
            "yang memenuhi kriteria penurunan."
        )

        st.dataframe(
            turun[
                [
                    "kabupaten_kota",
                    "tahun",
                    "nilai_sebelumnya",
                    kolom,
                    "perubahan"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Peringatan bersifat deskriptif, "
        "bukan prediksi produksi."
    )


# ==========================================
# 11. MENU DETAIL WILAYAH
# ==========================================

elif menu == "📍 Detail Wilayah":

    judul(
        "📍 Detail Kabupaten/Kota",
        "Informasi lengkap setiap wilayah."
    )

    wilayah = st.selectbox(
        "Pilih Kabupaten/Kota",
        wilayah_list
    )

    data = df[
        df["kabupaten_kota"] == wilayah
    ].sort_values("tahun")

    st.subheader(wilayah)

    tahun = st.selectbox(
        "Pilih Tahun",
        tahun_list,
        index=len(tahun_list)-1
    )

    terbaru = data[data["tahun"] == tahun]

    if not terbaru.empty:

        row = terbaru.iloc[0]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Luas Areal (Ha)",
            format_angka(row["luas_areal"], 2)
        )

        c2.metric(
            "Luas TM (Ha)",
            format_angka(row["luas_tm"], 2)
        )

        c3.metric(
            "Produksi (Ton)",
            format_angka(row["produksi"], 2)
        )
        st.caption("Status data: " + str(row.get("status_data", "Tidak tersedia")))

    fig = px.line(
        data,
        x="tahun",
        y="produksi",
        markers=True,
        color_discrete_sequence=["#547442"],
        labels={
            "tahun": "Tahun",
            "produksi": "Produksi (Ton)"
        }
    )

    fig.update_xaxes(dtick=1)

    tampilkan_grafik(fig)

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 12. MENU KUALITAS DATA
# ==========================================

elif menu == "🗄️ Kualitas Data":

    judul(
        "🗄️ Kualitas Data",
        "Evaluasi kelengkapan indikator penelitian."
    )

    total = df[kolom_indikator].size

    tersedia = int(
        df[kolom_indikator].notna().sum().sum()
    )

    kosong = total - tersedia

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Indikator", total)
    c2.metric("Data Tersedia", tersedia)
    c3.metric("Data NULL", kosong)
    c4.metric(
        "Kelengkapan",
        f"{kelengkapan:.2f}%"
    )

    kualitas = pd.DataFrame({
        "Status": [
            "Data Tersedia",
            "Data Tidak Tersedia"
        ],
        "Jumlah": [tersedia, kosong]
    })

    fig = px.pie(
        kualitas,
        names="Status",
        values="Jumlah",
        hole=0.55,
        color_discrete_sequence=[
            "#547442", "#C6A66B"
        ]
    )

    tampilkan_grafik(fig)

    st.caption("Kelengkapan dihitung berdasarkan nilai non-NULL, bukan validasi akurasi sumber.")
    st.subheader("Kelengkapan Per Indikator")

    ringkasan = pd.DataFrame({
        "Indikator": kolom_indikator,
        "Tersedia": [
            df[k].notna().sum()
            for k in kolom_indikator
        ],
        "Tidak Tersedia": [
            df[k].isna().sum()
            for k in kolom_indikator
        ]
    })

    st.dataframe(
        ringkasan,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "NULL berarti data tidak tersedia. "
        "Nilai nol mengikuti pengkodean dataset. "
        "Periksa status_data untuk membedakan "
        "nol eksplisit dan tanda strip pada BPS."
    )

    st.subheader("Data dengan Indikator Kosong")

    st.dataframe(
        df[
            df[kolom_indikator].isna().any(axis=1)
        ],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 13. MENU UNDUH DATA
# ==========================================

elif menu == "📥 Unduh Data":

    judul(
        "📥 Unduh Data",
        "Unduh dataset kopi Arabika Sumatera Utara."
    )

    tahun = st.multiselect(
        "Pilih Tahun",
        tahun_list,
        default=tahun_list
    )

    wilayah = st.multiselect(
        "Pilih Kabupaten/Kota",
        wilayah_list,
        default=wilayah_list
    )

    data = df[
        df["tahun"].isin(tahun)
        & df["kabupaten_kota"].isin(wilayah)
    ].copy()

    st.metric("Jumlah Data", len(data))

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )

    csv = data.to_csv(
        index=False
    ).encode("utf-8-sig")

    excel = BytesIO()

    data_excel = data.copy()

    if "updated_at" in data_excel.columns:

        data_excel["updated_at"] = (
            data_excel["updated_at"].astype(str)
        )

    with pd.ExcelWriter(
        excel,
        engine="openpyxl"
    ) as writer:

        data_excel.to_excel(
            writer,
            index=False,
            sheet_name="Kopi Arabika"
        )

    c1, c2 = st.columns(2)

    c1.download_button(
        "📥 Unduh CSV",
        data=csv,
        file_name="SIKOPI_SUMUT.csv",
        mime="text/csv",
        use_container_width=True
    )

    c2.download_button(
        "📥 Unduh Excel",
        data=excel.getvalue(),
        file_name="SIKOPI_SUMUT.xlsx",
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
        use_container_width=True
    )


# ==========================================
# 14. FOOTER WEBSITE
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    <b>☕ SIKOPI SUMUT</b><br>
    Sistem Informasi Kopi Arabika Sumatera Utara<br>
    Sumber Data: Badan Pusat Statistik<br>
    Periode 2020–2023<br>
    PostgreSQL | Python | Streamlit<br>
    SIKOPI SUMUT · Versi 2.0
</div>
""", unsafe_allow_html=True)
