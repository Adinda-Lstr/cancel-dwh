"""Halaman Panduan: cara memakai dashboard dan arti istilah, dibuat sederhana untuk pengguna awam."""
import pandas as pd
import streamlit as st

import ui


def render():
    st.markdown('<div class="kicker">Panduan</div>', unsafe_allow_html=True)
    st.title("Cara memakai dashboard ini")
    st.caption("Baca sekitar 2 menit. Panduan ini bisa dibuka lagi kapan saja dari menu kiri.")

    st.markdown('<div class="ptitle">Dashboard ini untuk apa?</div>', unsafe_allow_html=True)
    st.markdown("Membantu pengelola toko memahami **kenapa order dibatalkan** dan **kelompok order mana yang paling sering batal**. "
                "Datanya berasal dari satu toko Shopee (identitas toko disamarkan), periode Desember 2023 sampai November 2025.")

    st.markdown('<div class="ptitle">Cara memakainya</div>', unsafe_allow_html=True)
    st.markdown("1. **Pilih halaman** di menu kiri. Di HP, tekan tanda panah ( > ) di kiri atas layar.\n"
                "2. **Atur filter** (periode, pembayaran, kategori event, provinsi) di bawah menu. Kosong berarti semua. "
                "Tombol **Reset filter** mengembalikan semuanya.\n"
                "3. **Baca judul halaman** (temuan utama), lihat grafik, lalu baca kotak **Apa, Mengapa, Dampak, Rekomendasi** di bawahnya. "
                "Di bawah setiap grafik ada keterangan **Cara membaca**.\n"
                "4. Halaman **Segmen** punya empat tab (Pembayaran, Pengiriman, Wilayah, Kategori produk). Klik tab untuk berpindah.")

    st.markdown('<div class="ptitle">Arti istilah</div>', unsafe_allow_html=True)
    istilah = [
        ("Order batal", "Order yang berstatus Batal."),
        ("Cancel rate", "Persen order yang dibatalkan dari seluruh order. Contoh: 13,6% berarti sekitar 14 dari 100 order batal."),
        ("Est. revenue hilang", "Perkiraan nilai penjualan yang tidak terjadi karena pembatalan, dihitung dari rata-rata nilai order selesai pada bulan yang sama. "
                                "Ini perkiraan, bukan kerugian pasti."),
        ("Pelaku pembatalan", "Siapa yang membatalkan: pembeli, sistem Shopee (misalnya order belum dibayar), atau penjual."),
        ("Dapat dicegah penjual", "Pembatalan yang alasannya bisa dikendalikan penjual, yaitu penjual terlambat kirim, produk habis, dan penjual tidak responsif."),
        ("Event dan hari biasa", "Event adalah periode khusus seperti Ramadan, Libur Lebaran, tanggal kembar, dan Harbolnas. "
                                 "Perbandingannya hanya gambaran, bukan bukti bahwa event menyebabkan pembatalan."),
        ("Sampel kecil (tanda ⚠)", "Kelompok dengan kurang dari 150 order. Angkanya mudah berubah, jadi jangan dipakai untuk menyimpulkan."),
        ("Validasi", "Pemeriksaan otomatis bahwa angka di dashboard sama dengan angka di data sumber."),
        ("Lineage", "Jalur perjalanan data dari file sumber sampai tampil di dashboard."),
    ]
    st.dataframe(pd.DataFrame(istilah, columns=["Istilah", "Artinya"]), hide_index=True, width="stretch")
