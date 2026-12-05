import streamlit as st


def load_styles():

    st.markdown("""
    <style>

    /* =========================================
       1. COLOR SYSTEM
    ========================================= */

    :root {
        --green-dark: #214F36;
        --green-main: #397A54;
        --green-soft: #EAF3EC;
        --green-light: #F3F8F4;

        --white: #FFFFFF;
        --background: #F7FAF7;

        --text-main: #263B30;
        --text-muted: #718078;
        --text-light: #89968D;

        --border: #E2EAE3;
    }


    /* =========================================
       2. GLOBAL LAYOUT
    ========================================= */

    html, body, [class*="css"] {
        font-family: "Segoe UI", Arial, sans-serif !important;
    }

    .stApp {
        background-color: var(--background) !important;
        color: var(--text-main) !important;
    }

    .main .block-container {
        max-width: 1400px;
        padding: 2rem 2.5rem 3rem 2.5rem;
        animation: pageSwipeIn 0.35s ease-out;
    }


    /* =========================================
       3. GLOBAL TEXT COLOR
    ========================================= */

    .stApp p,
    .stApp li,
    .stApp label,
    .stApp small {
        color: var(--text-main) !important;
    }

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6 {
        color: var(--green-dark) !important;
        font-weight: 700 !important;
    }

    [data-testid="stCaptionContainer"] p {
        color: var(--text-muted) !important;
        font-size: 12px !important;
    }

    .stApp a {
        color: var(--green-main) !important;
    }


    /* =========================================
       4. SIDEBAR LAYOUT
    ========================================= */

    [data-testid="stSidebar"] {
        background-color: var(--white) !important;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.3rem;
    }

    [data-testid="stSidebar"] p {
        color: #53665A !important;
        font-size: 13px !important;
    }


    /* =========================================
       5. SIDEBAR BUTTONS
       Khusus tombol navigasi sidebar
    ========================================= */

    [data-testid="stSidebar"] [data-testid="stButton"] button {
        width: 100%;
        min-height: 43px;

        background-color: transparent !important;
        color: #53665A !important;
        -webkit-text-fill-color: #53665A !important;

        border: 1px solid transparent !important;
        border-radius: 7px !important;

        text-align: left !important;
        justify-content: flex-start !important;

        font-size: 14px !important;
        font-weight: 550 !important;

        box-shadow: none !important;

        transition: all 0.2s ease !important;
        transform: translateY(0);
    }

    /* Teks tombol sidebar */
    [data-testid="stSidebar"] [data-testid="stButton"] button p,
    [data-testid="stSidebar"] [data-testid="stButton"] button span {
        color: #53665A !important;
        -webkit-text-fill-color: #53665A !important;
    }

    /* Hover sidebar */
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
        background-color: var(--green-light) !important;
        color: var(--green-dark) !important;
        -webkit-text-fill-color: var(--green-dark) !important;

        border-color: #D5E1D8 !important;

        transform: translateY(-2px);

        box-shadow: 0 4px 10px rgba(33, 79, 54, 0.10) !important;
    }

    [data-testid="stSidebar"] [data-testid="stButton"] button:hover p,
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover span {
        color: var(--green-dark) !important;
        -webkit-text-fill-color: var(--green-dark) !important;
    }


    /* =========================================
       6. MAIN CONTENT BUTTONS
       Khusus tombol di area konten utama
    ========================================= */

    [data-testid="stMain"] [data-testid="stButton"] button {
        background-color: var(--green-dark) !important;
        color: var(--white) !important;
        -webkit-text-fill-color: var(--white) !important;

        border: 1px solid var(--green-dark) !important;
        border-radius: 7px !important;

        min-height: 44px;

        font-size: 14px !important;
        font-weight: 600 !important;

        box-shadow: none !important;
    }

    /* Teks tombol utama */
    [data-testid="stMain"] [data-testid="stButton"] button p,
    [data-testid="stMain"] [data-testid="stButton"] button span {
        color: var(--white) !important;
        -webkit-text-fill-color: var(--white) !important;
    }

    /* Hover tombol utama */
    [data-testid="stMain"] [data-testid="stButton"] button:hover {
        background-color: var(--green-main) !important;
        border-color: var(--green-main) !important;
    }


    /* =========================================
       7. FORM SUBMIT BUTTON
    ========================================= */

    [data-testid="stMain"] [data-testid="stFormSubmitButton"] button {
        background-color: var(--green-dark) !important;
        color: var(--white) !important;
        -webkit-text-fill-color: var(--white) !important;

        border: 1px solid var(--green-dark) !important;
        border-radius: 7px !important;

        min-height: 44px;

        font-size: 14px !important;
        font-weight: 600 !important;

        box-shadow: none !important;
    }

    [data-testid="stMain"] [data-testid="stFormSubmitButton"] button p,
    [data-testid="stMain"] [data-testid="stFormSubmitButton"] button span {
        color: var(--white) !important;
        -webkit-text-fill-color: var(--white) !important;
    }

    [data-testid="stMain"] [data-testid="stFormSubmitButton"] button:hover {
        background-color: var(--green-main) !important;
        border-color: var(--green-main) !important;
    }


    /* =========================================
       8. INPUT FORM
    ========================================= */

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stDateInput"] input {

        background-color: var(--white) !important;

        color: var(--text-main) !important;
        -webkit-text-fill-color: var(--text-main) !important;

        border: 1px solid #D5E1D8 !important;
        border-radius: 7px !important;

        font-size: 14px !important;
    }

    /* Placeholder */
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: var(--text-light) !important;
        -webkit-text-fill-color: var(--text-light) !important;
        opacity: 1 !important;
    }

    /* Input labels */
    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stTextArea"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stDateInput"] label {
        color: var(--text-main) !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }

    /* Selectbox */
    [data-baseweb="select"] {
        color: var(--text-main) !important;
    }

    [data-baseweb="select"] > div {
        background-color: var(--white) !important;
        border-color: #D5E1D8 !important;
        border-radius: 7px !important;
    }

    [data-baseweb="select"] span {
        color: var(--text-main) !important;
    }

    /* Dropdown menu */
    [data-baseweb="popover"],
    [data-baseweb="menu"] {
        background-color: var(--white) !important;
    }

    [role="option"] {
        color: var(--text-main) !important;
    }


    /* =========================================
       9. PAGE HEADER
    ========================================= */

    .page-title {
        font-size: 29px;
        font-weight: 750;
        color: var(--green-dark) !important;
        margin-bottom: 7px;
    }

    .page-description {
        font-size: 14px;
        color: var(--text-muted) !important;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 18px;
        font-weight: 700;
        color: var(--green-dark) !important;
        margin-bottom: 8px;
    }


    /* =========================================
       10. STATISTIC CARDS
    ========================================= */

    .stat-card {
        background: var(--white);
        border: 1px solid var(--border);
        border-radius: 10px;

        padding: 20px 22px;
        min-height: 125px;

        position: relative;

        box-shadow: 0 2px 7px rgba(33, 79, 54, 0.035);
    }

    .stat-label {
        color: var(--text-muted) !important;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 12px;
    }

    .stat-value {
        color: var(--green-dark) !important;
        font-size: 30px;
        font-weight: 750;
    }

    .stat-note {
        color: var(--text-muted) !important;
        font-size: 12px;
        margin-top: 5px;
    }


    /* =========================================
       11. FEATURE CARDS
    ========================================= */

    .feature-title {
        color: #315B40 !important;
    }

    .feature-description {
        color: var(--text-muted) !important;
    }


    /* =========================================
       12. CONTENT CARDS
    ========================================= */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }


    /* =========================================
       13. DATA TABLE
    ========================================= */

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
        background: var(--white);
    }


    /* =========================================
       14. NOTICE
    ========================================= */

    .notice {
        background: var(--green-soft);
        border-left: 4px solid var(--green-main);
        border-radius: 7px;

        padding: 17px 20px;

        color: var(--green-dark) !important;

        font-size: 13px;
        line-height: 1.7;

        margin-top: 20px;
    }


    /* =========================================
       15. EXPANDER
    ========================================= */

    [data-testid="stExpander"] {
        background: var(--white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
    }

    [data-testid="stExpander"] summary {
        color: var(--green-dark) !important;
    }


    /* =========================================
       16. ALERT
    ========================================= */

    [data-testid="stAlert"] {
        border-radius: 8px;
        font-size: 13px;
    }


    /* =========================================
       17. DIVIDER
    ========================================= */

    hr {
        border-color: var(--border) !important;
    }


    /* =========================================
       18. FOCUS COLOR
    ========================================= */

    button:focus,
    input:focus,
    textarea:focus {
        outline-color: var(--green-main) !important;
    }

    [data-baseweb="input"]:focus-within,
    [data-baseweb="select"]:focus-within,
    [data-baseweb="textarea"]:focus-within {
        border-color: var(--green-main) !important;
        box-shadow: 0 0 0 1px var(--green-main) !important;
    }


    /* =========================================
       19. REMOVE DEFAULT STREAMLIT ELEMENTS
    ========================================= */

    #MainMenu,
    footer {
        visibility: hidden;
    }


    /* =========================================
       20. PAGE SWIPE TRANSITION
    ========================================= */

    @keyframes pageSwipeIn {
        from {
            opacity: 0;
            transform: translateX(25px);
        }

        to {
            opacity: 1;
            transform: translateX(0);
        }
    }


    /* =========================================
       21. REMOVE ORANGE STREAMLIT ACCENTS
    ========================================= */

    :root {
        --primary-color: #397A54 !important;
    }

    /* Radio button */
    [data-testid="stRadio"] label > div:first-child {
        border-color: var(--green-main) !important;
    }

    /* Checkbox */
    [data-testid="stCheckbox"] input:checked + div {
        background-color: var(--green-main) !important;
        border-color: var(--green-main) !important;
    }

    /* Slider */
    [data-testid="stSlider"] [role="slider"] {
        background-color: var(--green-main) !important;
    }

    /* Progress bar */
    [data-testid="stProgress"] > div > div {
        background-color: var(--green-main) !important;
    }

    </style>
    """, unsafe_allow_html=True)