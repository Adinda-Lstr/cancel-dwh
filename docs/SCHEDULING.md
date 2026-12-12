
# Dokumentasi Scheduling ETL CancelInsight

## 1. Tujuan

Scheduling diterapkan untuk menjalankan proses ETL, validasi data, dan backup database secara otomatis berdasarkan jadwal yang telah ditentukan. Mekanisme ini mengurangi kebutuhan menjalankan proses secara manual dan membantu menjaga konsistensi pembaruan Data Warehouse.

## 2. Teknologi yang Digunakan

Penjadwalan pipeline menggunakan:
- Windows Task Scheduler
- PowerShell
- Python Virtual Environment
- Docker Compose
- PostgreSQL 16

## 3. Konfigurasi Jadwal

Pipeline dijadwalkan menggunakan Windows Task Scheduler dengan konfigurasi berikut:

| Parameter | Konfigurasi |
|---|---|
| Nama proses | Daily Pipeline CancelInsight |
| Frekuensi | Setiap hari |
| Waktu eksekusi | 01.00 WITA |
| Program | PowerShell |
| File eksekusi | `scripts/daily_pipeline.ps1` |
| Direktori proyek | `C:\Projects\cancel-dwh` |

## 4. Alur Eksekusi Pipeline

Pipeline harian menjalankan beberapa tahapan secara berurutan:

1. Memeriksa kondisi container PostgreSQL.
2. Menjalankan proses ETL untuk mengambil, mentransformasi, dan memuat data.
3. Menjalankan proses validasi untuk memeriksa kualitas dan konsistensi data.
4. Membuat backup database apabila ETL dan validasi berhasil.
5. Mencatat hasil eksekusi ke dalam file log.

Alur tersebut memastikan proses backup tidak dilakukan apabila tahapan ETL atau validasi mengalami kegagalan.

## 5. Konfigurasi Windows Task Scheduler

Task Scheduler dikonfigurasi melalui tahapan berikut:

1. Membuat task baru pada Windows Task Scheduler.
2. Menentukan trigger harian pada pukul 01.00 WITA.
3. Menentukan PowerShell sebagai program yang dijalankan.
4. Mengarahkan program ke file `daily_pipeline.ps1`.
5. Menentukan direktori kerja proyek CancelInsight.
6. Mengaktifkan riwayat eksekusi untuk memantau hasil penjadwalan.

Konfigurasi program yang digunakan:

**Program/script:**

```text
powershell.exe
```

**Add arguments:**

```text
-NoProfile -ExecutionPolicy Bypass -File "C:\Projects\cancel-dwh\scripts\daily_pipeline.ps1"
```

**Start in:**

```text
C:\Projects\cancel-dwh
```

## 6. Error Handling

Pipeline dilengkapi dengan pemeriksaan kondisi pada setiap tahapan.

| Kondisi | Penanganan |
|---|---|
| Container PostgreSQL tidak sehat | Pipeline dihentikan |
| Proses ETL gagal | Validasi dan backup tidak dijalankan |
| Validasi gagal | Backup tidak dijalankan |
| Proses backup gagal | Kegagalan dicatat pada log |
| Seluruh tahapan berhasil | Pipeline dicatat berhasil |

## 7. Logging

Aktivitas pipeline dicatat pada direktori `logs/`.

Informasi yang dicatat meliputi:
- Waktu mulai eksekusi.
- Pemeriksaan kondisi database.
- Status proses ETL.
- Status validasi data.
- Status pembuatan backup.
- Status akhir pipeline.

Pencatatan log digunakan untuk membantu pemeriksaan apabila terjadi kegagalan selama proses otomatisasi.

## 8. Hasil Implementasi

Pipeline CancelInsight telah dikonfigurasi menggunakan Windows Task Scheduler dengan jadwal harian pukul 01.00 WITA.

Berdasarkan log eksekusi yang diperoleh, proses ETL, validasi, dan backup dapat dijalankan secara berurutan. Salah satu hasil eksekusi menunjukkan bahwa ETL berhasil, validasi berhasil, dan file backup berhasil dibuat.

## 9. Bukti Implementasi

Bukti implementasi scheduling dapat ditampilkan melalui:
1. Screenshot konfigurasi task pada Windows Task Scheduler.
2. Screenshot riwayat eksekusi task.
3. Screenshot log pipeline yang menunjukkan keberhasilan ETL, validasi, dan backup.
