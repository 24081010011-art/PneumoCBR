import streamlit as st
import pandas as pd

from database.db import get_history_records


def show_riwayat():

    # ==========================================
    # HEADER
    # ==========================================

    st.markdown(
        '<div class="page-title">Riwayat Aktivitas</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Catatan seluruh aktivitas pemeriksaan dan proses "
        "Case-Based Reasoning (CBR) yang dilakukan dalam sistem."
    )

    st.divider()

    # ==========================================
    # AMBIL DATA RIWAYAT
    # ==========================================

    try:
        histories = get_history_records()

    except Exception as error:

        st.error(f"Gagal mengambil data riwayat: {error}")
        return

    # ==========================================
    # STATISTIK AKTIVITAS
    # ==========================================

    total = len(histories)

    retrieve_count = sum(
        1 for item in histories
        if item.get("activity") == "Retrieve"
    )

    reuse_count = sum(
        1 for item in histories
        if item.get("activity") == "Reuse"
    )

    revise_count = sum(
        1 for item in histories
        if item.get("activity") == "Revise"
    )

    retain_count = sum(
        1 for item in histories
        if item.get("activity") == "Retain"
    )

    st.subheader("Ringkasan Aktivitas")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Aktivitas", total)

    with col2:
        st.metric("Retrieve", retrieve_count)

    with col3:
        st.metric("Reuse", reuse_count)

    with col4:
        st.metric("Revise", revise_count)

    with col5:
        st.metric("Retain", retain_count)

    st.divider()

    # ==========================================
    # FILTER RIWAYAT
    # ==========================================

    st.subheader("Daftar Riwayat")

    col1, col2 = st.columns(2)

    with col1:

        pilihan_aktivitas = st.selectbox(
            "Filter Aktivitas",
            [
                "Semua Aktivitas",
                "Retrieve",
                "Reuse",
                "Revise",
                "Retain"
            ]
        )

    with col2:

        pilihan_pasien = st.text_input(
            "Cari Kode Pasien",
            placeholder="Contoh: PSN-0001"
        )

    filtered_histories = histories

    if pilihan_aktivitas != "Semua Aktivitas":

        filtered_histories = [
            item for item in filtered_histories
            if item.get("activity") == pilihan_aktivitas
        ]

    if pilihan_pasien.strip():

        filtered_histories = [
            item for item in filtered_histories
            if pilihan_pasien.strip().lower()
            in str(item.get("patient_code", "")).lower()
        ]

    # ==========================================
    # TABEL RIWAYAT
    # ==========================================

    if not filtered_histories:

        st.info(
            "Belum terdapat aktivitas yang sesuai dengan filter."
        )

    else:

        table_data = []

        for index, item in enumerate(filtered_histories, start=1):

            table_data.append({

                "No": index,

                "Tanggal": item.get("created_at") or "-",

                "Kode Pasien": item.get("patient_code") or "-",

                "ID Pemeriksaan": (
                    f"#{item['examination_id']}"
                    if item.get("examination_id")
                    else "-"
                ),

                "Aktivitas": item.get("activity") or "-",

                "Keterangan": item.get("result") or "-"
            })

        df = pd.DataFrame(table_data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Menampilkan {len(filtered_histories)} "
            f"dari {total} aktivitas."
        )

    # ==========================================
    # DETAIL RIWAYAT
    # ==========================================

    st.divider()

    st.subheader("Detail Aktivitas")

    if filtered_histories:

        options = {
            (
                f"{item.get('activity')} - "
                f"{item.get('patient_code')} - "
                f"{item.get('created_at')}"
            ): item

            for item in filtered_histories
        }

        selected_label = st.selectbox(
            "Pilih aktivitas",
            list(options.keys())
        )

        selected = options[selected_label]

        with st.container(border=True):

            st.markdown(
                f"**Aktivitas: {selected.get('activity', '-')}**"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    f"Kode Pasien: {selected.get('patient_code', '-')}"
                )

                st.write(
                    f"ID Pemeriksaan: "
                    f"{selected.get('examination_id') or '-'}"
                )

            with col2:

                st.write(
                    f"Tanggal: {selected.get('created_at', '-')}"
                )

            st.markdown("**Keterangan Aktivitas**")

            st.write(
                selected.get("result")
                or "Tidak ada keterangan."
            )

    # ==========================================
    # INFORMASI
    # ==========================================

    st.divider()

    st.caption(
        "Riwayat aktivitas digunakan untuk mendokumentasikan "
        "proses analisis dan pengelolaan kasus dalam sistem PneumoCBR."
    )