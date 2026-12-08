"""Halaman 5: Validasi & Lineage. Bukti bahwa angka dashboard dapat ditelusuri ke sumber."""
import pandas as pd
import streamlit as st

import data
import ui

LINEAGE = """
digraph G {
  rankdir=LR; bgcolor="transparent"; splines=ortho; nodesep=0.42; ranksep=0.62;
  graph [fontname="Helvetica", fontsize=11, pad=0.18];
  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11,
        margin="0.18,0.12", color="#A9B9CC", penwidth=1.3, fontcolor="#15233B"];
  edge [fontname="Helvetica", fontsize=9, color="#58718F", fontcolor="#405875", penwidth=1.5, arrowsize=0.8];

  csv  [label="SUMBER DATA\nCSV mentah\n24 file bulanan", fillcolor="#EAF1F8", color="#6F8EAE"];
  stg  [label="STAGING\nstg_order_raw\nsalinan data sumber", fillcolor="#EAF1F8", color="#6F8EAE"];
  dw   [label="DATA WAREHOUSE\n3 tabel fakta\n9 tabel dimensi", fillcolor="#DCEAF7", color="#1F5FA8", penwidth=2.0];
  mart [label="DATA MART\n13 view analitis", fillcolor="#E4F2EC", color="#3B8A5A"];
  dash [label="PRESENTASI\nDashboard Streamlit", fillcolor="#FFF1D9", color="#B87700", penwidth=1.8];
  ref  [label="DATA REFERENSI · ref\nPemetaan status, alasan,\nkurir, pembayaran, event", fillcolor="#FFF6DF", color="#B87700"];
  etl  [label="METADATA ETL · etl\nBatch · log · reject\nPencatatan proses", fillcolor="#F0EAF8", color="#8064A2"];

  csv -> stg [label="Extract"];
  stg -> dw [label="Transform + Load"];
  ref -> dw [label="Pemetaan"];
  dw -> mart [label="Penyajian analitis"];
  mart -> dash [label="Query view mart"];
  stg -> etl [style=dashed, label="log proses"];
  dw -> etl [style=dashed, label="hasil load"];
}
"""


def _num(text):
    try:
        return float(str(text).replace(",", ""))
    except ValueError:
        return float("nan")


def render(orders):
    n, batal = len(orders), int(orders["is_cancelled"].sum())
    revenue, est = orders["total_pembayaran"].sum(), orders["est_revenue_hilang"].sum()
    mart = data.query("SELECT sum(total_orders) o, sum(cancelled_orders) b, sum(realized_revenue) r, "
                      "sum(est_revenue_hilang) e FROM mart.v_kpi_monthly").iloc[0]
    val = data.query("SELECT * FROM mart.v_validation_latest")

    def ref(layer, name):
        row = val[(val["lapisan"] == layer) & (val["pemeriksaan"] == name)]
        return _num(row["acuan_csv"].iloc[0]) if len(row) else float("nan")

    if not val.empty:
        passed = int((val["hasil"] == "LULUS").sum())
        k1, k2, k3 = st.columns(3)
        ui.kpi(k1, "Pemeriksaan validasi lulus", f"{passed} dari {len(val)}", "angka dashboard sama dengan data sumber",
               ui.GOOD if passed == len(val) else ui.PRIMARY, icon="shield")
        ui.kpi(k2, "Validasi terakhir dijalankan", f"{pd.Timestamp(val['logged_at'].iloc[0]):%d-%m-%Y}", f"batch {int(val['batch_id'].iloc[0])}", ui.BLUE, icon="percent")
        ui.kpi(k3, "Order di dashboard", ui.id_num(n), "sama dengan data mart", ui.CYAN, icon="cart")

    st.markdown("#### 1. Rekonsiliasi: dashboard = data mart = acuan CSV")
    items = [("Jumlah order", n, mart["o"], ref("DWH fact_order", "Jumlah order"), 0),
             ("Order batal", batal, mart["b"], ref("DWH fact_order", "Order batal"), 0),
             ("Total pembayaran (Rp)", revenue, mart["r"], ref("DWH fact_order", "Total pembayaran (Rp)"), 0.01),
             ("Est. revenue hilang (Rp)", est, mart["e"], ref("DWH fact_order", "Est. revenue hilang (Rp)"), 1.0)]
    rows = []
    for name, dash, mt, csv, tol in items:
        ok = abs(dash - mt) <= tol and abs(mt - csv) <= max(tol, 1.0 if "Est." in name else tol)
        rows.append({"Ukuran": name, "Dashboard (v_order_flat)": ui.id_num(dash), "Data mart (v_kpi_monthly)": ui.id_num(float(mt)),
                     "Acuan CSV (hasil validasi)": "-" if pd.isna(csv) else ui.id_num(csv), "Status": "✅ Cocok" if ok else "❌ Selisih"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Angka dashboard tanpa filter dihitung dari v_order_flat, lalu dibandingkan dengan v_kpi_monthly dan dengan angka "
               "yang dihitung ulang dari CSV oleh `python -m etl.validate`.")

    with st.expander("2. Hasil validasi ETL terakhir", expanded=True):
        if val.empty:
            st.info("Belum ada hasil validasi. Jalankan: python -m etl.validate")
        else:
            passed = int((val["hasil"] == "LULUS").sum())
            st.success(f"{passed} dari {len(val)} pemeriksaan lulus · batch {int(val['batch_id'].iloc[0])} · "
                       f"{pd.Timestamp(val['logged_at'].iloc[0]):%d-%m-%Y %H:%M}") if passed == len(val) \
                else st.error(f"{len(val) - passed} pemeriksaan GAGAL dari {len(val)}")
            st.dataframe(val[["lapisan", "pemeriksaan", "acuan_csv", "aktual", "hasil"]]
                         .assign(acuan_csv=lambda d: d["acuan_csv"].map(ui.id_text), aktual=lambda d: d["aktual"].map(ui.id_text))
                         .rename(columns={"lapisan": "Lapisan", "pemeriksaan": "Pemeriksaan", "acuan_csv": "Acuan CSV",
                                          "aktual": "Aktual", "hasil": "Hasil"}),
                         hide_index=True, width="stretch", height=280)

    with st.expander("3. Jejak proses ETL (audit trail)", expanded=True):
        runs = data.query("SELECT batch_id, started_at, durasi_detik, triggered_by, status, order_dimuat, baris_ditolak, peringatan "
                          "FROM mart.v_etl_runs ORDER BY batch_id DESC LIMIT 10")
        st.dataframe(runs.rename(columns={"batch_id": "Batch", "started_at": "Mulai", "durasi_detik": "Durasi (dtk)",
                                          "triggered_by": "Dipicu oleh", "status": "Status", "order_dimuat": "Order dimuat",
                                          "baris_ditolak": "Ditolak", "peringatan": "Peringatan"}),
                     hide_index=True, width="stretch")

    with st.expander("4. Data lineage", expanded=True):
        st.graphviz_chart(LINEAGE, width="stretch")

    with st.expander("5. Telusuri angka ke file sumber", expanded=True):
        month = st.selectbox("Pilih bulan", sorted(orders["order_month"].unique()),
                             format_func=lambda d: ui.bulan(pd.Timestamp(d), True), key="trace_month")
        m = orders[orders["order_month"] == month]
        c1, c2, c3 = st.columns(3)
        ui.kpi(c1, "Order bulan ini", ui.id_num(len(m)), "baris pada v_order_flat", ui.SLATE)
        ui.kpi(c2, "Order batal", ui.id_num(int(m["is_cancelled"].sum())), "", ui.PRIMARY)
        ui.kpi(c3, "File sumber", ", ".join(sorted(m["source_file"].unique())), "kolom source_file di tabel fakta", ui.GOOD)
        st.write("")
        q = st.text_input("Cari order_id (opsional)", key="trace_id")
        shown = m[m["order_id"].str.contains(q.strip(), case=False, regex=False)] if q.strip() else m
        st.dataframe(ui.idf(shown[["order_id", "status_name", "cancel_reason", "payment_name", "province_name", "total_pembayaran", "source_file", "batch_id"]]
                     .head(15).rename(columns={"order_id": "Order ID", "status_name": "Status", "cancel_reason": "Alasan",
                                               "payment_name": "Pembayaran", "province_name": "Provinsi",
                                               "total_pembayaran": "Total bayar", "source_file": "File sumber", "batch_id": "Batch"})),
                     hide_index=True, width="stretch")

    with st.expander("6. Catatan kualitas data", expanded=True):
        q1 = int(orders["is_time_missing"].sum())
        q2 = int(orders["is_weight_outlier"].sum())
        q3 = int(((orders["status_name"] == "Selesai") & (orders["total_pembayaran"] == 0)).sum())
        q4 = int((orders["courier"] == "Tidak Tercatat").sum())
        st.dataframe(ui.idf(pd.DataFrame([
            {"Temuan": "Order tanpa waktu pesanan", "Jumlah": q1, "Penanganan": "Bulan diturunkan dari nama file; tidak ikut analisis harian dan per jam"},
            {"Temuan": "Berat paket di atas 20 kg", "Jumlah": q2, "Penanganan": "Ditandai sebagai outlier, tidak dihapus"},
            {"Temuan": "Order Selesai bernilai Rp0", "Jumlah": q3, "Penanganan": "Dikeluarkan dari rata-rata penjualan untuk estimasi"},
            {"Temuan": "Kurir tidak tercatat", "Jumlah": q4, "Penanganan": "Seluruhnya batal; tidak dipakai menilai kurir"}])),
            hide_index=True, width="stretch")
