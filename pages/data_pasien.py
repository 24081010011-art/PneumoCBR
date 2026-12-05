import streamlit as st
import pandas as pd
from datetime import date

from database.db import (
    get_patients,
    save_patient,
    delete_patient
)


def show_data_pasien():

    # =====================================
    # HEADER HALAMAN
    # =====================================

    st.markdown(
        '<div class="page-title">Data Pasien</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-description">'
        'Kelola identitas pasien sebelum melakukan pemeriksaan pneumonia.'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================
    # AMBIL DATA DARI DATABASE
    # =====================================

    data_database = get_patients()

    # Mempertahankan format data lama agar
    # halaman Pemeriksaan tetap kompatibel.

    patients = []

    for p in data_database:

        pasien = {
            "ID Pasien": p["patient_code"],
            "Nama / Inisial": p["name"],
            "Usia": p["age"],
            "Jenis Kelamin": p["gender"],
            "Tanggal Pendaftaran": p["registration_date"],
            "Catatan": p["notes"] or ""
        }

        patients.append(pasien)

    # Sinkronisasi dengan session state
    # untuk kompatibilitas halaman Pemeriksaan.

    st.session_state.patients = patients

    total_pasien = len(patients)

    laki_laki = sum(
        p["Jenis Kelamin"] == "Laki-laki"
        for p in patients
    )

    perempuan = sum(
        p["Jenis Kelamin"] == "Perempuan"
        for p in patients
    )

    # =====================================
    # STATISTIK PASIEN
    # =====================================

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">TOTAL PASIEN</div>
            <div class="stat-value">{total_pasien}</div>
            <div class="stat-note">Seluruh pasien terdaftar</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">LAKI-LAKI</div>
            <div class="stat-value">{laki_laki}</div>
            <div class="stat-note">Pasien laki-laki</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">PEREMPUAN</div>
            <div class="stat-value">{perempuan}</div>
            <div class="stat-note">Pasien perempuan</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # =====================================
    # NOTIFIKASI
    # =====================================

    if "patient_message" not in st.session_state:
        st.session_state.patient_message = None

    if st.session_state.patient_message:

        message_type, message_text = st.session_state.patient_message

        if message_type == "success":
            st.success(message_text)

        elif message_type == "error":
            st.error(message_text)

        st.session_state.patient_message = None

    # =====================================
    # FORM TAMBAH PASIEN
    # =====================================

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">Tambah Pasien</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Masukkan identitas pasien untuk didaftarkan ke dalam sistem."
        )

        with st.form("form_tambah_pasien", clear_on_submit=True):

            col1, col2 = st.columns(2)

            with col1:

                nama = st.text_input(
                    "Nama / Inisial Pasien",
                    placeholder="Contoh: Pasien A"
                )

                usia = st.number_input(
                    "Usia (tahun)",
                    min_value=1,
                    max_value=120,
                    value=20,
                    step=1
                )

            with col2:

                jenis_kelamin = st.selectbox(
                    "Jenis Kelamin",
                    ["Pilih jenis kelamin", "Laki-laki", "Perempuan"]
                )

                tanggal_pemeriksaan = st.date_input(
                    "Tanggal Pendaftaran",
                    value=date.today(),
                    max_value=date.today()
                )

            catatan = st.text_area(
                "Catatan Tambahan",
                placeholder="Tambahkan catatan jika diperlukan...",
                height=90
            )

            submitted = st.form_submit_button(
                "Simpan Data Pasien",
                type="primary",
                use_container_width=True
            )

            if submitted:

                if not nama.strip():

                    st.session_state.patient_message = (
                        "error",
                        "Nama atau inisial pasien wajib diisi."
                    )

                    st.rerun()

                elif jenis_kelamin == "Pilih jenis kelamin":

                    st.session_state.patient_message = (
                        "error",
                        "Silakan pilih jenis kelamin pasien."
                    )

                    st.rerun()

                else:

                    try:

                        patient_id = save_patient(
                            name=nama.strip(),
                            age=int(usia),
                            gender=jenis_kelamin,
                            registration_date=tanggal_pemeriksaan,
                            notes=catatan.strip()
                        )

                        st.session_state.patient_message = (
                            "success",
                            f"Data pasien {patient_id} berhasil disimpan ke database."
                        )

                    except Exception as e:

                        st.session_state.patient_message = (
                            "error",
                            f"Gagal menyimpan data pasien: {e}"
                        )

                    st.rerun()

    st.write("")

    # =====================================
    # DAFTAR PASIEN
    # =====================================

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">Daftar Pasien</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Cari dan lihat data pasien yang telah terdaftar."
        )

        keyword = st.text_input(
            "Pencarian Pasien",
            placeholder="Cari berdasarkan nama atau ID pasien...",
            key="search_pasien"
        )

        daftar_pasien = patients.copy()

        if keyword.strip():

            term = keyword.lower().strip()

            daftar_pasien = [
                p for p in daftar_pasien
                if term in p["ID Pasien"].lower()
                or term in p["Nama / Inisial"].lower()
            ]

        if daftar_pasien:

            tabel = [
                {
                    "ID Pasien": p["ID Pasien"],
                    "Nama / Inisial": p["Nama / Inisial"],
                    "Usia": p["Usia"],
                    "Jenis Kelamin": p["Jenis Kelamin"],
                    "Tanggal Pendaftaran": p["Tanggal Pendaftaran"]
                }
                for p in daftar_pasien
            ]

            st.dataframe(
                pd.DataFrame(tabel),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Menampilkan {len(daftar_pasien)} dari "
                f"{total_pasien} pasien."
            )

        else:

            if keyword.strip():

                st.info(
                    "Data pasien yang dicari tidak ditemukan."
                )

            else:

                st.info(
                    "Belum ada data pasien. Silakan tambahkan pasien "
                    "melalui formulir di atas."
                )

    st.write("")

    # =====================================
    # KELOLA DATA PASIEN
    # =====================================

    if patients:

        with st.expander("Kelola Data Pasien"):

            st.caption(
                "Pilih pasien yang ingin dihapus dari database."
            )

            for pasien in patients:

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(
                        f"**{pasien['ID Pasien']} — "
                        f"{pasien['Nama / Inisial']}**"
                    )

                    st.caption(
                        f"Usia {pasien['Usia']} tahun | "
                        f"{pasien['Jenis Kelamin']}"
                    )

                with col2:

                    if st.button(
                        "Hapus",
                        key=f"hapus_{pasien['ID Pasien']}"
                    ):

                        try:

                            delete_patient(pasien["ID Pasien"])

                            st.session_state.patient_message = (
                                "success",
                                f"Data {pasien['ID Pasien']} berhasil dihapus."
                            )

                        except Exception as e:

                            st.session_state.patient_message = (
                                "error",
                                f"Gagal menghapus data: {e}"
                            )

                        st.rerun()

    # =====================================
    # INFORMASI PRIVASI
    # =====================================

    st.markdown(
        """
        <div class="notice">
            <b>Informasi Privasi</b><br>
            Gunakan inisial atau kode pasien untuk demonstrasi penelitian.
            Data pasien disimpan menggunakan database SQLite sehingga
            tetap tersedia setelah aplikasi ditutup.
        </div>
        """,
        unsafe_allow_html=True
    )