import streamlit as st

from pages.data_pasien import show_data_pasien
from pages.pemeriksaan import show_pemeriksaan
from pages.kasus_serupa import show_kasus_serupa
from pages.tinjau_hasil import show_tinjau_hasil
from pages.basis_kasus import show_basis_kasus
from pages.hasil_rekomendasi import show_hasil_rekomendasi
from pages.riwayat import show_riwayat
from components.styles import load_styles
from database.db import init_db


# =====================================================
# KONFIGURASI APLIKASI
# =====================================================

st.set_page_config(
    page_title="PneumoCBR",
    page_icon=":material/health_and_safety:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi database SQLite
init_db()

# Memanggil stylesheet utama
load_styles()

# =====================================================
# SESSION STATE
# =====================================================

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

if "sidebar_open" not in st.session_state:
    st.session_state.sidebar_open = True


def go_to(page):
    st.session_state.active_page = page


# =====================================================
# CSS KHUSUS APP
# Tidak mengatur warna font global.
# Warna font akan diatur dari components/styles.py
# =====================================================

st.markdown(
    """
    <style>

    /* ==============================
       BACKGROUND DAN LAYOUT
    ============================== */

    .stApp {
        background: #F7FAF7 !important;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background: #F7FAF7;
        border-right: 1px solid #E2EAE3;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.7rem;
    }


    /* ==============================
       BRAND SIDEBAR
    ============================== */

    .brand {
        color: #214F36 !important;
        font-size: 25px;
        font-weight: 750;
        letter-spacing: -0.7px;
        margin-bottom: 3px;
    }

    .brand-subtitle {
        color: #7C8B80 !important;
        font-size: 11px;
        margin-bottom: 30px;
    }

    .nav-group-label {
        color: #89968D !important;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.1px;
        margin: 19px 0 7px 8px;
        text-align: left;
    }


    /* ==============================
       SIDEBAR NAVIGATION
    ============================== */

    [data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        min-height: 42px;
        justify-content: flex-start;
        text-align: left;

        border: 0;
        border-radius: 4px;

        background: transparent;
        color: #53665A !important;

        font-size: 13px;
        font-weight: 500;

        box-shadow: none;
    }

    [data-testid="stSidebar"] div.stButton > button:hover {
        background: #EAF2EC !important;
        color: #214F36 !important;
        border: 0;
    }

    [data-testid="stSidebar"] div.stButton > button[kind="primary"] {
        background: #E5EFE7 !important;
        color: #214F36 !important;

        border-left: 3px solid #397A54;
        font-weight: 700;
    }


    /* ==============================
       TOP NAVIGATION
    ============================== */

    .topbar-brand {
        color: #214F36 !important;
        font-size: 21px;
        font-weight: 750;
        letter-spacing: -0.5px;
        text-align: center;
    }

    .topbar-profile {
        color: #53665A !important;
        font-size: 13px;
        text-align: right;
        padding-top: 8px;
    }


    /* ==============================
       PAGE TITLE
    ============================== */

    .page-title {
        color: #214F36 !important;
        font-size: 29px;
        font-weight: 700;
        letter-spacing: -0.6px;
        margin: 0 0 22px 0;
    }


    /* ==============================
       WELCOME CARD
    ============================== */

    .welcome {
        background: #214F36;
        border-radius: 5px;
        padding: 27px 30px;
        margin-bottom: 25px;
    }

    .welcome h2 {
        color: #FFFFFF !important;
        font-size: 21px;
        margin: 0 0 8px 0;
    }

    .welcome p {
        color: #DCE9DF !important;
        font-size: 13px;
        line-height: 1.7;
        margin: 0;
        max-width: 760px;
    }


    /* ==============================
       SECTION TITLE
    ============================== */

    .section-title {
        color: #315B40 !important;
        font-size: 16px;
        font-weight: 700;
        margin: 24px 0 13px 0;
    }


    /* ==============================
       STATISTIC CARD
    ============================== */

    .stat-card,
    .feature-card {
        background: #FFFFFF;
        border: 1px solid #E2EAE3;
        border-radius: 5px;
        padding: 19px;
    }

    .stat-card {
        min-height: 105px;
    }

    .stat-label {
        color: #718078 !important;
        font-size: 12px;
        margin-bottom: 10px;
    }

    .stat-value {
        color: #214F36 !important;
        font-size: 27px;
        font-weight: 700;
    }

    .stat-note {
        color: #718078 !important;
        font-size: 11px;
        margin-top: 3px;
    }


    /* ==============================
       FEATURE CARD
    ============================== */

    .feature-card {
        min-height: 145px;
        margin-bottom: 10px;
    }

    .feature-title {
        color: #315B40 !important;
        font-size: 14px;
        font-weight: 700;
        margin: 10px 0 7px 0;
    }

    .feature-description {
        color: #718078 !important;
        font-size: 12px;
        line-height: 1.6;
    }


    /* ==============================
       NOTICE
    ============================== */

    .notice {
        background: #F1F6F2;
        border-left: 3px solid #397A54;
        padding: 13px 16px;
        color: #617468 !important;
        font-size: 12px;
        line-height: 1.6;
        margin-top: 20px;
    }


    /* ==============================
       BUTTON
    ============================== */

    div.stButton > button {
        border-radius: 4px;
    }

    div.stButton > button[kind="primary"] {
        background: #214F36 !important;
        border: 1px solid #214F36 !important;
        color: #FFFFFF !important;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #315F43 !important;
        border-color: #315F43 !important;
        color: #FFFFFF !important;
    }


    /* ==============================
       HIDE STREAMLIT DEFAULT ELEMENTS
    ============================== */

    #MainMenu,
    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# SIDEBAR VISIBILITY
# =====================================================

sidebar_display = "block" if st.session_state.sidebar_open else "none"

st.markdown(
    f"""
    <style>
    [data-testid="stSidebar"] {{
        display: {sidebar_display};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">PneumoCBR</div>
        <div class="brand-subtitle">
            Medical Decision Support System
        </div>
        """,
        unsafe_allow_html=True,
    )

    menu_groups = [
        (
            "MENU UTAMA",
            [
                ("Dashboard", "dashboard"),
                ("Data Pasien", "person"),
                ("Pemeriksaan", "clinical_notes"),
            ],
        ),
        (
            "ANALISIS CBR",
            [
                ("Kasus Serupa", "manage_search"),
                ("Hasil Rekomendasi", "analytics"),
                ("Tinjau Hasil", "fact_check"),
            ],
        ),
        (
            "PENGELOLAAN DATA",
            [
                ("Basis Kasus", "folder_open"),
                ("Riwayat", "history"),
            ],
        ),
    ]

    for group_title, group_pages in menu_groups:

        st.markdown(
            f'<div class="nav-group-label">{group_title}</div>',
            unsafe_allow_html=True,
        )

        for label, icon_name in group_pages:

            is_active = st.session_state.active_page == label

            if st.button(
                label,
                key=f"sidebar_{label}",
                icon=f":material/{icon_name}:",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                go_to(label)
                st.rerun()

    # Sidebar footer
    st.markdown(
        """
        <div style="
            border-top:1px solid #E2EAE3;
            margin-top:28px;
            padding:16px 8px;
            color:#849187;
            font-size:11px;
            line-height:1.8;
            text-align:left;
        ">
            <b style="color:#315B40;">PneumoCBR</b><br>
            Pneumonia Decision Support System<br>
            Version 1.0
        </div>
        """,
        unsafe_allow_html=True,
    )


# =====================================================
# TOP NAVIGATION
# =====================================================

top_left, top_center, top_right = st.columns(
    [1, 6, 2],
    vertical_alignment="center",
)

# Tombol sidebar
with top_left:

    if st.button(
        "Menu",
        key="toggle_sidebar",
        icon=":material/menu:",
        help="Tampilkan atau sembunyikan sidebar",
        use_container_width=False,
    ):
        st.session_state.sidebar_open = not st.session_state.sidebar_open
        st.rerun()


# Brand tengah
with top_center:

    st.markdown(
        '<div class="topbar-brand">PneumoCBR</div>',
        unsafe_allow_html=True,
    )


# Profil kanan
with top_right:

    st.markdown(
        """
        <div class="topbar-profile">
            <span
                class="material-symbols-outlined"
                style="
                    font-size:19px;
                    vertical-align:middle;
                    margin-right:5px;
                "
            >
                account_circle
            </span>
            <span style="vertical-align:middle;">
                Medical Staff
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# Garis pembatas top navigation
st.markdown(
    """
    <div style="
        border-bottom:1px solid #E7ECE8;
        margin-top:8px;
        margin-bottom:22px;
    "></div>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# PAGE CONTENT
# =====================================================

current_page = st.session_state.active_page


# -----------------------------------------------------
# DASHBOARD
# -----------------------------------------------------

if current_page == "Dashboard":

    st.markdown(
        '<div class="page-title">Dashboard</div>',
        unsafe_allow_html=True,
    )

    # Welcome section
    # Welcome Section
    st.html("""
    <div class="welcome">
        <h2>Selamat Datang di PneumoCBR</h2>

        <p>
            Sistem pendukung keputusan untuk membantu analisis kasus
            pneumonia berdasarkan data pemeriksaan pasien menggunakan
            metode SVM dan CBR.
        </p>
    </div>
    """)

    # Ringkasan dataset
    st.markdown(
        '<div class="section-title">Ringkasan Dataset</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            """
            <div class="stat-card">
                <div class="stat-label">Dataset Penelitian</div>
                <div class="stat-value">710</div>
                <div class="stat-note">Total data kasus</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:

        st.markdown(
            """
            <div class="stat-card">
                <div class="stat-label">Data Training</div>
                <div class="stat-value">497</div>
                <div class="stat-note">70% dari dataset</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:

        st.markdown(
            """
            <div class="stat-card">
                <div class="stat-label">Jumlah Fitur</div>
                <div class="stat-value">21</div>
                <div class="stat-note">Fitur setelah preprocessing</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


    # Akses cepat
    st.markdown(
        '<div class="section-title">Akses Cepat</div>',
        unsafe_allow_html=True,
    )

    feature_columns = st.columns(3)

    quick_links = [
        (
            "Pemeriksaan Pasien",
            "clinical_notes",
            "Masukkan data pemeriksaan pasien untuk memulai analisis.",
            "Pemeriksaan",
        ),
        (
            "Kasus Serupa",
            "manage_search",
            "Temukan kasus terdahulu dengan karakteristik yang mirip.",
            "Kasus Serupa",
        ),
        (
            "Hasil Rekomendasi",
            "analytics",
            "Lihat hasil klasifikasi dan rekomendasi sistem.",
            "Hasil Rekomendasi",
        ),
    ]

    for column, item in zip(feature_columns, quick_links):

        title, icon_name, description, destination = item

        with column:

            st.html(
                f"""
                <div class="feature-card">

                    <span
                        class="material-symbols-outlined"
                        style="color:#397A54;font-size:25px;"
                    >
                        {icon_name}
                    </span>

                    <div class="feature-title">
                        {title}
                    </div>

                    <div class="feature-description">
                        {description}
                    </div>

                </div>
                """,
            )

            if st.button(
                f"Buka {title}",
                key=f"quick_{destination}",
                use_container_width=True,
            ):
                go_to(destination)
                st.rerun()


    # Catatan sistem
    st.markdown(
        """
        <div class="notice">
            <b>Catatan:</b> PneumoCBR merupakan prototipe penelitian
            untuk mendukung analisis kasus pneumonia. Hasil sistem
            bukan pengganti diagnosis atau keputusan tenaga medis.
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------------------------------
# DATA PASIEN
# -----------------------------------------------------

elif current_page == "Data Pasien":

    show_data_pasien()


# -----------------------------------------------------
# PEMERIKSAAN
# -----------------------------------------------------
elif st.session_state.active_page == "Pemeriksaan":
    
    show_pemeriksaan()

# -----------------------------------------------------
# KASUS SERUPA
# -----------------------------------------------------

elif st.session_state.active_page == "Kasus Serupa":
    
    show_kasus_serupa()

# -----------------------------------------------------
# TINJAU HASIL
# -----------------------------------------------------

elif st.session_state.active_page == "Tinjau Hasil":

    show_tinjau_hasil()

# -----------------------------------------------------
# BASIS KASUS 
# -----------------------------------------------------

elif current_page == "Basis Kasus":
    show_basis_kasus()

# -----------------------------------------------------
# HASIL REKOMENDASI
# -----------------------------------------------------

elif current_page == "Hasil Rekomendasi":

    show_hasil_rekomendasi()

# -----------------------------------------------------
# RIWAYAT
# -----------------------------------------------------

elif current_page == "Riwayat":

    show_riwayat()

# -----------------------------------------------------
# HALAMAN LAINNYA
# -----------------------------------------------------

else:

    st.markdown(
        f'<div class="page-title">{current_page}</div>',
        unsafe_allow_html=True,
    )

    st.info(
        f"Halaman {current_page} sudah terhubung. "
        "Fitur akan dikembangkan pada tahap berikutnya."
    )