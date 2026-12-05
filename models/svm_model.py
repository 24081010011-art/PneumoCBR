import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


# ==========================================
# KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "pneumonia_dataset.csv"
MODEL_PATH = BASE_DIR / "models" / "svm_model.joblib"

TARGET = "Diagnosis"

NUMERIC_FEATURES = [
    "Age",
    "Oxygen_saturation",
    "Temperature"
]

CATEGORICAL_FEATURES = [
    "Gender",
    "Cough",
    "Fever",
    "Shortness_of_breath",
    "Chest_pain",
    "Fatigue",
    "Confusion",
    "Crackles",
    "Sputum_color"
]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


# ==========================================
# 1. MEMUAT DATASET
# ==========================================

def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = FEATURES + [TARGET, "PatientID"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom dataset tidak ditemukan: {missing_columns}"
        )

    # Mengubah tanda '-' menjadi missing value
    df = df.replace("-", np.nan)

    # Memastikan kolom numerik benar-benar numerik
    for col in NUMERIC_FEATURES:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Menghapus data yang tidak memiliki target
    df = df.dropna(subset=[TARGET, "PatientID"])

    # Membersihkan label diagnosis
    df[TARGET] = df[TARGET].astype(str).str.strip()

    return df


# ==========================================
# 2. MEMBANGUN PREPROCESSING
# ==========================================

def build_preprocessor():

    # Preprocessing data numerik
    numeric_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        )
    ])

    # Preprocessing data kategorikal
    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="constant",
                fill_value="Unknown"
            )
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    preprocessor = ColumnTransformer([
        (
            "numeric",
            numeric_pipeline,
            NUMERIC_FEATURES
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        )
    ])

    return preprocessor


# ==========================================
# 3. MEMBANGUN MODEL SVM
# ==========================================

def build_model():

    preprocessor = build_preprocessor()

    svm = SVC(
        kernel="rbf",
        C=1,
        gamma=0.275366,
        probability=True,
        random_state=42
    )

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", svm)
    ])

    return model


# ==========================================
# 4. TRAINING DAN TESTING
# ==========================================

def train_model():

    df = load_dataset()

    X = df[FEATURES]
    y = df[TARGET]

    # Pembagian data berdasarkan PatientID.
    # Pasien dengan ID sama tidak boleh tersebar
    # ke training dan testing sekaligus.

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.30,
        random_state=42
    )

    train_index, test_index = next(
        splitter.split(
            X,
            y,
            groups=df["PatientID"]
        )
    )

    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]

    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]

    # Membuat model
    model = build_model()

    # Training
    model.fit(X_train, y_train)

    # Prediksi data testing
    y_pred = model.predict(X_test)

    # Evaluasi
    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    precision = precision_score(
        y_test,
        y_pred,
        pos_label="Yes",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        pos_label="Yes",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        pos_label="Yes",
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        y_pred,
        labels=["No", "Yes"]
    )

    report = classification_report(
        y_test,
        y_pred,
        output_dict=True,
        zero_division=0
    )

    # Informasi hasil training
    metrics = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "confusion_matrix": matrix.tolist(),
        "classification_report": report,
        "total_data": len(df),
        "training_data": len(X_train),
        "testing_data": len(X_test),
        "feature_count": model.named_steps[
            "preprocessor"
        ].transform(X_train).shape[1]
    }

    # Menyimpan model dan metrik
    joblib.dump(
        {
            "model": model,
            "metrics": metrics
        },
        MODEL_PATH
    )

    return model, metrics


# ==========================================
# 5. MEMUAT MODEL YANG SUDAH DILATIH
# ==========================================

def load_model():

    if not MODEL_PATH.exists():
        model, metrics = train_model()
        return model

    saved_data = joblib.load(MODEL_PATH)

    return saved_data["model"]


# ==========================================
# 6. PREDIKSI PASIEN BARU
# ==========================================

def predict_patient(patient_data, model=None):

    if model is None:
        model = load_model()

    # Pemetaan nama input dengan kolom dataset
    field_mapping = {
        "age": "Age",
        "gender": "Gender",
        "temperature": "Temperature",
        "oxygen_saturation": "Oxygen_saturation",
        "Cough": "Cough",
        "Fever": "Fever",
        "Shortness_of_breath": "Shortness_of_breath",
        "Chest_pain": "Chest_pain",
        "Fatigue": "Fatigue",
        "Confusion": "Confusion",
        "Crackles": "Crackles",
        "Sputum_color": "Sputum_color"
    }

    mapped_data = {}

    for key, value in patient_data.items():

        column = field_mapping.get(key, key)

        if column in FEATURES:
            mapped_data[column] = value

    # Menyesuaikan jenis kelamin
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

    if "Gender" in mapped_data:

        gender = str(mapped_data["Gender"]).strip()

        mapped_data["Gender"] = gender_mapping.get(
            gender,
            gender
        )

    # Membuat DataFrame input
    input_data = pd.DataFrame(
        [mapped_data]
    ).reindex(columns=FEATURES)

    # Mengubah tanda '-' menjadi missing value
    input_data = input_data.replace("-", np.nan)

    # Prediksi diagnosis
    prediction = model.predict(input_data)[0]

    # Mengambil probabilitas prediksi
    probabilities = model.predict_proba(input_data)[0]

    classes = model.classes_

    probability_dict = {
        label: float(prob)
        for label, prob in zip(classes, probabilities)
    }

    confidence = max(probabilities) * 100

    return {
        "prediction": prediction,
        "confidence": confidence,
        "probabilities": probability_dict
    }


# ==========================================
# 7. MENGAMBIL HASIL EVALUASI MODEL
# ==========================================

def get_model_metrics():

    if not MODEL_PATH.exists():
        _, metrics = train_model()
        return metrics

    saved_data = joblib.load(MODEL_PATH)

    return saved_data["metrics"]