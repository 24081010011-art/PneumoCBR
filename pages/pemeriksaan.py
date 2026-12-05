import streamlit as st
from datetime import date

from database.db import (
    get_patients,
    save_examination
)

from models.svm_model import (
    predict_patient
)


# ==========================================
# FUNGSI KONVERSI JENIS KELAMIN
# ==========================================

def normalize_gender(gender):

    gender_mapping = {
        "L": "M",
        "P": "F",
        "Laki-laki": "M",
        "Perempuan": "F",
        "Pria": "M",
        "Wanita": "F",
        "Male": "M",
        "Female": "F",
        "M": "M",
        "F": "F"
    }

    result = gender_mapping.get(
        str(gender).strip()
    )

    if result is None:
        raise ValueError(
            f"Format jenis kelamin tidak dikenali: {gender}"
        )

    return result


# ==========================================
# HALAMAN PEMERIKSAAN
# ==========================================

def show_pemeriksaan():

    # =====================================
    # HEADER HALAMAN
    # =====================================

    st.markdown(
        '<div class="page-title">Pemeriksaan Pasien</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-description">'
        'Masukkan hasil pemeriksaan klinis pasien untuk proses '
        'klasifikasi pneumonia menggunakan algoritma SVM.'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================
    # INISIALISASI SESSION STATE
    # =====================================

    if "hasil_pemeriksaan" not in st.session_state:
        st.session_state.hasil_pemeriksaan = []

    if "pemeriksaan_message" not in st.session_state:
        st.session_state.pemeriksaan_message = None

    if "hasil_prediksi" not in st.session_state:
        st.session_state.hasil_prediksi = None

    # =====================================
    # AMBIL DATA PASIEN
    # =====================================

    patients = get_patients()

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">Identitas Pasien</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Pilih pasien yang sudah terdaftar sebelum "
            "melakukan pemeriksaan."
        )

        if not patients:

            st.warning(
                "Belum ada pasien yang terdaftar. "
                "Silakan tambahkan pasien melalui halaman Data Pasien."
            )

            return

        pilihan_pasien = st.selectbox(
            "Pilih Pasien",
            options=patients,
            format_func=lambda p: (
                f"{p['patient_code']} - {p['name']} "
                f"({p['age']} tahun)"
            ),
            key="pilihan_pasien_pemeriksaan"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "ID Pasien",
                pilihan_pasien["patient_code"]
            )

        with col2:

            st.metric(
                "Usia",
                f"{pilihan_pasien['age']} tahun"
            )

        with col3:

            st.metric(
                "Jenis Kelamin",
                pilihan_pasien["gender"]
            )

    st.write("")

    # =====================================
    # FORM PEMERIKSAAN
    # =====================================

    with st.form("form_pemeriksaan"):

        # ---------------------------------
        # 01. TANDA VITAL
        # ---------------------------------

        with st.container(border=True):

            st.markdown(
                '<div class="section-title">01. Tanda Vital</div>',
                unsafe_allow_html=True
            )

            st.caption(
                "Masukkan hasil pengukuran kondisi fisik pasien."
            )

            col1, col2 = st.columns(2)

            with col1:

                suhu = st.number_input(
                    "Suhu Tubuh (Body Temperature)",
                    min_value=30.0,
                    max_value=45.0,
                    value=36.5,
                    step=0.1,
                    format="%.1f"
                )

                saturasi = st.number_input(
                    "Saturasi Oksigen (Oxygen Saturation)",
                    min_value=50,
                    max_value=100,
                    value=98
                )

            with col2:

                usia = st.number_input(
                    "Usia (Age)",
                    min_value=1,
                    max_value=120,
                    value=int(pilihan_pasien["age"])
                )

                st.date_input(
                    "Tanggal Pemeriksaan (Examination Date)",
                    value=date.today(),
                    disabled=True
                )

        st.write("")

        # ---------------------------------
        # 02. GEJALA KLINIS
        # ---------------------------------

        with st.container(border=True):

            st.markdown(
                '<div class="section-title">02. Gejala Klinis</div>',
                unsafe_allow_html=True
            )

            st.caption(
                "Pilih kondisi pasien berdasarkan hasil pemeriksaan."
            )

            col1, col2 = st.columns(2)

            with col1:

                # BATUK
                cough = st.selectbox(
                    "Batuk (Cough)",
                    ["Dry", "Wet", "Bloody"],
                    format_func=lambda x: {
                        "Dry": "Kering (Dry)",
                        "Wet": "Berdahak (Wet)",
                        "Bloody": "Berdarah (Bloody)"
                    }[x]
                )

                # DEMAM
                fever = st.selectbox(
                    "Demam (Fever)",
                    ["Low", "Moderate", "High"],
                    format_func=lambda x: {
                        "Low": "Ringan (Low)",
                        "Moderate": "Sedang (Moderate)",
                        "High": "Tinggi (High)"
                    }[x]
                )

                # SESAK NAPAS
                shortness = st.selectbox(
                    "Sesak Napas (Shortness of Breath)",
                    ["Mild", "Moderate", "Severe"],
                    format_func=lambda x: {
                        "Mild": "Ringan (Mild)",
                        "Moderate": "Sedang (Moderate)",
                        "Severe": "Berat (Severe)"
                    }[x]
                )

                # NYERI DADA
                chest_pain = st.selectbox(
                    "Nyeri Dada (Chest Pain)",
                    ["Mild", "Moderate", "Severe"],
                    format_func=lambda x: {
                        "Mild": "Ringan (Mild)",
                        "Moderate": "Sedang (Moderate)",
                        "Severe": "Berat (Severe)"
                    }[x]
                )

            with col2:

                # KELELAHAN
                fatigue = st.selectbox(
                    "Kelelahan (Fatigue)",
                    ["Mild", "Moderate", "Severe"],
                    format_func=lambda x: {
                        "Mild": "Ringan (Mild)",
                        "Moderate": "Sedang (Moderate)",
                        "Severe": "Berat (Severe)"
                    }[x]
                )

                # KEBINGUNGAN
                confusion = st.selectbox(
                    "Kebingungan / Disorientasi (Confusion)",
                    ["No", "Yes", "Unknown"],
                    format_func=lambda x: {
                        "No": "Tidak (No)",
                        "Yes": "Ya (Yes)",
                        "Unknown": "Tidak diketahui (Unknown)"
                    }[x],
                    help=(
                        "Confusion adalah kondisi ketika pasien "
                        "mengalami kebingungan atau disorientasi, "
                        "misalnya kesulitan mengenali tempat, waktu, "
                        "atau memahami keadaan sekitarnya."
                    )
                )

                # CRACKLES
                crackles = st.selectbox(
                    "Suara Crackles pada Paru-paru",
                    ["No", "Yes"],
                    format_func=lambda x: {
                        "No": "Tidak ada (No)",
                        "Yes": "Ada (Yes)"
                    }[x],
                    help=(
                        "Crackles adalah suara napas tambahan "
                        "seperti letupan atau gemeretak halus "
                        "yang dapat terdengar melalui stetoskop."
                    )
                )

                # WARNA DAHAK
                sputum = st.selectbox(
                    "Warna Dahak (Sputum Color)",
                    [
                        "Clear",
                        "Yellow",
                        "Green",
                        "Bloody",
                        "Unknown"
                    ],
                    format_func=lambda x: {
                        "Clear": "Bening (Clear)",
                        "Yellow": "Kuning (Yellow)",
                        "Green": "Hijau (Green)",
                        "Bloody": "Berdarah (Bloody)",
                        "Unknown": "Tidak diketahui (Unknown)"
                    }[x]
                )

        st.write("")

        # ---------------------------------
        # TOMBOL PROSES
        # ---------------------------------

        submitted = st.form_submit_button(
            "Proses Pemeriksaan SVM",
            type="primary",
            use_container_width=True
        )

        # =================================
        # PROSES PREDIKSI
        # =================================

        if submitted:

            try:

                # -------------------------
                # DATA KLINIS PASIEN
                # -------------------------

                clinical_data = {

                    "age": int(usia),

                    "gender": normalize_gender(
                        pilihan_pasien["gender"]
                    ),

                    "temperature": float(suhu),

                    "oxygen_saturation": int(saturasi),

                    "Cough": cough,

                    "Fever": fever,

                    "Shortness_of_breath": shortness,

                    "Chest_pain": chest_pain,

                    "Fatigue": fatigue,

                    "Confusion": confusion,

                    "Crackles": crackles,

                    "Sputum_color": sputum
                }

                # -------------------------
                # PREDIKSI MENGGUNAKAN SVM
                # -------------------------

                hasil_svm = predict_patient(
                    clinical_data
                )

                prediction = hasil_svm["prediction"]

                confidence = hasil_svm["confidence"]

                # -------------------------
                # SIMPAN KE DATABASE
                # -------------------------

                examination_id = save_examination(

                    patient_code=pilihan_pasien["patient_code"],

                    examination_date=date.today(),

                    clinical_data=clinical_data,

                    prediction=prediction,

                    confidence=confidence
                )

                # -------------------------
                # SIMPAN HASIL PEMERIKSAAN
                # -------------------------

                hasil = {

                    "ID Pemeriksaan": examination_id,

                    "ID Pasien": pilihan_pasien["patient_code"],

                    "Nama Pasien": pilihan_pasien["name"],

                    "Usia": int(usia),

                    "Suhu": float(suhu),

                    "Oxygen_saturation": int(saturasi),

                    "Fever": fever,

                    "Cough": cough,

                    "Shortness_of_breath": shortness,

                    "Chest_pain": chest_pain,

                    "Fatigue": fatigue,

                    "Confusion": confusion,

                    "Crackles": crackles,

                    "Sputum_color": sputum,

                    "Prediksi": prediction,

                    "Confidence": confidence,

                    "Probabilitas": hasil_svm["probabilities"],

                    "Tanggal Pemeriksaan": date.today().strftime(
                        "%d-%m-%Y"
                    )
                }

                st.session_state.hasil_pemeriksaan.append(
                    hasil
                )

                st.session_state.pemeriksaan_terakhir = hasil

                st.session_state.hasil_prediksi = hasil

                st.session_state.pemeriksaan_message = (
                    "success",
                    f"Pemeriksaan berhasil diproses. "
                    f"ID Pemeriksaan: {examination_id}"
                )

            except Exception as e:

                st.session_state.pemeriksaan_message = (
                    "error",
                    f"Gagal memproses pemeriksaan: {e}"
                )

            st.rerun()

    # =====================================
    # NOTIFIKASI
    # =====================================

    if st.session_state.pemeriksaan_message:

        message_type, message_text = (
            st.session_state.pemeriksaan_message
        )

        if message_type == "success":

            st.success(message_text)

        else:

            st.error(message_text)

        st.session_state.pemeriksaan_message = None

    # =====================================
    # HASIL PREDIKSI SVM
    # =====================================

    hasil = st.session_state.hasil_prediksi

    if hasil:

        st.write("")

        st.markdown(
            '<div class="section-title">Hasil Klasifikasi SVM</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"Hasil pemeriksaan pasien "
            f"{hasil['Nama Pasien']} "
            f"({hasil['ID Pasien']})."
        )

        col1, col2 = st.columns(2)

        with col1:

            if hasil["Prediksi"] == "Yes":

                st.error(
                    "Prediksi SVM: Pneumonia"
                )

            else:

                st.success(
                    "Prediksi SVM: Tidak Pneumonia"
                )

        with col2:

            st.metric(
                "Confidence Model",
                f"{hasil['Confidence']:.2f}%"
            )

        # ---------------------------------
        # PROBABILITAS KLASIFIKASI
        # ---------------------------------

        st.markdown("#### Probabilitas Klasifikasi")

        probabilities = hasil["Probabilitas"]

        col1, col2 = st.columns(2)

        with col1:

            st.write("Tidak Pneumonia (No)")

            st.progress(
                probabilities.get("No", 0.0)
            )

            st.caption(
                f"{probabilities.get('No', 0.0) * 100:.2f}%"
            )

        with col2:

            st.write("Pneumonia (Yes)")

            st.progress(
                probabilities.get("Yes", 0.0)
            )

            st.caption(
                f"{probabilities.get('Yes', 0.0) * 100:.2f}%"
            )

        # ---------------------------------
        # INFORMASI HASIL
        # ---------------------------------

        st.info(
            "Hasil ini merupakan prediksi model machine learning "
            "berdasarkan pola dataset penelitian. Nilai confidence "
            "menunjukkan probabilitas keluaran model, bukan ukuran "
            "kepastian diagnosis klinis."
        )

        st.markdown(
            """
            <div class="notice">
                <b>Informasi Pemeriksaan</b><br>
                Hasil klasifikasi SVM akan digunakan sebagai salah satu
                informasi dalam proses Case-Based Reasoning (CBR).
                Hasil sistem ini bukan pengganti diagnosis atau
                keputusan medis oleh tenaga kesehatan.
            </div>
            """,
            unsafe_allow_html=True
        )