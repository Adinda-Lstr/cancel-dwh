
# Dokumentasi Backup dan Restore Database CancelInsight

## 1. Tujuan

Backup dan restore diterapkan untuk menjaga keamanan serta ketersediaan data pada Data Warehouse CancelInsight. Backup digunakan untuk membuat salinan database, sedangkan restore digunakan untuk memulihkan database dari file backup apabila diperlukan.

## 2. Teknologi yang Digunakan

Proses backup dan restore menggunakan:
- PostgreSQL 16
- Docker
- `pg_dump`
- `pg_restore`
- Windows PowerShell

## 3. Konfigurasi Backup

Backup database dilakukan secara otomatis setelah proses ETL dan validasi berhasil.

Konfigurasi backup yang digunakan:

| Parameter | Konfigurasi |
|---|---|
| Database | `cancel_dwh` |
| Container PostgreSQL | `cancel_dwh_db` |
| Database user | `dwh_admin` |
| Metode backup | `pg_dump` |
| Format backup | Custom |
| Frekuensi | Harian |
| Jadwal | 01.00 WITA |
| Masa retensi | 7 hari |
| Direktori penyimpanan | `backup/` |

Format custom digunakan agar file backup dapat dipulihkan menggunakan perintah `pg_restore`.

## 4. Proses Backup

Backup database dilakukan menggunakan `pg_dump` dengan opsi `-Fc` untuk menghasilkan file dalam format custom.

Contoh perintah backup:

```powershell
docker exec cancel_dwh_db pg_dump -Fc -U dwh_admin -d cancel_dwh -f /tmp/cancel_dwh_backup.dump

docker cp cancel_dwh_db:/tmp/cancel_dwh_backup.dump ./backup/cancel_dwh_backup.dump
```

File hasil backup disimpan pada direktori `backup/` di dalam proyek CancelInsight.

## 5. Kebijakan Retensi Backup

File backup disimpan dengan masa retensi tujuh hari. File yang telah melewati masa retensi dapat dihapus secara otomatis untuk mengendalikan penggunaan ruang penyimpanan.

Penghapusan hanya dilakukan terhadap file backup lama dan tidak memengaruhi database utama.

## 6. Proses Restore

Pengujian restore dilakukan menggunakan database terpisah bernama `cancel_dwh_restore_test`. Penggunaan database terpisah bertujuan agar proses pengujian tidak mengganggu database utama.

Membuat database pengujian:

```powershell
docker exec cancel_dwh_db createdb -U dwh_admin cancel_dwh_restore_test
```

Menyalin file backup ke dalam container:

```powershell
docker cp ./backup/cancel_dwh_backup.dump cancel_dwh_db:/tmp/cancel_dwh_backup.dump
```

Menjalankan proses restore:

```powershell
docker exec cancel_dwh_db pg_restore -U dwh_admin -d cancel_dwh_restore_test --no-owner --no-privileges /tmp/cancel_dwh_backup.dump
```

## 7. Pemeriksaan Hasil Restore

Setelah proses restore selesai, dilakukan pemeriksaan terhadap jumlah record pada tabel fakta.

Perintah pemeriksaan:

```powershell
docker exec cancel_dwh_db psql -U dwh_admin -d cancel_dwh_restore_test -c "SELECT COUNT(*) FROM dw.fact_order;"

docker exec cancel_dwh_db psql -U dwh_admin -d cancel_dwh_restore_test -c "SELECT COUNT(*) FROM dw.fact_order_category;"

docker exec cancel_dwh_db psql -U dwh_admin -d cancel_dwh_restore_test -c "SELECT COUNT(*) FROM dw.fact_daily_cancel_snapshot;"
```

Hasil pengujian restore:

| Tabel | Jumlah Record |
|---|---:|
| `dw.fact_order` | 20.848 |
| `dw.fact_order_category` | 23.185 |
| `dw.fact_daily_cancel_snapshot` | 6.485 |

Jumlah record pada tabel fakta hasil restore sesuai dengan jumlah record pada database sumber ketika pengujian dilakukan.

## 8. Hasil Pengujian

Pengujian menunjukkan bahwa proses pemulihan database berhasil dilakukan pada database pengujian.

Hasil pemeriksaan menunjukkan:
- Database pengujian berhasil dibuat.
- Struktur database berhasil dipulihkan.
- Tabel fakta berhasil dipulihkan.
- Jumlah record pada tabel fakta sesuai dengan database sumber saat pengujian.

Dengan demikian, mekanisme backup dan restore telah diuji untuk memastikan bahwa salinan database dapat digunakan kembali.

## 9. Batasan Implementasi

Backup saat ini disimpan pada media penyimpanan lokal. Replikasi backup ke penyimpanan eksternal atau cloud belum diterapkan.

Selain itu, target Recovery Point Objective (RPO) dan Recovery Time Objective (RTO) belum ditetapkan secara formal. Pengujian yang dilakukan terbatas pada pemulihan database menggunakan file backup dan belum mencakup simulasi disaster recovery secara menyeluruh.

## 10. Bukti Implementasi

Bukti implementasi backup dan restore dapat ditampilkan melalui:
1. Screenshot direktori penyimpanan file backup.
2. Screenshot proses pembuatan backup.
3. Screenshot proses restore database.
4. Screenshot hasil pemeriksaan jumlah record setelah restore.
5. Screenshot log pipeline yang menunjukkan keberhasilan backup.
