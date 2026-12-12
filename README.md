
# CancelInsight – Data Warehouse dan Dashboard Business Intelligence

Proyek UAS Kecerdasan Bisnis, Program Studi Teknologi Informasi, Universitas Lambung Mangkurat.

**Judul:** Implementasi Data Warehouse dan Dashboard Business Intelligence untuk Analisis Pembatalan Order pada Toko Shopee.

**Nama:** Adinda Lestari  
**NIM:** 2410817120015

## 1. Deskripsi Proyek

CancelInsight merupakan sistem Business Intelligence untuk menganalisis pola pembatalan pesanan pada toko e-commerce. Sistem mengintegrasikan proses ETL, Data Warehouse PostgreSQL, Data Mart, dan dashboard interaktif menggunakan Streamlit.

Dataset yang digunakan adalah *Indonesia E-Commerce Sales & Shipping 2023–2025* dari Kaggle sebagai representasi data transaksi toko Shopee.

Dataset mencakup 20.848 pesanan dari Desember 2023 sampai November 2025.

## 2. Teknologi yang Digunakan

- Python
- PostgreSQL 16
- Docker dan Docker Compose
- SQL
- Pandas
- SQLAlchemy
- Streamlit
- PowerShell
- Git dan GitHub

## 3. Struktur Repository

```text
cancel-dwh/
├── dashboard/          # Source code dashboard Streamlit
├── data/
│   ├── raw/            # Dataset sumber
│   └── processed/      # Hasil preprocessing
├── etl/                # Extract, Transform, Load, validasi
├── sql/                # Schema, tabel, role, dan Data Mart
├── tests/              # Pengujian
├── logs/               # Direktori log
├── docs/               # Dokumentasi scheduling dan backup
├── scripts/            # Skrip pipeline otomatis
├── .env.example        # Contoh konfigurasi
├── docker-compose.yml  # Konfigurasi PostgreSQL
├── requirements.txt    # Dependencies Python
└── README.md
```

## 4. Arsitektur Database

Database menggunakan PostgreSQL dengan lima schema:

| Schema | Fungsi |
|---|---|
| `stg` | Menampung data hasil ekstraksi |
| `ref` | Menyimpan data referensi |
| `dw` | Menyimpan tabel dimensi dan fakta |
| `mart` | Menyediakan view untuk dashboard |
| `etl` | Menyimpan batch, log, dan data reject |

Data Warehouse menggunakan Galaxy Schema dengan:
- 9 tabel dimensi.
- 3 tabel fakta.
- 13 view Data Mart.

Tabel fakta:
- `dw.fact_order`
- `dw.fact_order_category`
- `dw.fact_daily_cancel_snapshot`

## 5. Persiapan Environment

Pastikan perangkat telah memiliki:
- Python
- Docker Desktop
- Git

Clone repository:

```bash
git clone https://github.com/USERNAME/cancel-dwh.git
cd cancel-dwh
```

Buat virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Pasang dependencies:

```powershell
pip install -r requirements.txt
```

## 6. Konfigurasi Database

Salin file konfigurasi:

```powershell
Copy-Item .env.example .env
```

Isi password sesuai kebutuhan pada file `.env`.

Jalankan PostgreSQL:

```powershell
docker compose up -d
```

Periksa container:

```powershell
docker compose ps
```

Pastikan container PostgreSQL dalam keadaan sehat.

## 7. Menjalankan ETL

Jalankan proses ETL:

```powershell
python -m etl.run_etl --triggered-by manual
```

Proses ETL meliputi:

1. Extract data CSV ke staging.
2. Transformasi dan pemeriksaan kualitas data.
3. Load data ke Data Warehouse.
4. Pencatatan hasil proses ETL.

## 8. Menjalankan Validasi

Jalankan:

```powershell
python -m etl.validate
```

Validasi dilakukan untuk memeriksa konsistensi data pada staging, Data Warehouse, dan Data Mart.

Hasil pengujian terakhir menunjukkan 30 dari 30 pemeriksaan berhasil.

## 9. Menjalankan Dashboard

Jalankan:

```powershell
streamlit run dashboard/app.py
```

Dashboard dapat diakses melalui:

http://localhost:8501

Dashboard menggunakan view pada schema `mart` sebagai sumber data analitik.

## 10. Scheduling

Pipeline harian dijadwalkan menggunakan Windows Task Scheduler pada pukul 01.00 WITA.

Tahapan proses:
1. Menjalankan ETL.
2. Menjalankan validasi.
3. Membuat backup database apabila kedua tahap sebelumnya berhasil.

Dokumentasi tersedia pada:

`docs/SCHEDULING.md`

## 11. Backup dan Restore

Database menggunakan `pg_dump` dengan format custom untuk membuat backup.

Retensi backup diterapkan selama tujuh hari. Pengujian restore dilakukan pada database terpisah.

Dokumentasi tersedia pada:

`docs/BACKUP_RESTORE.md`

## 12. Error Handling dan Logging

Sistem mencatat proses ETL melalui tabel:
- `etl.etl_batch`
- `etl.etl_log`
- `etl.etl_reject`

Kondisi data reject yang melebihi toleransi 5% menyebabkan proses dihentikan dengan status `HALTED`. Kesalahan eksekusi dicatat dengan status `FAILED`.

## 13. Data Quality dan Pengujian

Pengujian implementasi meliputi:
- Validasi data.
- Idempotensi ETL.
- Error handling.
- Role-Based Access Control (RBAC).
- Backup dan restore.
- Evaluasi usability menggunakan System Usability Scale (SUS).

## 14. Keamanan Konfigurasi

File `.env` berisi kredensial database dan tidak boleh diunggah ke repository publik.

Gunakan `.env.example` sebagai contoh konfigurasi.

Jangan mengunggah password, credential, atau file backup database ke GitHub.

## 15. Dashboard Online

Dashboard CancelInsight:

https://cancelinsight-v1.streamlit.app/
