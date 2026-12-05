# PneumoCBR
### Sistem Prediksi Pneumonia Menggunakan Support Vector Machine dan Case-Based Reasoning

**PneumoCBR** merupakan aplikasi berbasis web yang dikembangkan untuk melakukan prediksi pneumonia menggunakan algoritma **Support Vector Machine (SVM)** serta menerapkan metode **Case-Based Reasoning (CBR)** melalui empat tahapan utama, yaitu Retrieve, Reuse, Revise, dan Retain (4R).

Aplikasi ini menggabungkan kemampuan klasifikasi machine learning dengan pendekatan penalaran berbasis kasus untuk menemukan kasus terdahulu yang memiliki karakteristik klinis serupa dengan data pemeriksaan baru.

---

## Gambaran Umum

PneumoCBR mengintegrasikan algoritma SVM dan metode CBR dalam satu aplikasi.

- **SVM** digunakan untuk mengklasifikasikan data pemeriksaan pasien ke dalam kategori Pneumonia atau Tidak Pneumonia.
- **CBR** digunakan untuk mencari kasus terdahulu yang memiliki kemiripan karakteristik klinis.
- **Retain** memungkinkan kasus yang telah ditinjau disimpan sebagai pengetahuan baru dalam basis kasus.

Project ini dikembangkan untuk keperluan akademik dan penelitian.

## Fitur Aplikasi

| Fitur | Deskripsi |
|---|---|
| Dashboard | Menampilkan ringkasan informasi aplikasi dan dataset. |
| Data Pasien | Mengelola informasi data pasien. |
| Pemeriksaan | Memasukkan data pemeriksaan dan menghasilkan prediksi menggunakan SVM. |
| Kasus Serupa | Mencari kasus terdahulu yang memiliki karakteristik serupa. |
| Reuse | Menggunakan kasus yang ditemukan sebagai referensi. |
| Tinjau Hasil | Meninjau dan menyesuaikan informasi dari kasus referensi. |
| Basis Kasus | Menyimpan kasus yang telah ditinjau sebagai pengetahuan baru. |
| Hasil Rekomendasi | Menampilkan hasil dari proses CBR. |
| Riwayat | Menampilkan catatan aktivitas proses dalam aplikasi. |

## Metode Case-Based Reasoning (4R)

PneumoCBR menerapkan empat tahapan utama dalam metode Case-Based Reasoning:

### 1. Retrieve
Mencari kasus terdahulu di dalam basis kasus berdasarkan kemiripan karakteristik klinis dengan data pemeriksaan baru.

### 2. Reuse
Menggunakan kasus terdahulu yang memiliki tingkat kemiripan paling tinggi sebagai referensi untuk pemeriksaan baru.

### 3. Revise
Melakukan peninjauan terhadap hasil referensi. Pengguna dapat menerima informasi kasus referensi atau melakukan penyesuaian.

### 4. Retain
Menyimpan kasus yang telah ditinjau ke dalam basis kasus agar dapat digunakan sebagai referensi pada proses pencarian kasus berikutnya.

## Algoritma Support Vector Machine (SVM)

Algoritma Support Vector Machine digunakan untuk melakukan klasifikasi terhadap data pemeriksaan pasien.

Model yang digunakan adalah SVM dengan kernel Radial Basis Function (RBF).

**Konfigurasi Model:**

| Parameter | Nilai |
|---|---|
| Algoritma | Support Vector Machine |
| Kernel | RBF |
| C | 1 |
| Gamma | 0.275366 |
| Probability | True |
| Pembagian Data | 70% Training dan 30% Testing |
| Random State | 42 |

Pembagian data dilakukan menggunakan GroupShuffleSplit berdasarkan PatientID untuk menghindari data dari pasien yang sama masuk ke data training dan testing.

### Hasil Evaluasi Model

Berdasarkan pengujian pada data testing, diperoleh hasil sebagai berikut:

| Metrik Evaluasi | Hasil |
|---|---:|
| Accuracy | 95,79% |
| Precision | 96,64% |
| Recall | 95,83% |
| F1-Score | 96,23% |

Hasil tersebut menggambarkan performa model pada pembagian dataset yang digunakan dan bukan merupakan bukti efektivitas klinis.

## Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama. |
| Streamlit | Pengembangan antarmuka aplikasi web. |
| Scikit-learn | Implementasi algoritma machine learning. |
| Pandas | Pengolahan data. |
| NumPy | Komputasi numerik. |
| Matplotlib | Visualisasi data. |
| SQLite | Pengelolaan basis data. |
| Joblib | Penyimpanan model machine learning. |

## Struktur Project

```text
PneumoCBR/
│
├── app.py
├── app2.py
├── requirements.txt
├── initialize_cbr.py
├── test_cbr.py
│
├── components/
│   └── styles.py
│
├── data/
│   └── pneumonia_dataset.csv
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── models/
│   ├── __init__.py
│   ├── svm_model.py
│   ├── svm_model.joblib
│   └── cbr_engine.py
│
└── pages/
    ├── __init__.py
    ├── basis_kasus.py
    ├── data_pasien.py
    ├── hasil_rekomendasi.py
    ├── kasus_serupa.py
    ├── pemeriksaan.py
    ├── riwayat.py
    └── tinjau_hasil.py
```

## Instalasi dan Menjalankan Aplikasi

### 1. Clone Repository

```bash
git clone https://github.com/24081010011-art/PneumoCBR.git
```

### 2. Masuk ke Direktori Project

```bash
cd PneumoCBR
```

### 3. Membuat Virtual Environment

```bash
python -m venv .venv
```

### 4. Mengaktifkan Virtual Environment

Untuk Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Menginstal Dependencies

```bash
pip install -r requirements.txt
```

### 6. Menjalankan Aplikasi

```bash
python -m streamlit run app.py
```

Aplikasi dapat diakses melalui browser pada alamat:

```text
http://localhost:8501
```

## Dataset

Aplikasi ini menggunakan dataset pneumonia yang berisi atribut klinis dan label diagnosis Pneumonia atau Tidak Pneumonia.

Dataset digunakan untuk:

- Melatih model klasifikasi SVM.
- Mengevaluasi performa model.
- Membentuk basis kasus awal untuk proses Case-Based Reasoning.

## Disclaimer

PneumoCBR merupakan prototype aplikasi yang dikembangkan untuk keperluan akademik dan penelitian.

Aplikasi ini **bukan alat diagnosis medis** dan tidak ditujukan untuk pengambilan keputusan klinis maupun rekomendasi pengobatan. Seluruh hasil prediksi dan kasus referensi hanya digunakan sebagai informasi berdasarkan dataset dan model yang tersedia.

---

## Informasi Project

| Keterangan | Detail |
|---|---|
| Nama Project | PneumoCBR |
| Bidang | Machine Learning dan Artificial Intelligence |
| Algoritma | Support Vector Machine (SVM) |
| Metode | Case-Based Reasoning (CBR) |
| Tahapan CBR | Retrieve, Reuse, Revise, Retain |
| Platform | Aplikasi Berbasis Web |
| Bahasa Pemrograman | Python |
