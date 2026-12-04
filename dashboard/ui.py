"""Tema dan komponen tampilan bersama: tema biru gelap, kartu KPI, kotak insight, format angka Indonesia."""
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Palet pastel biru-ungu (mengikuti referensi desain): indigo = identitas, pink = risiko / di atas rata-rata, hijau = baik.
BG, PANEL, TEXT, SUBTEXT = "#EEF1FF", "#F4F5FF", "#1F2347", "#5B6485"
CYAN, BLUE, PURPLE, LIME, GOOD = "#4B5BE8", "#3B82F6", "#8B5CF6", "#5B6CF2", "#0C9A80"   # CYAN = indigo (nama lama dipertahankan)
TAG2 = "#0B7A66"         # teks label rekomendasi
PRIMARY = "#EC4899"      # pink: pembatalan tinggi / di atas rata-rata
TEXT_ACCENT = "#4B5BE8"  # teks label insight
DARK = TEXT              # garis referensi
SLATE, MUTED = "#64748B", "#7384C4"
GRID = "rgba(100,116,139,.16)"
ACTOR_COLORS = {"Pembeli": CYAN, "Sistem": PURPLE, "Penjual": GOOD}
BACA_RATE = ("Panjang batang = cancel rate, yaitu persen order yang dibatalkan pada kelompok itu. Angka \"... order\" di kanan = jumlah order "
             "kelompok itu; makin sedikit order, makin lemah untuk disimpulkan. Garis putus-putus = rata-rata seluruh order, dan batang koral "
             "berada di atasnya.")
MIN_SAMPLE = 150  # di bawah ini angka persentase ditandai "sampel kecil"


def id_num(x, d=0):
    """Format angka gaya Indonesia: titik ribuan, koma desimal (1.234,5)."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, d=1):
    return f"{id_num(x, d)}%"


def rp_juta(v):
    return f"Rp{id_num(v / 1e6, 1)} jt"


BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def bulan(d, full=False):
    """Nama bulan Indonesia: bulan(ts) -> 'Des 2023'; bulan(ts, True) -> 'Desember 2023'."""
    name = BULAN[d.month - 1]
    return f"{name if full else name[:3]} {d.year}"


def style():
    st.markdown("""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
      html, body, [class*="css"], .stMarkdown {font-family: 'Plus Jakarta Sans', sans-serif;}
      .stApp {background: radial-gradient(900px 520px at 8% 0%, #DCE3FF 0%, transparent 62%),
                          radial-gradient(800px 600px at 100% 28%, #E8DEFC 0%, transparent 62%),
                          radial-gradient(760px 520px at 30% 100%, #DCEBFF 0%, transparent 62%), #EEF1FF;
              background-attachment: fixed;}
      .block-container {padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1320px;}
      h1 {font-size: 1.85rem !important; font-weight: 800 !important; margin-bottom: .1rem; color: #1F2347;}
      .kicker {font-size: .85rem; font-weight: 600; color: #5B6485; margin-bottom: .1rem;}
      [data-testid="stSidebar"], [data-testid="stSidebar"] > div {background: rgba(255,255,255,.62) !important; backdrop-filter: blur(16px);}
      [data-testid="stSidebar"] {border-right: 1px solid rgba(255,255,255,.85);}
      [data-testid="stSidebarNavLink"] {border-radius: 12px;}
      [data-testid="stSidebarNavLink"][aria-current="page"] {background: #E3E7FF !important; font-weight: 700;}
      .kpi {position: relative; min-height: 196px; height: 196px; box-sizing: border-box; background: rgba(255,255,255,.74);
            backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.9); border-radius: 20px; padding: 16px 18px 12px;
            box-shadow: 0 8px 30px rgba(79,91,240,.10);}
      .kpi.noico {min-height: 150px; height: 150px;}
      .kpi .ico {width: 38px; height: 38px; border-radius: 12px; display: grid; place-items: center; margin-bottom: 8px;
                 background: #E8EBFF; background: color-mix(in srgb, var(--accent) 14%, white); color: var(--accent);}
      .kpi .ico svg {width: 20px; height: 20px; stroke: currentColor; fill: none; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;}
      .kpi .label {font-size: .84rem; font-weight: 600; color: #1F2347; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
      .kpi .value {font-size: 1.7rem; font-weight: 800; line-height: 1.4; white-space: nowrap; color: #1F2347;}
      .kpi .value small {font-size: .95rem; font-weight: 600; color: #5B6485; margin-left: 4px;}
      .kpi.long .value {font-size: 1.1rem; white-space: normal; overflow-wrap: anywhere; line-height: 1.45; padding-top: .2rem;}
      .kpi .bar {height: 6px; border-radius: 3px; background: rgba(100,116,139,.18); margin: 2px 0 8px; overflow: hidden;}
      .kpi .bar i {display: block; height: 100%; border-radius: 3px;}
      .kpi .bar.off {visibility: hidden;}
      .kpi .sub {font-size: .78rem; color: #5B6485; line-height: 1.35;}
      .ptitle {font-weight: 700; font-size: 1rem; margin: .5rem 0 .35rem; color: #1F2347;}
      .ptitle::before {content: ""; display: inline-block; width: 8px; height: 8px; margin-right: 8px; border-radius: 50%; background: #4B5BE8;}
      [data-testid="stPlotlyChart"] {background: rgba(255,255,255,.74); backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.9);
                                     border-radius: 20px; padding: 0; overflow: hidden; box-shadow: 0 8px 30px rgba(79,91,240,.10);}
      .lg span {margin-right: 16px; font-size: .85rem; color: #5B6485;}
      .lg i {display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px;}
      .insight {background: rgba(255,255,255,.78); backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.9);
                border-left: 4px solid #4B5BE8; border-radius: 20px; padding: 6px 20px 14px; margin: 1.3rem 0 .8rem;
                box-shadow: 0 8px 30px rgba(79,91,240,.10);}
      .insight .row {display: grid; grid-template-columns: 104px 1fr; gap: 10px; margin-top: .65rem; font-size: .93rem; line-height: 1.5; color: #1F2347;}
      .insight .tag {font-weight: 700; color: #4B5BE8;}
      .insight .row:last-child .tag {color: #0B7A66;}
      .baca {font-size: .82rem; color: #5B6485; line-height: 1.5; margin: .55rem .2rem .2rem;}
      [data-testid="stExpander"] details {background: rgba(255,255,255,.74); border: 1px solid rgba(255,255,255,.9); border-radius: 20px;}
      [data-baseweb="tab-border"] {display: none !important;}
      [data-baseweb="tab-list"] {width: fit-content !important; max-width: 100%;}
      [data-testid="stMain"] [data-testid="stVerticalBlock"] {gap: 1.25rem;}
      [data-testid="stCaptionContainer"] {margin-bottom: .5rem;}
      .note {font-size: .8rem; color: #5B6485; margin-top: .9rem;}
    </style>""", unsafe_allow_html=True)


ICONS = {  # ikon garis sederhana (viewBox 24x24); dicari dari label kartu
    "cart": '<path d="M3 4h2l2.4 10.2a1 1 0 0 0 1 .8h8.2a1 1 0 0 0 1-.8L19 8H6.2"/><circle cx="9" cy="19" r="1.4"/><circle cx="17" cy="19" r="1.4"/>',
    "ban": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "percent": '<path d="M5 19L19 5"/><circle cx="7.5" cy="7.5" r="2.3"/><circle cx="16.5" cy="16.5" r="2.3"/>',
    "coins": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.4-3 8.2-7 10-4-1.8-7-5.6-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
}
LABEL_ICON = {"Total order": "cart", "Order batal": "ban", "Cancel rate": "percent", "Est. revenue hilang": "coins",
              "Dapat dicegah": "shield", "Dapat dicegah penjual": "shield", "Di luar kendali penjual": "shield"}


def kpi(col, label, value, sub="", accent=PRIMARY, unit="", ring=None, icon=None):
    """Kartu KPI bergaya kartu kaca. ring (0-100) menampilkan bar tipis persentase; ikon dicari dari label bila icon kosong."""
    p = 0.0 if ring is None else max(0.0, min(float(ring), 100.0))
    bar = f'<div class="bar{"" if ring is not None else " off"}"><i style="width:{p:.1f}%;background:{accent}"></i></div>'
    key = icon or LABEL_ICON.get(label)
    ico = f'<div class="ico"><svg viewBox="0 0 24 24">{ICONS[key]}</svg></div>' if key in ICONS else ""
    u = f"<small>{unit}</small>" if unit else ""
    cls = ("" if ico else " noico") + (" long" if len(str(value)) > 12 else "")   # teks panjang (mis. nama file) boleh turun baris
    col.markdown(f'<div class="kpi{cls}" style="--accent:{accent}">{ico}<div class="label">{label}</div>'
                 f'<div class="value">{value}{u}</div>{bar}<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def insight(apa, mengapa, dampak, rekomendasi):
    """Pola wajib dosen: Apa -> Mengapa -> Dampak -> Rekomendasi (semua langsung terlihat)."""
    rows = [("Apa", apa), ("Mengapa", mengapa), ("Dampak", dampak), ("Rekomendasi", rekomendasi)]
    html = "".join(f'<div class="row"><span class="tag">{t}</span><span>{x}</span></div>' for t, x in rows)
    st.markdown(f'<div class="insight">{html}</div>', unsafe_allow_html=True)


def legend(items):
    st.markdown('<div class="lg">' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in items.items())
                + "</div>", unsafe_allow_html=True)


def tidy(fig, height=340):
    m = fig.layout.margin
    fig.update_layout(height=height, margin=dict(l=16, t=36, b=34, r=m.r if m.r is not None else 16),
                      font=dict(size=12, color=TEXT, family="Plus Jakarta Sans, sans-serif"), separators=",.",
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(showgrid=False, linecolor=GRID, zerolinecolor=GRID, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


def show(fig, height=None):
    """Judul grafik dipindah ke HTML di atas grafik (tidak lagi bertabrakan dengan legenda); toolbar plotly disembunyikan."""
    t = fig.layout.title.text or ""
    fig.update_layout(title=None)
    if t:
        st.markdown(f'<div class="ptitle">{t}</div>', unsafe_allow_html=True)
    st.plotly_chart(tidy(fig, height or fig.layout.height or 340), width="stretch", config={"displayModeBar": False})
    baca = fig.layout.meta
    if isinstance(baca, str) and baca:
        st.markdown(f'<div class="baca"><b>Cara membaca:</b> {baca}</div>', unsafe_allow_html=True)


def hbar(labels, values, texts, colors, title, height=340, ref=None, ref_label="", xtitle="", baca=None):
    """Batang horizontal dengan kolom nilai di kanan, sehingga label tidak pernah tertimpa garis rata-rata."""
    fig = go.Figure(go.Bar(y=labels, x=values, orientation="h", marker_color=colors, hoverinfo="skip"))
    for lab, tx in zip(labels, texts):
        fig.add_annotation(x=1.0, xref="paper", y=lab, yref="y", text=tx, showarrow=False, xanchor="left", xshift=8,
                           font=dict(size=12, color=SUBTEXT))
    if ref is not None:
        fig.add_vline(x=ref, line_dash="dash", line_color=TEXT, opacity=.7, annotation_text=ref_label, annotation_position="top")
    fig.update_xaxes(range=[0, max(max(values) * 1.08, 5)], title=xtitle)
    fig.update_layout(title=title, height=height, margin=dict(r=170), meta=baca)
    return fig


def idf(df, dec=None):
    """Salinan tabel dengan angka berformat Indonesia (titik ribuan, koma desimal) untuk st.dataframe."""
    out = df.copy()
    for c in out.columns:
        if pd.api.types.is_numeric_dtype(out[c]) and not pd.api.types.is_bool_dtype(out[c]):
            d = (dec or {}).get(c, 0)
            out[c] = out[c].map(lambda v, d=d: id_num(v, d))
    return out


def id_text(t):
    """Ubah teks angka berformat Inggris (20,848 / 1,234.50) menjadi format Indonesia; teks lain dibiarkan."""
    x = str(t)
    return x.replace(",", "X").replace(".", ",").replace("X", ".") if re.fullmatch(r"-?[\d,]+(\.\d+)?", x) else x
