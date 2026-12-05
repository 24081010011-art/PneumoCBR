import sqlite3
import json
from pathlib import Path
from datetime import datetime


# ==========================================
# KONFIGURASI DATABASE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "pneumocbr.db"


def get_connection():
    """Membuat koneksi ke database SQLite."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==========================================
# INISIALISASI DATABASE
# ==========================================

def init_db():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection()
    cursor = connection.cursor()

    # Tabel pasien
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            registration_date TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabel pemeriksaan
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS examinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT NOT NULL,
            examination_date TEXT,
            clinical_data TEXT NOT NULL,
            prediction TEXT,
            confidence REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_code)
            REFERENCES patients(patient_code)
            ON DELETE CASCADE
        )
    """)

    # Tabel basis kasus CBR
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS case_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            examination_id INTEGER,
            clinical_data TEXT NOT NULL,
            diagnosis TEXT,
            solution TEXT,
            source TEXT DEFAULT 'Retain',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (examination_id)
            REFERENCES examinations(id)
            ON DELETE SET NULL
        )
    """)

    # Tabel riwayat
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT NOT NULL,
            examination_id INTEGER,
            activity TEXT,
            result TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_code)
            REFERENCES patients(patient_code)
            ON DELETE CASCADE,

            FOREIGN KEY (examination_id)
            REFERENCES examinations(id)
            ON DELETE SET NULL
        )
    """)

    # Tabel hasil peninjauan (Revise)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            examination_id INTEGER UNIQUE NOT NULL,
            patient_code TEXT NOT NULL,
            reference_patient_code TEXT,
            result_data TEXT NOT NULL,
            reviewed_at TEXT,

            FOREIGN KEY (examination_id)
            REFERENCES examinations(id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# DATA PASIEN
# ==========================================

def get_patients():

    connection = get_connection()

    cursor = connection.execute("""
        SELECT *
        FROM patients
        ORDER BY id DESC
    """)

    patients = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return patients


def save_patient(name, age, gender, registration_date, notes=""):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO patients (
            patient_code,
            name,
            age,
            gender,
            registration_date,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        generate_patient_code(connection),
        name,
        age,
        gender,
        str(registration_date),
        notes
    ))

    connection.commit()

    patient_code = cursor.execute(
        "SELECT patient_code FROM patients WHERE id = ?",
        (cursor.lastrowid,)
    ).fetchone()["patient_code"]

    connection.close()

    return patient_code


def generate_patient_code(connection):

    cursor = connection.execute("""
        SELECT id
        FROM patients
        ORDER BY id DESC
        LIMIT 1
    """)

    result = cursor.fetchone()

    next_number = result["id"] + 1 if result else 1

    return f"PSN-{next_number:04d}"


def delete_patient(patient_code):

    connection = get_connection()

    connection.execute("""
        DELETE FROM patients
        WHERE patient_code = ?
    """, (patient_code,))

    connection.commit()
    connection.close()


# ==========================================
# DATA PEMERIKSAAN
# ==========================================

def save_examination(
    patient_code,
    examination_date,
    clinical_data,
    prediction=None,
    confidence=None
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO examinations (
            patient_code,
            examination_date,
            clinical_data,
            prediction,
            confidence
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        patient_code,
        str(examination_date),
        json.dumps(clinical_data),
        prediction,
        confidence
    ))

    examination_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return examination_id


def get_examinations(patient_code=None):

    connection = get_connection()

    if patient_code:

        cursor = connection.execute("""
            SELECT *
            FROM examinations
            WHERE patient_code = ?
            ORDER BY id DESC
        """, (patient_code,))

    else:

        cursor = connection.execute("""
            SELECT *
            FROM examinations
            ORDER BY id DESC
        """)

    examinations = []

    for row in cursor.fetchall():

        item = dict(row)

        item["clinical_data"] = json.loads(
            item["clinical_data"]
        )

        examinations.append(item)

    connection.close()

    return examinations

# ==========================================
# HASIL REVISE
# ==========================================

def save_review_result(review_data):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        examination_id = review_data.get("examination_id")

        if not examination_id:
            return {
                "success": False,
                "message": "ID pemeriksaan tidak ditemukan."
            }

        cursor.execute("""
            INSERT INTO review_results (
                examination_id,
                patient_code,
                reference_patient_code,
                result_data,
                reviewed_at
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(examination_id)
            DO UPDATE SET
                patient_code = excluded.patient_code,
                reference_patient_code = excluded.reference_patient_code,
                result_data = excluded.result_data,
                reviewed_at = excluded.reviewed_at
        """, (
            examination_id,
            review_data.get("patient_code"),
            review_data.get("reference_patient_code"),
            json.dumps(review_data),
            review_data.get("reviewed_at")
        ))

        # Catat aktivitas Revise
        cursor.execute("""
            INSERT INTO history (
                patient_code,
                examination_id,
                activity,
                result
            )
            VALUES (?, ?, ?, ?)
        """, (
            review_data.get("patient_code"),
            examination_id,
            "Revise",
            "Hasil peninjauan berhasil disimpan."
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Hasil Revise berhasil disimpan."
        }

    except Exception as e:

        connection.rollback()

        return {
            "success": False,
            "message": f"Gagal menyimpan hasil Revise: {str(e)}"
        }

    finally:
        connection.close()


def get_review_result_by_examination_id(examination_id):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            SELECT result_data
            FROM review_results
            WHERE examination_id = ?
        """, (examination_id,))

        row = cursor.fetchone()

        if not row:
            return None

        return json.loads(row["result_data"])

    finally:
        connection.close()

# ==========================================
# BASIS KASUS - RETAIN
# ==========================================

def save_case_to_base(examination_id, diagnosis, solution=""):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Ambil data pemeriksaan
        examination = cursor.execute("""
            SELECT *
            FROM examinations
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if not examination:
            return {
                "success": False,
                "message": "Data pemeriksaan tidak ditemukan."
            }

        # Cek apakah pemeriksaan sudah pernah disimpan
        existing = cursor.execute("""
            SELECT id
            FROM case_base
            WHERE examination_id = ?
        """, (examination_id,)).fetchone()

        if existing:
            return {
                "success": False,
                "message": "Pemeriksaan ini sudah tersimpan dalam basis kasus."
            }

        # Simpan kasus baru
        cursor.execute("""
            INSERT INTO case_base (
                examination_id,
                clinical_data,
                diagnosis,
                solution,
                source
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            examination_id,
            examination["clinical_data"],
            diagnosis,
            solution,
            "Retain"
        ))

        case_id = cursor.lastrowid

        # Catat aktivitas pada tabel history
        cursor.execute("""
            INSERT INTO history (
                patient_code,
                examination_id,
                activity,
                result
            )
            VALUES (?, ?, ?, ?)
        """, (
            examination["patient_code"],
            examination_id,
            "Retain",
            f"Kasus baru disimpan dengan diagnosis: {diagnosis}"
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Kasus berhasil disimpan ke basis kasus.",
            "case_id": case_id
        }

    except Exception as e:
        connection.rollback()

        return {
            "success": False,
            "message": f"Gagal menyimpan kasus: {str(e)}"
        }

    finally:
        connection.close()


def get_case_base_records():

    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            cb.id,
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

    cases = []

    for row in cursor.fetchall():

        item = dict(row)

        item["clinical_data"] = json.loads(
            item["clinical_data"]
        )

        cases.append(item)

    connection.close()

    return cases

# ==========================================
# RIWAYAT AKTIVITAS
# ==========================================

def get_history_records():

    connection = get_connection()

    try:

        cursor = connection.execute("""
            SELECT
                id,
                patient_code,
                examination_id,
                activity,
                result,
                created_at
            FROM history
            ORDER BY id DESC
        """)

        histories = [
            dict(row)
            for row in cursor.fetchall()
        ]

        return histories

    finally:
        connection.close()