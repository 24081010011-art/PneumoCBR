import streamlit as st
import html

def format_detail_kondisi(clinical_data):
    label_mapping = {
        "age": "Usia",
        "gender": "Jenis Kelamin",
        "temperature": "Suhu Tubuh",
        "oxygen_saturation": "Saturasi Oksigen",
        "Cough": "Batuk",
        "Fever": "Demam",
        "Shortness_of_breath": "Sesak Napas",
        "Chest_pain": "Nyeri Dada",
        "Fatigue": "Kelelahan",
        "Confusion": "Kebingungan",
        "Crackles": "Crackles",
        "Sputum_color": "Warna Dahak",
    }

    value_mapping = {
        "M": "Laki-laki",
        "F": "Perempuan",
        "Dry": "Kering",
        "Wet": "Berdahak",
        "Bloody": "Berdarah",
        "Low": "Rendah",
        "Moderate": "Sedang",
        "High": "Tinggi",
        "Mild": "Ringan",
        "Severe": "Berat",
        "Yes": "Ya",
        "No": "Tidak",
        "Unknown": "Tidak diketahui",
        "Clear": "Bening",
        "Yellow": "Kuning",
        "Green": "Hijau",
    }

    rows = []

    for key, value in clinical_data.items():
        label = label_mapping.get(key, key)

        if value is None or str(value).strip().lower() in ["null", "none", "nan", ""]:
            value = "Tidak tersedia"
        else:
            value = value_mapping.get(str(value), value)

        if key == "age" and value != "Tidak tersedia":
            value = f"{value} tahun"
        elif key == "temperature" and value != "Tidak tersedia":
            value = f"{value} °C"
        elif key == "oxygen_saturation" and value != "Tidak tersedia":
            value = f"{value}%"

        rows.append({"Parameter": label, "Hasil": value})

    return rows

from database.db import get_examinations
from models.cbr_engine import (
    retrieve_similar_cases,
    get_case_base
)


def show_kasus_serupa():

    # =====================================
    # HEADER
    # =====================================

    st.markdown(
        '<div class="page-title">Kasus Serupa</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-description">'
        'Temukan kasus terdahulu yang memiliki kemiripan '
        'dengan kondisi klinis pasien menggunakan metode '
        'Case-Based Reasoning.'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================
    # STYLE
    # =====================================

    st.markdown("""
    <style>

    .case-card {
        background: #FFFFFF;
        border: 1px solid #E1EAE3;
        border-radius: 10px;
        padding: 22px 24px;
        margin: 12px 0 8px 0;
        box-shadow: 0 2px 8px rgba(30, 65, 43, 0.04);
    }

    .case-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
    }

    .case-number {
        color: #66816F;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
        margin-bottom: 6px;
    }

    .case-patient {
        color: #234B34;
        font-size: 19px;
        font-weight: 700;
    }

    .case-date {
        color: #84928A;
        font-size: 12px;
        margin-top: 5px;
    }

    .similarity-box {
        text-align: right;
        min-width: 130px;
    }

    .similarity-label {
        color: #84928A;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.7px;
    }

    .similarity-value {
        color: #397A54;
        font-size: 28px;
        font-weight: 700;
        margin-top: 2px;
    }

    .similarity-track {
        height: 7px;
        background: #EAF0EB;
        border-radius: 10px;
        overflow: hidden;
        margin-top: 18px;
    }

    .similarity-fill {
        height: 100%;
        background: #397A54;
        border-radius: 10px;
    }

    .case-card-divider {
        height: 1px;
        background: #EAF0EB;
        margin: 18px 0;
    }

    .case-diagnosis-label,
    .case-solution-label {
        color: #84928A;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.8px;
        margin-bottom: 9px;
    }

    .diagnosis-badge {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 5px;
        font-size: 12px;
        font-weight: 600;
    }

    .diagnosis-badge.positive {
        background: #FCECEC;
        color: #A43E3E;
    }

    .diagnosis-badge.negative {
        background: #EAF4ED;
        color: #397A54;
    }

    .diagnosis-badge.neutral {
        background: #F0F2F0;
        color: #59665D;
    }

    .reuse-card {
        background: #FFFFFF;
        border: 1px solid #DCE8DE;
        border-left: 4px solid #397A54;
        border-radius: 9px;
        padding: 22px 24px;
        margin-top: 12px;
    }

    .reuse-label {
        color: #718078;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 12px;
    }

    .reuse-title {
        color: #214F36;
        font-size: 19px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .reuse-description {
        color: #53665A;
        font-size: 13px;
        line-height: 1.7;
    }

    .reuse-source {
        color: #718078;
        font-size: 12px;
        margin-top: 16px;
        padding-top: 13px;
        border-top: 1px solid #EAF0EB;
    }

    </style>
    """, unsafe_allow_html=True)

    # =====================================
    # AMBIL DATA
    # =====================================

    examinations = get_examinations()
    case_base = get_case_base()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Pemeriksaan", len(examinations))

    with col2:
        st.metric("Total Basis Kasus", len(case_base))

    st.write("")

    # =====================================
    # PILIH PEMERIKSAAN
    # =====================================

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">'
            'Pilih Pemeriksaan Pasien'
            '</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Pilih pemeriksaan yang ingin dibandingkan "
            "dengan kasus terdahulu."
        )

        if not examinations:

            st.warning(
                "Belum terdapat data pemeriksaan. "
                "Silakan lakukan pemeriksaan terlebih dahulu."
            )

            return

        pilihan = st.selectbox(
            "Data Pemeriksaan",
            options=examinations,
            format_func=lambda x: (
                f"#{x['id']} - {x['patient_code']} "
                f"- {x['examination_date']} "
                f"- Prediksi: {x['prediction'] or 'Belum ada'}"
            ),
            key="pilihan_retrieve"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("ID Pemeriksaan", pilihan["id"])

        with col2:
            st.metric("ID Pasien", pilihan["patient_code"])

        with col3:
            st.metric("Prediksi SVM", pilihan["prediction"] or "-")

        st.write("")

        cari = st.button(
            "Cari Kasus Serupa",
            type="primary",
            width="stretch"
        )

    # =====================================
    # PROSES RETRIEVE
    # =====================================

    if cari:

        st.session_state.hasil_retrieve = pilihan["id"]

        st.session_state.pop("hasil_reuse", None)

    # =====================================
    # HASIL RETRIEVE
    # =====================================

    selected_id = st.session_state.get("hasil_retrieve")

    if selected_id is None:
        return

    selected_examination = next(
        (
            item for item in examinations
            if item["id"] == selected_id
        ),
        None
    )

    if selected_examination is None:
        st.warning("Data pemeriksaan tidak ditemukan.")
        return

    new_case = selected_examination["clinical_data"]

    st.write("")

    st.markdown(
        '<div class="section-title">'
        'Hasil Pencarian Kasus Serupa'
        '</div>',
        unsafe_allow_html=True
    )

    results = retrieve_similar_cases(
        new_case,
        top_k=5
    )

    if not results:

        st.info(
            "Belum terdapat kasus di dalam basis kasus. "
            "Silakan lakukan proses Retain terlebih dahulu."
        )

        return

    st.caption(
        f"Ditemukan {len(results)} kasus dengan "
        "nilai kemiripan tertinggi."
    )

    # =====================================
    # DAFTAR KASUS SERUPA
    # =====================================

    for index, case in enumerate(results, start=1):

        similarity = case["similarity"]

        patient_code = html.escape(
            str(case["patient_code"] or "Tidak tersedia")
        )

        diagnosis = str(case["diagnosis"] or "").strip()

        if diagnosis.lower() == "yes":
            diagnosis_label = "Pneumonia"
            diagnosis_class = "positive"

        elif diagnosis.lower() == "no":
            diagnosis_label = "Tidak Pneumonia"
            diagnosis_class = "negative"

        else:
            diagnosis_label = diagnosis or "Belum tersedia"
            diagnosis_class = "neutral"

        diagnosis_label = html.escape(diagnosis_label)

        # Kasus dari dataset bukan pemeriksaan aplikasi.
        if case.get("source") == "Initial Dataset - Training 70%":
            case_date = "Sumber: Dataset Penelitian"
        else:
            case_date = (
                f"Pemeriksaan: {case['examination_date']}"
                if case.get("examination_date")
                else "Tanggal tidak tersedia"
            )

        case_date = html.escape(case_date)

        solution = html.escape(
            str(
                case["solution"] or
                "Belum terdapat catatan solusi pada kasus ini."
            )
        )

        st.html(
            f"""
            <div class="case-card">

                <div class="case-card-header">

                    <div>
                        <div class="case-number">
                            KASUS {index:02d}
                        </div>

                        <div class="case-patient">
                            {patient_code}
                        </div>

                        <div class="case-date">
                            {case_date}
                        </div>
                    </div>

                    <div class="similarity-box">
                        <div class="similarity-label">
                            TINGKAT KEMIRIPAN
                        </div>

                        <div class="similarity-value">
                            {similarity:.2f}%
                        </div>
                    </div>

                </div>

                <div class="similarity-track">
                    <div class="similarity-fill"
                         style="width: {similarity:.2f}%;">
                    </div>
                </div>

                <div class="case-card-divider"></div>

                <div class="case-diagnosis-label">
                    DIAGNOSIS KASUS TERDAHULU
                </div>

                <span class="diagnosis-badge {diagnosis_class}">
                    {diagnosis_label}
                </span>

                <div class="case-solution-label"
                     style="margin-top:20px;">
                    CATATAN KASUS
                </div>

                <div class="reuse-description">
                    {solution}
                </div>

            </div>
            """,
        )

        with st.expander("Detail Kondisi Pasien"):
            detail = format_detail_kondisi(case.get("clinical_data", {}))
            st.table(detail)

    # =====================================
    # INFORMASI RETRIEVE
    # =====================================

    st.write("")

    st.info(
        "Tahap Retrieve selesai. Sistem telah mengurutkan "
        "kasus terdahulu berdasarkan tingkat kemiripan "
        "kondisi klinis."
    )

    # =====================================
    # TAHAP REUSE
    # =====================================

    st.write("")

    st.markdown(
        '<div class="section-title">Tahap Reuse</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="page-description">
            Sistem menggunakan diagnosis historis dari kasus
            terdahulu sebagai referensi untuk pemeriksaan baru.
        </div>
        """,
        unsafe_allow_html=True
    )

    best_case = results[0]

    best_diagnosis = str(
        best_case["diagnosis"] or "Tidak tersedia"
    ).strip()

    if best_diagnosis.lower() == "yes":
        best_diagnosis_label = "Pneumonia"
    elif best_diagnosis.lower() == "no":
        best_diagnosis_label = "Tidak Pneumonia"
    else:
        best_diagnosis_label = best_diagnosis

    st.html(
        f"""
        <div class="reuse-card">

            <div class="reuse-label">
                REFERENSI KASUS TERPILIH
            </div>

            <div class="reuse-title">
                {html.escape(str(best_case['patient_code'] or '-'))}
            </div>

            <div class="reuse-description">
                Kasus ini memiliki tingkat kemiripan
                <b>{best_case['similarity']:.2f}%</b>
                dan menjadi referensi utama berdasarkan
                hasil pencarian.
            </div>

            <div class="reuse-source">
                ID Kasus: {best_case['case_id']}
                &nbsp; | &nbsp;
                Diagnosis historis:
                {html.escape(best_diagnosis_label)}
            </div>

        </div>
        """,
    )

    st.write("")

    st.markdown("**Hasil penggunaan kembali kasus (Reuse)**")

    if best_diagnosis.lower() in ["yes", "no"]:

        st.success(
            f"Referensi diagnosis historis dari kasus "
            f"{best_case['patient_code']}: "
            f"**{best_diagnosis_label}**."
        )

        st.caption(
            "Informasi ini merupakan hasil penggunaan kembali "
            "label kasus terdahulu, bukan diagnosis medis "
            "otomatis terhadap pasien baru."
        )

    else:

        st.warning(
            "Kasus terpilih belum memiliki informasi diagnosis "
            "yang dapat digunakan sebagai referensi."
        )

    # =====================================
    # SIMPAN HASIL REUSE KE SESSION
    # =====================================

    if st.button(
        "Gunakan Kasus Ini sebagai Referensi",
        type="primary",
        width="stretch"
    ):

        st.session_state.hasil_reuse = {
            "examination_id": selected_examination["id"],
            "case_id": best_case["case_id"],
            "patient_code": best_case["patient_code"],
            "diagnosis": best_case["diagnosis"],
            "solution": best_case["solution"],
            "similarity": best_case["similarity"],
            "clinical_data": best_case["clinical_data"]
        }

        st.success(
            "Referensi kasus berhasil dipilih. "
            "Silakan lanjutkan ke tahap Tinjau Hasil."
        )

    # =====================================
    # DISCLAIMER
    # =====================================

    st.caption(
        "Catatan: Hasil Retrieve dan Reuse merupakan "
        "referensi berbasis kasus terdahulu, bukan diagnosis "
        "atau keputusan pengobatan otomatis. Seluruh hasil "
        "tetap memerlukan peninjauan tenaga medis."
    )