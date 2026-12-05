import json
import math
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit

from database.db import get_connection
from models.svm_model import (
    load_dataset,
    FEATURES,
    TARGET,
    train_model
)


# ==========================================
# 1. KONFIGURASI FITUR CBR
# ==========================================

NUMERIC_FEATURES = {
    "age": 100,
    "temperature": 15,
    "oxygen_saturation": 50
}

CATEGORICAL_FEATURES = [
    "gender",
    "Cough",
    "Fever",
    "Shortness_of_breath",
    "Chest_pain",
    "Fatigue",
    "Confusion",
    "Crackles",
    "Sputum_color"
]

UNKNOWN_VALUES = [
    None,
    "",
    "unknown",
    "none",
    "nan"
]

INITIAL_SOURCE = "Initial Dataset - Training 70%"


# ==========================================
# 2. VALIDASI NILAI
# ==========================================

def is_valid_value(value):

    if value is None:
        return False

    if isinstance(value, str):

        if value.strip().lower() in UNKNOWN_VALUES:
            return False

    try:

        if pd.isna(value):
            return False

    except (TypeError, ValueError):
        return False

    return True


# ==========================================
# 3. NORMALISASI DATA KASUS
# ==========================================

def normalize_clinical_data(row):

    clinical_data = {
        "age": row["Age"],
        "gender": row["Gender"],
        "temperature": row["Temperature"],
        "oxygen_saturation": row["Oxygen_saturation"],
        "Cough": row["Cough"],
        "Fever": row["Fever"],
        "Shortness_of_breath": row["Shortness_of_breath"],
        "Chest_pain": row["Chest_pain"],
        "Fatigue": row["Fatigue"],
        "Confusion": row["Confusion"],
        "Crackles": row["Crackles"],
        "Sputum_color": row["Sputum_color"]
    }

    gender_mapping = {
        "L": "M",
        "P": "F",
        "Laki-laki": "M",
        "Perempuan": "F",
        "Male": "M",
        "Female": "F",
        "Pria": "M",
        "Wanita": "F"
    }

    gender = str(clinical_data["gender"]).strip()

    clinical_data["gender"] = gender_mapping.get(
        gender,
        gender
    )

    # Mengubah nilai numpy/pandas menjadi tipe Python
    for key, value in clinical_data.items():

        if not is_valid_value(value):
            clinical_data[key] = None

        elif hasattr(value, "item"):
            clinical_data[key] = value.item()

    return clinical_data


# ==========================================
# 4. KEMIRIPAN FITUR NUMERIK
# ==========================================

def numeric_similarity(value1, value2, scale):

    if not is_valid_value(value1) or not is_valid_value(value2):
        return None

    try:

        value1 = float(value1)
        value2 = float(value2)

        if not math.isfinite(value1) or not math.isfinite(value2):
            return None

        similarity = 1 - (abs(value1 - value2) / scale)

        return max(0, min(1, similarity))

    except (TypeError, ValueError):

        return None


# ==========================================
# 5. KEMIRIPAN FITUR KATEGORIKAL
# ==========================================

def categorical_similarity(value1, value2):

    if not is_valid_value(value1) or not is_valid_value(value2):
        return None

    value1 = str(value1).strip().lower()
    value2 = str(value2).strip().lower()

    return 1 if value1 == value2 else 0


# ==========================================
# 6. TOTAL KEMIRIPAN KASUS
# ==========================================

def calculate_similarity(new_case, old_case):

    similarities = []

    for feature, scale in NUMERIC_FEATURES.items():

        similarity = numeric_similarity(
            new_case.get(feature),
            old_case.get(feature),
            scale
        )

        if similarity is not None:
            similarities.append(similarity)

    for feature in CATEGORICAL_FEATURES:

        similarity = categorical_similarity(
            new_case.get(feature),
            old_case.get(feature)
        )

        if similarity is not None:
            similarities.append(similarity)

    if not similarities:
        return 0

    total_similarity = sum(similarities) / len(similarities)

    return total_similarity * 100


# ==========================================
# 7. MEMBUAT INITIAL CASE BASE
# ==========================================

def initialize_case_base():

    # Memastikan model telah tersedia.
    # Pembagian dataset mengikuti konfigurasi SVM.
    df = load_dataset()

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.30,
        random_state=42
    )

    train_index, test_index = next(
        splitter.split(
            df[FEATURES],
            df[TARGET],
            groups=df["PatientID"]
        )
    )

    training_data = df.iloc[train_index]

    connection = get_connection()

    try:

        # Hapus data initial case base sebelumnya
        # agar proses inisialisasi tidak menggandakan kasus.
        connection.execute("""
            DELETE FROM case_base
            WHERE source = ?
        """, (INITIAL_SOURCE,))

        inserted = 0

        for _, row in training_data.iterrows():

            clinical_data = normalize_clinical_data(row)

            diagnosis = str(row[TARGET]).strip()

            connection.execute("""
                INSERT INTO case_base (
                    examination_id,
                    clinical_data,
                    diagnosis,
                    solution,
                    source
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                None,
                json.dumps(clinical_data),
                diagnosis,
                None,
                INITIAL_SOURCE
            ))

            inserted += 1

        connection.commit()

        return {
            "total_dataset": len(df),
            "total_training": len(training_data),
            "total_testing": len(test_index),
            "inserted": inserted
        }

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# 8. MENGAMBIL BASIS KASUS
# ==========================================

def get_case_base():

    connection = get_connection()

    try:

        cursor = connection.execute("""
            SELECT
                cb.id AS case_id,
                cb.examination_id,
                cb.clinical_data,
                cb.diagnosis,
                cb.solution,
                cb.source,
                cb.created_at,
                e.patient_code,
                e.examination_date

            FROM case_base cb

            LEFT JOIN examinations e
            ON cb.examination_id = e.id

            ORDER BY cb.id DESC
        """)

        rows = cursor.fetchall()

        cases = []

        for row in rows:

            item = dict(row)

            try:

                item["clinical_data"] = json.loads(
                    item["clinical_data"]
                )

            except (TypeError, json.JSONDecodeError):

                item["clinical_data"] = {}

            # Kasus dari dataset tidak memiliki patient_code.
            if not item["patient_code"]:

                item["patient_code"] = (
                    f"DATASET-{item['case_id']:04d}"
                )

            # Menggunakan tanggal pembuatan sebagai informasi
            # waktu jika tidak berasal dari pemeriksaan aplikasi.
            if not item["examination_date"]:

                item["examination_date"] = item["created_at"]

            cases.append(item)

        return cases

    finally:

        connection.close()


# ==========================================
# 9. RETRIEVE KASUS SERUPA
# ==========================================

def retrieve_similar_cases(new_case, top_k=5):

    case_base = get_case_base()

    results = []

    for case in case_base:

        old_case = case["clinical_data"]

        similarity = calculate_similarity(
            new_case,
            old_case
        )

        results.append({

            "case_id": case["case_id"],

            "examination_id": case["examination_id"],

            "patient_code": case["patient_code"],

            "examination_date": case["examination_date"],

            "diagnosis": case["diagnosis"],

            "solution": case["solution"],

            "clinical_data": old_case,

            "similarity": similarity,

            "source": case["source"]

        })

    results.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return results[:max(0, top_k)]