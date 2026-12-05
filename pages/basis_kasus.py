import streamlit as st
import pandas as pd

from database.db import (
    get_case_base_records,
    save_case_to_base,
    get_examinations
)


def show_basis_kasus():

    # ==========================================
    # HEADER
    # ==========================================

    st.markdown(
        '<div class="page-title">Basis Kasus</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Kelola kumpulan kasus pneumonia yang digunakan sebagai "
        "sumber pengetahuan dalam sistem Case-Based Reasoning."
    )

    st.divider()

    # ==========================================
    # AMBIL DATA BASIS KASUS
    # ==========================================

    cases = get_case_base_records()

    total_cases = len(cases)

    initial_cases = sum(
        1 for case in cases
        if case.get("source") != "Retain"
    )

    retained_cases = sum(
        1 for case in cases
        if case.get("source") == "Retain"
    )

    # ==========================================
    # STATISTIK
    # ==========================================

    st.subheader("Ringkasan Basis Kasus")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Basis Kasus", total_cases)

    with col2:
        st.metric("Kasus Dataset", initial_cases)

    with col3:
        st.metric("Kasus Retain", retained_cases)

    st.divider()

    # ==========================================
    # PROSES RETAIN
    # ==========================================

    st.subheader("Simpan Kasus Baru")

    st.write(
        "Simpan hasil pemeriksaan yang telah melalui tahap "
        "Revise ke dalam basis kasus agar dapat digunakan "
        "sebagai referensi pada pencarian berikutnya."
    )

    hasil_revise = st.session_state.get("hasil_revise")

    # ==========================================
    # VALIDASI HASIL REVISE
    # ==========================================

    if not isinstance(hasil_revise, dict):

        st.info(
            "Belum ada hasil Revise yang siap disimpan. "
            "Selesaikan peninjauan terlebih dahulu."
        )

    else:

        # Ambil ID pemeriksaan dari hasil Revise.
        examination_id = hasil_revise.get("examination_id")

        if not examination_id:

            st.warning(
                "ID pemeriksaan tidak ditemukan dalam hasil Revise. "
                "Silakan lakukan pemeriksaan dan peninjauan kembali."
            )

        else:

            # ==========================================
            # COCOKKAN DATA PEMERIKSAAN DENGAN DATABASE
            # ==========================================

            examinations = get_examinations()

            hasil_pemeriksaan = None

            for examination in examinations:

                if str(examination.get("id")) == str(examination_id):

                    hasil_pemeriksaan = examination
                    break

            if not hasil_pemeriksaan:

                st.error(
                    f"Data pemeriksaan dengan ID {examination_id} "
                    "tidak ditemukan di database."
                )

            else:

                # ==========================================
                # AMBIL INFORMASI KASUS
                # ==========================================

                patient_code = (
                    hasil_pemeriksaan.get("patient_code")
                    or hasil_revise.get("patient_code")
                    or "-"
                )

                diagnosis = hasil_revise.get(
                    "svm_prediction"
                ) or hasil_pemeriksaan.get("prediction") or ""

                solution = hasil_revise.get(
                    "revised_solution"
                ) or ""

                # ==========================================
                # TAMPILKAN INFORMASI
                # ==========================================

                col1, col2 = st.columns(2)

                with col1:

                    st.text_input(
                        "ID Pemeriksaan",
                        value=str(examination_id),
                        disabled=True
                    )

                    st.text_input(
                        "Kode Pasien",
                        value=str(patient_code),
                        disabled=True
                    )

                with col2:

                    st.text_input(
                        "Diagnosis Kasus",
                        value=str(diagnosis),
                        disabled=True
                    )

                    st.text_input(
                        "Keputusan Revise",
                        value=str(
                            hasil_revise.get("decision", "-")
                        ),
                        disabled=True
                    )

                st.text_area(
                    "Catatan atau Solusi Hasil Revise",
                    value=solution,
                    disabled=True
                )

                # ==========================================
                # SIMPAN KE BASIS KASUS
                # ==========================================

                if st.button(
                    "Simpan ke Basis Kasus",
                    type="primary",
                    width="stretch"
                ):

                    if not diagnosis:

                        st.error(
                            "Diagnosis tidak tersedia. "
                            "Kasus belum dapat disimpan."
                        )

                    else:

                        result = save_case_to_base(
                            examination_id=examination_id,
                            diagnosis=diagnosis,
                            solution=solution
                        )

                        if result.get("success"):

                            st.session_state["retain_success"] = True

                            # Simpan salinan hasil Revise agar tetap
                            # dapat ditampilkan pada halaman Hasil Rekomendasi.
                            st.session_state["hasil_rekomendasi"] = hasil_revise.copy()

                            st.success(result["message"])

                            st.rerun()

                        else:

                            st.warning(result.get("message"))

    # ==========================================
    # DAFTAR BASIS KASUS
    # ==========================================

    st.divider()

    st.subheader("Daftar Basis Kasus")

    st.write(
        "Berikut merupakan kumpulan kasus yang tersimpan "
        "dan dapat digunakan dalam proses Retrieve."
    )

    cases = get_case_base_records()

    if not cases:

        st.info("Belum terdapat kasus dalam basis kasus.")
        return

    # ==========================================
    # FILTER SUMBER KASUS
    # ==========================================

    pilihan_sumber = st.selectbox(
        "Filter Sumber Kasus",
        [
            "Semua Kasus",
            "Dataset Penelitian",
            "Retain"
        ]
    )

    filtered_cases = cases

    if pilihan_sumber == "Dataset Penelitian":

        filtered_cases = [
            case for case in cases
            if case.get("source") != "Retain"
        ]

    elif pilihan_sumber == "Retain":

        filtered_cases = [
            case for case in cases
            if case.get("source") == "Retain"
        ]

    # ==========================================
    # TABEL BASIS KASUS
    # ==========================================

    table_data = []

    for index, case in enumerate(filtered_cases, start=1):

        table_data.append({

            "No": index,

            "ID Kasus": case["id"],

            "Kode Pasien": (
                case.get("patient_code")
                or f"DATASET-{case['id']:04d}"
            ),

            "Diagnosis": case.get("diagnosis") or "-",

            "Sumber": (
                "Kasus Baru (Retain)"
                if case.get("source") == "Retain"
                else "Dataset Penelitian"
            ),

            "Tanggal": (
                case.get("examination_date")
                or case.get("created_at")
                or "-"
            )
        })

    df = pd.DataFrame(table_data)

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Menampilkan {len(filtered_cases)} "
        f"dari {len(cases)} kasus."
    )

    # ==========================================
    # DETAIL KASUS
    # ==========================================

    st.divider()

    st.subheader("Detail Kasus")

    case_options = {

        f"Kasus #{case['id']} - "
        f"{case.get('patient_code') or 'Dataset'} - "
        f"{case.get('diagnosis') or '-'}": case

        for case in filtered_cases
    }

    if case_options:

        selected_label = st.selectbox(
            "Pilih kasus untuk melihat detail",
            list(case_options.keys())
        )

        selected_case = case_options[selected_label]

        with st.expander("Lihat Detail Kondisi"):

            clinical_data = selected_case.get(
                "clinical_data", {}
            )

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
                "Sputum_color": "Warna Dahak"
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
                "Clear": "Bening",
                "Yellow": "Kuning",
                "Green": "Hijau",
                "Unknown": "Tidak diketahui"
            }

            detail_data = []

            for key, value in clinical_data.items():

                label = label_mapping.get(key, key)

                if value is None or str(value).lower() in [
                    "none", "null", "nan", ""
                ]:

                    value = "Tidak tersedia"

                else:

                    value = value_mapping.get(
                        str(value), value
                    )

                if key == "age" and value != "Tidak tersedia":
                    value = f"{value} tahun"

                elif key == "temperature" and value != "Tidak tersedia":
                    value = f"{value} °C"

                elif key == "oxygen_saturation" and value != "Tidak tersedia":
                    value = f"{value}%"

                detail_data.append({
                    "Parameter": label,
                    "Hasil": value
                })

            st.table(detail_data)

        st.markdown("**Catatan Kasus**")

        st.write(
            selected_case.get("solution")
            or "Belum terdapat catatan solusi pada kasus ini."
        )

    # ==========================================
    # NOTIFIKASI RETAIN
    # ==========================================

    if st.session_state.get("retain_success"):

        st.success(
            "Tahap Retain berhasil. Kasus baru telah "
            "ditambahkan ke dalam basis kasus."
        )

        if st.button("Tutup Notifikasi"):

            st.session_state["retain_success"] = False

            st.rerun()