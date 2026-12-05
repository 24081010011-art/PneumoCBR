import streamlit as st
from datetime import datetime

from database.db import (
    get_examinations,
    save_review_result,
    get_review_result_by_examination_id
)


# ==========================================
# FUNGSI BANTU
# ==========================================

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


# ==========================================
# HALAMAN TINJAU HASIL
# ==========================================

def show_tinjau_hasil():

    st.markdown(
        '<div class="page-title">Tinjau Hasil</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Tahap Revise pada Case-Based Reasoning (CBR) "
        "untuk meninjau dan menyesuaikan rekomendasi berdasarkan kasus serupa."
    )

    st.divider()

    # ==========================================
    # AMBIL DATA REUSE
    # ==========================================

    hasil_reuse = st.session_state.get("hasil_reuse")

    if isinstance(hasil_reuse, list):
        hasil_reuse = hasil_reuse[0] if hasil_reuse else None

    if not isinstance(hasil_reuse, dict):

        st.warning(
            "Belum ada kasus referensi yang dipilih. "
            "Silakan lakukan Retrieve dan Reuse terlebih dahulu."
        )

        return

    # ==========================================
    # AMBIL ID PEMERIKSAAN
    # ==========================================

    examination_id = hasil_reuse.get("examination_id")

    if not examination_id:

        st.error(
            "ID pemeriksaan tidak ditemukan pada data Reuse. "
            "Silakan kembali ke halaman Kasus Serupa."
        )

        return

    # ==========================================
    # AMBIL DATA PEMERIKSAAN
    # ==========================================

    try:

        hasil_pemeriksaan = get_examination_by_id(examination_id)

    except Exception as error:

        st.error(f"Gagal mengambil data pemeriksaan: {error}")
        return

    if not hasil_pemeriksaan:

        st.error(
            f"Data pemeriksaan dengan ID {examination_id} "
            "tidak ditemukan di database."
        )

        return

    # ==========================================
    # AMBIL HASIL PREDIKSI SVM
    # ==========================================

    hasil_prediksi = st.session_state.get("hasil_prediksi")

    prediksi_svm = hasil_pemeriksaan.get("prediction")

    confidence = hasil_pemeriksaan.get("confidence", 0)

    if not prediksi_svm and isinstance(hasil_prediksi, dict):

        prediksi_svm = hasil_prediksi.get("prediction")

        confidence = hasil_prediksi.get(
            "confidence", confidence
        )

    if not prediksi_svm:
        prediksi_svm = "Tidak diketahui"

    try:
        confidence = float(confidence or 0)
    except (ValueError, TypeError):
        confidence = 0

    if 0 < confidence <= 1:
        confidence *= 100

    # ==========================================
    # IDENTITAS PEMERIKSAAN DAN REFERENSI
    # ==========================================

    patient_code = hasil_pemeriksaan.get("patient_code", "-")

    reference_patient_code = hasil_reuse.get("patient_code", "-")

    diagnosis_kasus = hasil_reuse.get(
        "diagnosis", "Tidak diketahui"
    )

    similarity = hasil_reuse.get("similarity", 0)

    try:
        similarity = float(similarity or 0)
    except (ValueError, TypeError):
        similarity = 0

    solution = hasil_reuse.get("solution") or ""

    diagnosis_svm = normalize_diagnosis(prediksi_svm)

    diagnosis_referensi = normalize_diagnosis(diagnosis_kasus)

    # ==========================================
    # CEK HASIL REVISE SEBELUMNYA
    # ==========================================

    hasil_revise_db = get_review_result_by_examination_id(
        examination_id
    )

    if isinstance(hasil_revise_db, dict):

        hasil_revise_lama = hasil_revise_db

    else:

        hasil_revise_lama = None

    # ==========================================
    # INFORMASI PEMERIKSAAN
    # ==========================================

    st.subheader("Informasi Pemeriksaan")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Prediksi SVM", diagnosis_svm)

    with col2:
        st.metric("Confidence SVM", f"{confidence:.2f}%")

    with col3:
        st.metric("Kemiripan Kasus", f"{similarity:.2f}%")

    st.caption(
        f"ID Pemeriksaan: {examination_id} "
        f"| ID Pasien: {patient_code}"
    )

    st.divider()

    # ==========================================
    # PERBANDINGAN HASIL
    # ==========================================

    st.subheader("Perbandingan Hasil")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Hasil Prediksi SVM")

        st.info(f"**{diagnosis_svm}**")

        st.caption(
            "Hasil klasifikasi dari model Support Vector Machine "
            "berdasarkan data pemeriksaan."
        )

    with col2:

        st.markdown("#### Diagnosis Kasus Referensi")

        st.info(f"**{diagnosis_referensi}**")

        st.caption(
            f"Kasus referensi berasal dari {reference_patient_code} "
            f"dengan tingkat kemiripan {similarity:.2f}%."
        )

    if diagnosis_svm == diagnosis_referensi:

        st.success(
            "Hasil prediksi SVM dan diagnosis kasus referensi sesuai."
        )

    else:

        st.warning(
            "Terdapat perbedaan antara prediksi SVM dan diagnosis "
            "kasus referensi. Hasil perlu ditinjau lebih lanjut."
        )

    st.divider()

    # ==========================================
    # REKOMENDASI KASUS REFERENSI
    # ==========================================

    st.subheader("Rekomendasi dari Kasus Referensi")

    if solution.strip():

        st.info(solution)

    else:

        st.info(
            "Kasus referensi belum memiliki informasi solusi "
            "atau rekomendasi yang tersimpan."
        )

    st.caption(
        "Informasi ini merupakan referensi dari kasus terdahulu "
        "dan bukan pengganti pemeriksaan atau keputusan medis."
    )

    st.divider()

    # ==========================================
    # PROSES REVISE
    # ==========================================

    st.subheader("Peninjauan dan Penyesuaian")

    # Jika hasil sudah pernah disimpan, tampilkan kembali.
    keputusan_default = 0
    catatan_default = ""
    rekomendasi_default = ""

    if hasil_revise_lama:

        if hasil_revise_lama.get("decision") == "Rekomendasi perlu disesuaikan":
            keputusan_default = 1

        catatan_default = hasil_revise_lama.get(
            "review_notes", ""
        )

        rekomendasi_default = hasil_revise_lama.get(
            "revised_solution", ""
        )

    keputusan = st.radio(
        "Keputusan peninjauan",
        options=[
            "Rekomendasi diterima sebagai referensi",
            "Rekomendasi perlu disesuaikan"
        ],
        index=keputusan_default,
        key=f"keputusan_revise_{examination_id}"
    )

    catatan = st.text_area(
        "Catatan hasil peninjauan",
        value=catatan_default,
        placeholder=(
            "Tuliskan alasan penerimaan atau penyesuaian rekomendasi..."
        ),
        height=120,
        key=f"catatan_revise_{examination_id}"
    )

    if keputusan == "Rekomendasi perlu disesuaikan":

        rekomendasi_revisi = st.text_area(
            "Hasil penyesuaian rekomendasi",
            value=rekomendasi_default,
            placeholder=(
                "Tuliskan hasil penyesuaian berdasarkan peninjauan..."
            ),
            height=120,
            key=f"rekomendasi_revisi_{examination_id}"
        )

    else:

        rekomendasi_revisi = solution

    st.divider()

    # ==========================================
    # SIMPAN HASIL REVISE
    # ==========================================

    if st.button(
        "Simpan Hasil Peninjauan",
        type="primary",
        width="stretch"
    ):

        if (
            keputusan == "Rekomendasi perlu disesuaikan"
            and not rekomendasi_revisi.strip()
        ):

            st.error(
                "Silakan isi hasil penyesuaian rekomendasi terlebih dahulu."
            )

        else:

            review_data = {
                "examination_id": examination_id,
                "case_id": hasil_reuse.get("case_id"),
                "patient_code": patient_code,
                "reference_patient_code": reference_patient_code,
                "svm_prediction": prediksi_svm,
                "confidence": confidence,
                "reference_diagnosis": diagnosis_kasus,
                "similarity": similarity,
                "decision": keputusan,
                "review_notes": catatan,
                "original_solution": solution,
                "revised_solution": rekomendasi_revisi,
                "reviewed_at": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            # Simpan hasil Revise ke database.
            result = save_review_result(review_data)

            if result.get("success"):

                st.session_state.hasil_revise = review_data
                st.session_state.hasil_rekomendasi = review_data

                st.success(
                    "Hasil peninjauan berhasil disimpan ke database."
                )

                st.info(
                    "Tahap Revise selesai. Silakan lanjutkan "
                    "ke halaman Basis Kasus untuk proses Retain."
                )

            else:

                st.error(
                    result.get(
                        "message",
                        "Gagal menyimpan hasil peninjauan."
                    )
                )

    # ==========================================
    # STATUS REVISE
    # ==========================================

    hasil_revise_terbaru = get_review_result_by_examination_id(
        examination_id
    )

    if isinstance(hasil_revise_terbaru, dict):

        st.success("Status Revise: Selesai")

    else:

        st.caption("Status Revise: Belum disimpan")