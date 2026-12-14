
# DASHBOARD DATA MINING

Dashboard Data Mining berbasis Python dan Streamlit untuk membantu proses analisis data secara end-to-end.

## Fitur Utama

1. Data Understanding & Validation
2. Data Preprocessing
3. Exploratory Data Analysis (EDA)
4. Feature Selection
5. Dimensionality Reduction (PCA)
6. Supervised Learning
7. Unsupervised Learning
8. Model Evaluation
9. Prediction & Export

## Teknologi

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Matplotlib
- Seaborn

## Instalasi

Buat virtual environment:

```bash
python -m venv venv
```

Aktifkan virtual environment di Windows:

```bash
venv\Scripts\activate
```

Instal library:

```bash
pip install -r requirements.txt
```

## Menjalankan Dashboard

Jalankan perintah:

```bash
streamlit run app.py
```

Dashboard akan terbuka melalui browser.

## Format Dataset

Dashboard mendukung:
- CSV (.csv)
- Excel (.xlsx)

Pengguna dapat mengunggah dataset sendiri melalui aplikasi.

## Struktur Proyek

```text
DASHBOARD_DATA_MINING/
├── app.py
├── requirements.txt
├── README.md
├── modules/
├── saved_models/
├── sample_data/
└── assets/
```

## Catatan

Seluruh hasil analisis mengikuti dataset yang diunggah pengguna. Dataset demo digunakan untuk keperluan pengujian fitur.
