
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import psycopg2
from io import BytesIO
from pathlib import Path
import base64
import plotly.graph_objects as go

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

# Halaman pembuka: tampil sekali per sesi, sebelum koneksi database.
if not st.session_state.get("masuk_sikopi", False):
    foto = Path(__file__).parent / "assets" / "kopi.jpg"
    latar = "linear-gradient(120deg,#344b2c,#795548)"
    if foto.is_file():
        foto_uri = base64.b64encode(foto.read_bytes()).decode()
        latar = f"linear-gradient(120deg,#20170e66,#344b2c55),url(data:image/jpeg;base64,{foto_uri}) center/cover no-repeat"
    st.markdown(f"""
    <style>
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] {{display:none!important;}}
    .stApp {{background:{latar}; background-attachment:fixed;}}
    [data-testid="stHeader"] {{background:transparent;}}
    .block-container {{max-width:680px;padding-top:clamp(65px,16vh,180px);padding-bottom:40px;}}
    .welcome-card {{background:rgba(255,252,244,.94);border:1px solid #ffffffaa;border-radius:24px;padding:clamp(24px,5vw,48px);text-align:center;box-shadow:0 20px 70px #20170e55;}}
    .welcome-card img {{width:84px;height:84px;margin-bottom:18px;}}
    .welcome-card h1 {{color:#344b2c!important;font-size:clamp(32px,5vw,48px);line-height:1.1;margin:12px 0;}}
    .welcome-card p {{color:#493124;font-size:16px;}}
    .welcome-card .period {{display:inline-block;background:#e6eddc;color:#344b2c;border-radius:24px;padding:8px 18px;font-weight:600;}}
    .stButton button {{background:#547442!important;color:white!important;border:0!important;border-radius:12px;min-height:54px;font-weight:700;}}
    .stButton button:hover {{background:#344b2c!important;}}
    </style>
    <div class="welcome-card">
      <img src="{logo_uri}" alt="Logo SIKOPI SUMUT">
      <p style="font-weight:700;letter-spacing:2px;color:#547442">SELAMAT DATANG DI</p>
      <h1>SIKOPI SUMUT</h1>
      <p style="font-size:21px;font-weight:700">Sistem Informasi Kopi Arabika Sumatera Utara</p>
      <p>Jelajahi potensi perkebunan kopi di 33 kabupaten/kota Sumatera Utara.</p>
      <span class="period">Periode Data 2020–2023</span>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Masuk ke Halaman Utama →", key="masuk_website", use_container_width=True, type="primary"):
        st.session_state.masuk_sikopi = True
        st.session_state.menu_v3 = "🏠 Beranda"
        st.rerun()
    st.stop()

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
    [data-testid="stSidebar"] .stButton button { justify-content:flex-start; text-align:left; border-radius:9px; min-height:40px; font-weight:600; border:1px solid transparent; }
    [data-testid="stSidebar"] .stButton button[kind="secondary"] { background:transparent; color:#38271D; }
    [data-testid="stSidebar"] .stButton button:hover { border-color:#547442; }
    .section-label { font-size:11px; letter-spacing:1.5px; color:#75644f; font-weight:700; margin:12px 0 4px; }
    .dashboard-head { background:linear-gradient(110deg,#344b2c,#547442); padding:24px 28px; border-radius:16px; color:white; margin-bottom:16px; }
    .dashboard-head h2 {color:white!important;margin:0;}
    .dashboard-head p {color:#e8efdf;margin:4px 0;}
    div[data-testid="stMetric"] {min-height:125px;}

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

    kelompok = {
        "RINGKASAN": ["🏠 Beranda", "📊 Dashboard", "🗺️ Peta Persebaran"],
        "ANALISIS": ["📈 Tren Tahunan", "📉 Perbandingan Wilayah", "🌱 Produktivitas", "⚠️ Peringatan Penurunan", "📍 Detail Wilayah"],
        "DATA": ["🗄️ Kualitas Data", "📥 Unduh Data"]
    }
    pilihan = [item for items in kelompok.values() for item in items]
    if st.session_state.get("menu_v3") not in pilihan:
        st.session_state.menu_v3 = pilihan[0]
    for grup, items in kelompok.items():
        st.markdown(f'<div class="section-label">{grup}</div>', unsafe_allow_html=True)
        for item in items:
            if st.button(item, key="nav_"+item, use_container_width=True, type="primary" if st.session_state.menu_v3 == item else "secondary"):
                st.session_state.menu_v3 = item
                st.rerun()
    menu = st.session_state.menu_v3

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
    if st.button("← Halaman Pembuka", key="kembali_welcome", use_container_width=True):
        st.session_state.masuk_sikopi = False
        st.rerun()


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

    st.subheader("Indikator Perkebunan")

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

# ==========================================
# 6. MENU DASHBOARD
# ==========================================

elif menu == "📊 Dashboard":

    st.markdown('<div class="dashboard-head"><div class="eyebrow">RINGKASAN EKSEKUTIF · SUMATERA UTARA</div><h2>Dashboard Kopi Arabika</h2><p>Indikator utama, tren dan sentra produksi.</p></div>', unsafe_allow_html=True)
    tahun = st.selectbox("Tahun analisis", tahun_list, index=len(tahun_list)-1)
    data = df[df.tahun == tahun].copy()
    lama = df[df.tahun == tahun-1].set_index("kabupaten_kota")
    baru = data.set_index("kabupaten_kota")
    def delta_tahunan(k):
        p = pd.concat([lama[k],baru[k]],axis=1).dropna()
        awal, akhir = p.iloc[:,0].sum(),p.iloc[:,1].sum()
        return f"{(akhir/awal-1)*100:+.2f}%" if awal>0 else None
    def rasio(d):
        p=d.dropna(subset=["produksi","luas_tm"])
        p=p[p.luas_tm>0]
        return p.produksi.sum()/p.luas_tm.sum() if p.luas_tm.sum()>0 else np.nan
    bersama=lama.dropna(subset=["produksi","luas_tm"]).index.intersection(baru.dropna(subset=["produksi","luas_tm"]).index)
    bersama=[i for i in bersama if lama.loc[i,"luas_tm"]>0 and baru.loc[i,"luas_tm"]>0]
    r0,r1=rasio(lama.loc[bersama]),rasio(baru.loc[bersama])
    c=st.columns(4)
    for col,label,k in zip(c,["Luas Areal (Ha)","Luas TM (Ha)","Produksi (Ton)"],kolom_indikator):
        col.metric(label,format_angka(data[k].sum(min_count=1),2),delta_tahunan(k))
    c[3].metric("Produktivitas (Ton/Ha)",format_angka(rasio(data),2),f"{(r1/r0-1)*100:+.2f}%" if r0>0 else None)
    st.caption("Pertumbuhan tahunan memakai wilayah dengan data tersedia pada kedua tahun. Produktivitas memakai pasangan produksi dan TM positif. NULL bukan nol.")
    a,b,c=st.columns(3)
    positif=data[data.produksi>0]
    a.metric("Wilayah berproduksi",len(positif))
    b.metric("Kelengkapan indikator",f"{data[kolom_indikator].notna().mean().mean()*100:.1f}%")
    c.metric("Sentra produksi terbesar",positif.loc[positif.produksi.idxmax(),"kabupaten_kota"] if not positif.empty else "—")
    kiri,kanan=st.columns([1,1])
    with kiri:
        st.subheader("Tren produksi")
        tren=df.groupby("tahun",as_index=False).produksi.sum(min_count=1)
        fig=px.area(tren,x="tahun",y="produksi",markers=True,color_discrete_sequence=["#547442"],labels={"tahun":"Tahun","produksi":"Ton"})
        fig.update_xaxes(dtick=1); fig.update_layout(height=380)
        tampilkan_grafik(fig)
    with kanan:
        st.subheader("10 sentra produksi")
        ranking=data[data.produksi>0].nlargest(10,"produksi").sort_values("produksi")
        fig=px.bar(ranking,x="produksi",y="kabupaten_kota",orientation="h",color="produksi",color_continuous_scale=["#C6A66B","#344b2c"],labels={"produksi":"Ton","kabupaten_kota":""})
        fig.update_layout(height=380,coloraxis_showscale=False)
        tampilkan_grafik(fig)
    st.subheader("Komposisi produksi wilayah")
    if not positif.empty:
        fig=px.pie(positif,names="kabupaten_kota",values="produksi",hole=.62,color_discrete_sequence=px.colors.sequential.YlGn[2:]+WARNA)
        fig.update_traces(textinfo="percent",textposition="inside"); fig.update_layout(height=430)
        tampilkan_grafik(fig)
    st.subheader("Ringkasan data wilayah")
    st.dataframe(data[["kabupaten_kota"]+kolom_indikator],hide_index=True,use_container_width=True)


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


elif menu == "🗺️ Peta Persebaran":
    st.markdown('<div class="dashboard-head"><div class="eyebrow">EKSPLORASI SPASIAL</div><h2>Peta Persebaran Kopi Arabika</h2><p>Bandingkan indikator perkebunan antarwilayah.</p></div>',unsafe_allow_html=True)
    a,b,c=st.columns([1,2,1])
    tahun=a.selectbox("Tahun",tahun_list,index=len(tahun_list)-1)
    label=b.selectbox("Indikator",list(indikator)+["Produktivitas (Ton/Ha)"])
    k=indikator.get(label,"produktivitas")
    gaya=c.selectbox("Peta dasar",["Terang","Jalan","Gelap"])
    koordinat = {"Nias":(1.10,97.75),"Mandailing Natal":(0.85,99.55),"Tapanuli Selatan":(1.52,99.27),"Tapanuli Tengah":(1.85,98.72),"Tapanuli Utara":(2.02,98.98),"Toba":(2.33,99.06),"Labuhanbatu":(2.10,99.83),"Asahan":(2.98,99.62),"Simalungun":(2.95,99.00),"Dairi":(2.75,98.32),"Karo":(3.10,98.49),"Deli Serdang":(3.55,98.85),"Langkat":(3.72,98.45),"Nias Selatan":(0.57,97.82),"Humbang Hasundutan":(2.26,98.58),"Pakpak Bharat":(2.55,98.28),"Samosir":(2.60,98.70),"Serdang Bedagai":(3.48,99.12),"Batu Bara":(3.20,99.50),"Padang Lawas Utara":(1.48,99.69),"Padang Lawas":(1.03,99.72),"Labuhanbatu Selatan":(1.88,100.10),"Labuhanbatu Utara":(2.47,99.65),"Nias Utara":(1.35,97.35),"Nias Barat":(1.00,97.48),"Sibolga":(1.74,98.78),"Tanjungbalai":(2.97,99.80),"Pematangsiantar":(2.96,99.06),"Tebing Tinggi":(3.33,99.16),"Medan":(3.59,98.67),"Binjai":(3.60,98.48),"Padangsidimpuan":(1.38,99.27),"Gunungsitoli":(1.28,97.61)}
    titik = pd.DataFrame([(n,*v) for n,v in koordinat.items()],columns=["kabupaten_kota","lat","lon"])
    peta = df[df.tahun==tahun].merge(titik,on="kabupaten_kota",how="inner")
    peta["Status"] = np.where(peta[k].isna(),"Tidak tersedia",np.where(peta[k]==0,"Nol / strip","Tersedia"))
    peta["Nilai"] = peta[k].apply(lambda x: format_angka(x,2))
    a,b,c=st.columns(3)
    a.metric("Wilayah pada peta",len(peta)); b.metric("Nilai positif",int((peta[k]>0).sum())); c.metric("Tidak tersedia",int(peta[k].isna().sum()))
    kiri,kanan=st.columns([3,1])
    with kiri:
        fig=go.Figure()
        pos=peta[peta[k]>0]
        maksimum=pos[k].max() if not pos.empty else 1
        for status,warna in [("Nol / strip","#C6A66B"),("Tidak tersedia","#777777"),("Tersedia","#547442")]:
            d=peta[peta.Status==status]
            ukuran=(10+30*np.sqrt(d[k].fillna(0)/maksimum)).tolist() if status=="Tersedia" else 9
            fig.add_trace(go.Scattermap(lat=d.lat,lon=d.lon,mode="markers",name=status,marker=dict(size=ukuran,color=warna,opacity=.85),text=d.kabupaten_kota,customdata=d[["Nilai","Status"]].values,hovertemplate="<b>%{text}</b><br>"+label+": %{customdata[0]}<br>%{customdata[1]}<extra></extra>"))
        fig.update_layout(map=dict(style={"Terang":"carto-positron","Jalan":"open-street-map","Gelap":"carto-darkmatter"}[gaya],center=dict(lat=2.3,lon=98.8),zoom=6),height=620,margin=dict(l=0,r=0,t=0,b=0),legend=dict(orientation="h",y=0,x=0,bgcolor="#FFFFFF"))
        st.plotly_chart(fig,use_container_width=True)
    with kanan:
        st.subheader("5 wilayah tertinggi")
        for _,r in peta[peta[k]>0].nlargest(5,k).iterrows():
            st.markdown(f"**{r.kabupaten_kota}**")
            st.progress(float(r[k]/maksimum))
            st.caption(r["Nilai"])
        st.caption("Ukuran titik mengikuti nilai indikator.")
    st.caption("Titik merupakan koordinat perkiraan wilayah, bukan lokasi kebun atau batas administratif. Peta dasar memerlukan internet. Abu-abu menunjukkan NULL.")
    st.dataframe(peta[["kabupaten_kota",k,"Status"]],hide_index=True,use_container_width=True)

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
    SIKOPI SUMUT · Versi 3.3
</div>
""", unsafe_allow_html=True)
