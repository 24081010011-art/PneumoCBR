import streamlit as st

st.set_page_config(
    page_title="PneumoCBR",
    page_icon=":material/health_and_safety:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- SESSION STATE --------------------
PAGES = [
    ("Dashboard", "dashboard"),
    ("Data Pasien", "person"),
    ("Pemeriksaan", "clinical_notes"),
    ("Kasus Serupa", "manage_search"),
    ("Hasil Rekomendasi", "analytics"),
    ("Tinjau Hasil", "fact_check"),
    ("Basis Kasus", "folder_open"),
    ("Riwayat", "history"),
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"


def go_to(page):
    st.session_state.active_page = page


# -------------------- STYLING --------------------
st.markdown(
    """
    <style>
    .stApp {
        background: #FFFFFF;
        color: #263B30;
    }

    [data-testid="stSidebar"] {
        background: #F7FAF7;
        border-right: 1px solid #E2EAE3;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.7rem;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .brand {
        color: #214F36;
        font-size: 25px;
        font-weight: 750;
        letter-spacing: -0.7px;
        margin-bottom: 3px;
    }

    .brand-subtitle {
        color: #7C8B80;
        font-size: 11px;
        margin-bottom: 30px;
    }

    .nav-caption {
        color: #89968D;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.2px;
        margin: 20px 0 10px 8px;
    }

    [data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        min-height: 42px;
        justify-content: flex-start;
        text-align: left;
        border: 0;
        border-radius: 4px;
        background: transparent;
        color: #53665A;
        font-size: 13px;
        font-weight: 500;
        box-shadow: none;
    }

    [data-testid="stSidebar"] div.stButton > button:hover {
        background: #EAF2EC;
        color: #214F36;
        border: 0;
    }

    [data-testid="stSidebar"] div.stButton > button[kind="primary"] {
        background: #E5EFE7;
        color: #214F36;
        border-left: 3px solid #397A54;
        font-weight: 700;
    }

    .topline {
        color: #839087;
        font-size: 12px;
        border-bottom: 1px solid #E7ECE8;
        padding: 8px 0 15px 0;
        margin-bottom: 24px;
    }

    .page-title {
        color: #214F36;
        font-size: 29px;
        font-weight: 700;
        letter-spacing: -0.6px;
        margin: 0 0 22px 0;
    }

    .welcome {
        background: #214F36;
        border-radius: 5px;
        padding: 27px 30px;
        margin-bottom: 25px;
    }

    .welcome h2 {
        color: #FFFFFF;
        font-size: 21px;
        margin: 0 0 8px 0;
    }

    .welcome p {
        color: #DCE9DF;
        font-size: 13px;
        line-height: 1.7;
        margin: 0;
        max-width: 760px;
    }

    .section-title {
        color: #315B40;
        font-size: 16px;
        font-weight: 700;
        margin: 24px 0 13px 0;
    }

    .stat-card, .feature-card {
        background: #FFFFFF;
        border: 1px solid #E2EAE3;
        border-radius: 5px;
        padding: 19px;
    }

    .stat-card {
        min-height: 105px;
    }

    .stat-label {
        color: #7D8B81;
        font-size: 12px;
        margin-bottom: 10px;
    }

    .stat-value {
        color: #214F36;
        font-size: 27px;
        font-weight: 700;
    }

    .stat-note {
        color: #98A39B;
        font-size: 11px;
        margin-top: 3px;
    }

    .feature-card {
        min-height: 145px;
        margin-bottom: 10px;
    }

    .feature-title {
        color: #315B40;
        font-size: 14px;
        font-weight: 700;
        margin: 10px 0 7px 0;
    }

    .feature-description {
        color: #7D8B81;
        font-size: 12px;
        line-height: 1.6;
    }

    .notice {
        background: #F1F6F2;
        border-left: 3px solid #397A54;
        padding: 13px 16px;
        color: #617468;
        font-size: 12px;
        line-height: 1.6;
        margin-top: 20px;
    }

    div.stButton > button {
        border-radius: 4px;
    }

    #MainMenu, footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown(
        '<div class="brand">PneumoCBR</div>'
        '<div class="brand-subtitle">Medical Decision Support System</div>'
        '<div class="nav-caption">MENU UTAMA</div>',
        unsafe_allow_html=True,
    )

    for label, icon_name in PAGES:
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

    st.markdown(
        """
        <div style="border-top:1px solid #E2EAE3; margin-top:28px; padding:16px 8px;
                    color:#849187; font-size:11px; line-height:1.8;">
            <b style="color:#315B40;">PneumoCBR</b><br>
            Pneumonia Decision Support System<br>
            Version 1.0
        </div>
        """,
        unsafe_allow_html=True,
    )

# -------------------- TOP NAVIGATION --------------------
top_left, top_dashboard, top_exam, top_history, top_right = st.columns(
    [3.2, 1.2, 1.4, 1.1, 1.2]
)

with top_left:
    st.markdown(
        '<div class="topline">Workspace&nbsp; / &nbsp;PneumoCBR</div>',
        unsafe_allow_html=True,
    )

with top_dashboard:
    if st.button(
        "Dashboard",
        key="top_dashboard",
        icon=":material/dashboard:",
        type="primary" if st.session_state.active_page == "Dashboard" else "secondary",
        use_container_width=True,
    ):
        go_to("Dashboard")
        st.rerun()

with top_exam:
    if st.button(
        "Pemeriksaan",
        key="top_exam",
        icon=":material/clinical_notes:",
        type="primary" if st.session_state.active_page == "Pemeriksaan" else "secondary",
        use_container_width=True,
    ):
        go_to("Pemeriksaan")
        st.rerun()

with top_history:
    if st.button(
        "Riwayat",
        key="top_history",
        icon=":material/history:",
        type="primary" if st.session_state.active_page == "Riwayat" else "secondary",
        use_container_width=True,
    ):
        go_to("Riwayat")
        st.rerun()

with top_right:
    st.markdown(
        '<div class="topline" style="text-align:right;">Medical Staff</div>',
        unsafe_allow_html=True,
    )

# -------------------- PAGE CONTENT --------------------
current_page = st.session_state.active_page

if current_page == "Dashboard":
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="welcome">
            <h2>Selamat Datang di PneumoCBR</h2>
            <p>
                Sistem pendukung keputusan untuk membantu analisis kasus pneumonia
                berdasarkan data pemeriksaan pasien menggunakan metode SVM dan CBR.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">Ringkasan Dataset</div>', unsafe_allow_html=True)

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

    st.markdown('<div class="section-title">Akses Cepat</div>', unsafe_allow_html=True)

    feature_columns = st.columns(3)
    quick_links = [
        ("Pemeriksaan Pasien", "clinical_notes", "Masukkan data pemeriksaan pasien untuk memulai analisis.", "Pemeriksaan"),
        ("Kasus Serupa", "manage_search", "Temukan kasus terdahulu dengan karakteristik yang mirip.", "Kasus Serupa"),
        ("Hasil Rekomendasi", "analytics", "Lihat hasil klasifikasi dan rekomendasi sistem.", "Hasil Rekomendasi"),
    ]

    for column, item in zip(feature_columns, quick_links):
        title, icon_name, description, destination = item
        with column:
            st.markdown(
                f"""
                <div class="feature-card">
                    <span class="material-symbols-outlined" style="color:#397A54;font-size:25px;">
                        {icon_name}
                    </span>
                    <div class="feature-title">{title}</div>
                    <div class="feature-description">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"Buka {title}",
                key=f"quick_{destination}",
                use_container_width=True,
            ):
                go_to(destination)
                st.rerun()

    st.markdown(
        """
        <div class="notice">
            <b>Catatan:</b> PneumoCBR merupakan prototipe penelitian untuk mendukung
            analisis kasus pneumonia. Hasil sistem bukan pengganti diagnosis atau
            keputusan tenaga medis.
        </div>
        """,
        unsafe_allow_html=True,
    )

else:
    st.markdown(
        f'<div class="page-title">{current_page}</div>',
        unsafe_allow_html=True,
    )
    st.info(f"Halaman {current_page} sudah terhubung. Fitur akan dikembangkan pada tahap berikutnya.")
