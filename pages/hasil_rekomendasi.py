import streamlit as st

from database.db import (
    get_examinations,
    get_review_result_by_examination_id
)

# =====================================================
# FUNGSI BANTU
# =====================================================

def normalize_diagnosis(value):
    value = str(value or "").strip().lower()

    if value in ["yes", "pneumonia"]:
        return "Pneumonia"

    if value in ["no", "tidak pneumonia"]:
        return "Tidak Pneumonia"

    return "Tidak diketahui"


def get_examination_by_id(examination_id):
    if not examination_id:
        return None

    examinations = get_examinations()

    for examination in examinations:
        if str(examination.get("id")) == str(examination_id):
            return examination

    return None


def format_value(value):
    if value is None or str(value).strip() == "":
        return "-"

    return str(value)


# =====================================================
# HALAMAN HASIL REKOMENDASI
# =====================================================

def show_hasil_rekomendasi():

    hasil_revise = (
        st.session_state.get("hasil_revise")
        or st.session_state.get("hasil_rekomendasi")
    )

    if not isinstance(hasil_revise, dict):

        # Cari hasil Revise terbaru dari database
        examinations = get_examinations()

        for examination in examinations:

            hasil_database = get_review_result_by_examination_id(
                examination["id"]
            )

            if hasil_database:
                hasil_revise = hasil_database
                break

    if not isinstance(hasil_revise, dict):

        st.info(
            "Belum tersedia hasil rekomendasi. "
            "Silakan lakukan pemeriksaan, Retrieve, Reuse, "
            "dan Revise terlebih dahulu."
        )

        return

    st.markdown(
        '<div class="page-title">Hasil Rekomendasi</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Ringkasan hasil klasifikasi SVM dan analisis Case-Based "
        "Reasoning berdasarkan proses Retrieve, Reuse, dan Revise."
    )

    st.divider()

    # =================================================
    # AMBIL DATA REVISE
    # =================================================

    hasil_revise = (
        st.session_state.get("hasil_revise")
        or st.session_state.get("hasil_rekomendasi")
    )

    if not isinstance(hasil_revise, dict):

        st.warning(
            "Belum tersedia hasil rekomendasi. "
            "Silakan lakukan pemeriksaan, Retrieve, Reuse, "
            "dan simpan hasil peninjauan pada halaman Tinjau Hasil."
        )

        st.info(
            "Setelah tahap Revise selesai, hasilnya akan ditampilkan "
            "secara otomatis pada halaman ini."
        )

        return

    examination_id = hasil_revise.get("examination_id")

    if not examination_id:

        st.error("ID pemeriksaan tidak ditemukan pada hasil Revise.")
        return

    # =================================================
    # AMBIL DATA PEMERIKSAAN
    # =================================================

    try:
        examination = get_examination_by_id(examination_id)

    except Exception as error:
        st.error(f"Gagal mengambil data pemeriksaan: {error}")
        return

    if not examination:

        st.error(
            f"Data pemeriksaan dengan ID {examination_id} "
            "tidak ditemukan."
        )
        return

    clinical_data = examination.get("clinical_data", {})

    if not isinstance(clinical_data, dict):
        clinical_data = {}

    # =================================================
    # IDENTITAS DAN HASIL
    # =================================================

    patient_code = examination.get(
        "patient_code",
        hasil_revise.get("patient_code", "-")
    )

    prediction = normalize_diagnosis(
        hasil_revise.get("svm_prediction")
    )

    confidence = hasil_revise.get("confidence", 0)

    try:
        confidence = float(confidence or 0)
    except (ValueError, TypeError):
        confidence = 0

    if 0 < confidence <= 1:
        confidence *= 100

    reference_patient = hasil_revise.get(
        "reference_patient_code", "-"
    )

    reference_diagnosis = normalize_diagnosis(
        hasil_revise.get("reference_diagnosis")
    )

    similarity = hasil_revise.get("similarity", 0)

    try:
        similarity = float(similarity or 0)
    except (ValueError, TypeError):
        similarity = 0

    decision = hasil_revise.get("decision", "-")
    review_notes = hasil_revise.get("review_notes", "")
    original_solution = hasil_revise.get("original_solution", "")
    revised_solution = hasil_revise.get("revised_solution", "")
    reviewed_at = hasil_revise.get("reviewed_at", "-")

    # =================================================
    # IDENTITAS PASIEN
    # =================================================

    st.subheader("Identitas Pemeriksaan")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("ID Pemeriksaan", f"#{examination_id}")

    with col2:
        st.metric("ID Pasien", patient_code)

    with col3:
        st.metric(
            "Tanggal Pemeriksaan",
            format_value(examination.get("examination_date"))
        )

    # =================================================
    # HASIL KLASIFIKASI SVM
    # =================================================

    st.divider()
    st.subheader("Hasil Klasifikasi SVM")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Prediksi SVM",
            prediction
        )

    with col2:
        st.metric(
            "Confidence Model",
            f"{confidence:.2f}%"
        )

    st.progress(
        min(max(confidence / 100, 0.0), 1.0)
    )

    st.caption(
        "Confidence merupakan probabilitas keluaran model "
        "berdasarkan data penelitian, bukan kepastian diagnosis klinis."
    )

    # =================================================
    # KASUS REFERENSI
    # =================================================

    st.divider()
    st.subheader("Kasus Referensi CBR")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "ID Kasus Referensi",
            f"#{hasil_revise.get('case_id') or '-'}"
        )

    with col2:
        st.metric(
            "Pasien Referensi",
            reference_patient
        )

    with col3:
        st.metric(
            "Tingkat Kemiripan",
            f"{similarity:.2f}%"
        )

    st.markdown("**Diagnosis historis kasus referensi**")

    if reference_diagnosis == "Pneumonia":
        st.warning(reference_diagnosis)
    elif reference_diagnosis == "Tidak Pneumonia":
        st.success(reference_diagnosis)
    else:
        st.info(reference_diagnosis)

    st.caption(
        "Diagnosis historis merupakan label dari kasus terdahulu "
        "yang digunakan sebagai referensi dalam proses Reuse."
    )

    # =================================================
    # PERBANDINGAN HASIL
    # =================================================

    st.divider()
    st.subheader("Perbandingan Hasil Analisis")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Klasifikasi SVM**")
        st.info(prediction)

    with col2:
        st.markdown("**Diagnosis Kasus Referensi**")
        st.info(reference_diagnosis)

    if prediction == reference_diagnosis:

        st.success(
            "Hasil klasifikasi SVM dan diagnosis historis "
            "kasus referensi menunjukkan kesesuaian."
        )

    else:

        st.warning(
            "Terdapat perbedaan antara hasil klasifikasi SVM "
            "dan diagnosis historis kasus referensi. "
            "Perbedaan tersebut telah menjadi bagian dari "
            "proses peninjauan Revise."
        )

    # =================================================
    # HASIL REVISE
    # =================================================

    st.divider()
    st.subheader("Hasil Peninjauan (Revise)")

    st.markdown("**Keputusan Peninjauan**")

    st.info(decision)

    st.markdown("**Catatan Peninjauan**")

    if review_notes.strip():
        st.write(review_notes)
    else:
        st.caption("Tidak terdapat catatan peninjauan.")

    st.markdown("**Rekomendasi Setelah Peninjauan**")

    if revised_solution.strip():
        st.success(revised_solution)
    else:
        st.info(
            "Belum terdapat rekomendasi tertulis setelah peninjauan."
        )

    st.markdown("**Informasi dari Kasus Referensi**")

    if original_solution.strip():
        st.write(original_solution)
    else:
        st.caption(
            "Kasus referensi belum memiliki catatan solusi."
        )

    st.caption(f"Waktu peninjauan: {reviewed_at}")

    # =================================================
    # RINGKASAN HASIL REKOMENDASI
    # =================================================

    st.divider()
    st.subheader("Ringkasan Hasil Rekomendasi")

    if prediction == reference_diagnosis:

        ringkasan = (
            f"Model SVM menghasilkan klasifikasi {prediction} "
            f"dengan confidence {confidence:.2f}%. "
            f"Kasus referensi {reference_patient} memiliki "
            f"kemiripan {similarity:.2f}% dan diagnosis historis "
            f"{reference_diagnosis}. Kedua informasi tersebut "
            "menunjukkan hasil yang sesuai."
        )

    else:

        ringkasan = (
            f"Model SVM menghasilkan klasifikasi {prediction} "
            f"dengan confidence {confidence:.2f}%. "
            f"Sementara itu, kasus referensi {reference_patient} "
            f"memiliki kemiripan {similarity:.2f}% dengan diagnosis "
            f"historis {reference_diagnosis}. Terdapat perbedaan "
            "hasil sehingga diperlukan peninjauan lebih lanjut."
        )

    st.markdown(
        f"""
        <div style="
            background:#F1F6F2;
            border-left:4px solid #397A54;
            padding:18px 20px;
            border-radius:5px;
            line-height:1.8;
            color:#315B40;
        ">
            {ringkasan}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        "Ringkasan ini merupakan informasi pendukung berdasarkan "
        "keluaran model dan kasus historis. Bukan diagnosis medis, "
        "resep, atau keputusan pengobatan otomatis."
    )

    # =================================================
    # STATUS PROSES
    # =================================================

    st.divider()
    st.subheader("Status Proses CBR")

    status_data = [
        ("Retrieve", "Kasus terdahulu berhasil ditemukan."),
        ("Reuse", "Diagnosis historis digunakan sebagai referensi."),
        ("Revise", "Hasil peninjauan berhasil disimpan."),
        ("Retain", "Menunggu penyimpanan ke Basis Kasus.")
    ]

    for tahap, keterangan in status_data:

        col1, col2 = st.columns([1, 4])

        with col1:
            st.success(f"{tahap} - Selesai"
                       if tahap != "Retain"
                       else f"{tahap} - Berikutnya")

        with col2:
            st.write(keterangan)

    # =================================================
    # NAVIGASI KE BASIS KASUS
    # =================================================

    st.divider()

    if st.button(
        "Lanjut ke Basis Kasus",
        type="primary",
        width="stretch"
    ):

        st.session_state.active_page = "Basis Kasus"
        st.rerun()