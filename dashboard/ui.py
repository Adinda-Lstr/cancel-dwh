"""Tema dan komponen tampilan bersama: tema biru gelap, kartu KPI, kotak insight, format angka Indonesia."""
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Palet "Senja": biru laut tua = identitas, bata = risiko / di atas rata-rata, kabut kebiruan sebagai latar.
BG, PANEL, TEXT, SUBTEXT = "#EDF1F7", "#FFFFFF", "#15233B", "#51607A"
BRAND, RISK, OCHRE, LAGOON, MOSS = "#1F5FA8", "#D2462B", "#B87700", "#0E8A9A", "#3B8A5A"
CYAN, BLUE, LIME, GOOD, PRIMARY, ORANGE = BRAND, LAGOON, BRAND, MOSS, RISK, OCHRE   # nama lama dipertahankan agar halaman tidak perlu diubah
TEAL, CORAL, SKY, PURPLE, AMBER = BRAND, RISK, LAGOON, LAGOON, OCHRE
TAG2, TEXT_ACCENT, DARK = "#14663F", "#1F5FA8", TEXT
SLATE, MUTED = "#64748B", "#7F8CA3"
GRID = "rgba(21,35,59,.12)"
ACTOR_COLORS = {"Pembeli": BRAND, "Sistem": OCHRE, "Penjual": MOSS}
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
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
      html, body, [class*="css"], .stMarkdown {font-family: 'DM Sans', sans-serif;}
      .stApp {background: #EDF1F7;}
      .block-container {padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1320px;}
      h1 {font-family: 'Fraunces', Georgia, serif !important; font-size: 2rem !important; font-weight: 700 !important; letter-spacing: -.01em;
          margin-bottom: .1rem; color: #15233B;}
      h1::after {content: ""; display: block; width: 56px; height: 4px; border-radius: 2px; margin-top: .6rem; background: #D2462B;}
      .kicker {font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #1F5FA8; margin-bottom: .1rem;}
      [data-testid="stSidebar"], [data-testid="stSidebar"] > div {background: #13294B !important;}
      [data-testid="stSidebar"] :is(span, p, a, label, div, li) {color: #E8EEF7 !important;}
      [data-testid="stSidebarNavLink"] {border-radius: 10px;}
      [data-testid="stSidebarNavLink"]:hover {background: rgba(255,255,255,.08) !important;}
      [data-testid="stSidebarNavLink"][aria-current="page"] {background: #24497E !important; box-shadow: inset 3px 0 0 #F2B84B; font-weight: 700;}
      [data-testid="stSidebar"] [data-testid="stExpander"] details {background: #1B3A64; border: 1px solid #54749D; border-radius: 12px;}
      [data-testid="stSidebar"] [data-testid="stExpander"] summary {font-weight: 700;}
      [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {color: #F2F6FC !important; font-weight: 600;}
      .kpi {position: relative; overflow: hidden; min-height: 204px; height: 204px; container-type: inline-size; box-sizing: border-box; padding: 16px 18px 12px 24px;
            border-radius: 14px; background: #FFFFFF; border: 1px solid #D9E0EA;
            background: color-mix(in srgb, var(--accent) 12%, white); border: 1px solid color-mix(in srgb, var(--accent) 26%, white);
            box-shadow: 0 1px 2px rgba(27,42,58,.06);}
      .kpi::before {content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 6px; background: var(--accent);}
      .kpi .ico {width: 38px; height: 38px; border-radius: 10px; display: grid; place-items: center; margin-bottom: 8px; color: #FFFFFF; background: var(--accent);}
      .kpi .ico svg {width: 20px; height: 20px; stroke: currentColor; fill: none; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;}
      .kpi .label {font-size: .84rem; font-weight: 600; color: #15233B; line-height: 1.25; min-height: 2.5em;}
      .kpi .value {font-family: 'Fraunces', Georgia, serif; font-size: clamp(1.2rem, 10.5cqw, 1.7rem); font-weight: 700; line-height: 1.4; white-space: nowrap; color: #15233B;}
      .kpi .value small {font-family: 'DM Sans', sans-serif; font-size: .55em; font-weight: 600; color: #51607A; margin-left: 4px;}
      .kpi.long .value {font-size: 1.1rem; white-space: normal; overflow-wrap: anywhere; line-height: 1.45; padding-top: .2rem;}
      .kpi.noico {min-height: 150px; height: 150px;}
      .kpi .sub {font-size: .78rem; color: #51607A; line-height: 1.35;}
      .ptitle {font-weight: 700; font-size: 1rem; margin: .5rem 0 .35rem; color: #15233B;}
      .ptitle::before {content: ""; display: inline-block; width: 8px; height: 8px; margin-right: 8px; border-radius: 2px; background: #D2462B;}
      [data-testid="stPlotlyChart"] {background: #FFFFFF; border: 1px solid #D9E0EA; border-radius: 14px; padding: 0; overflow: hidden;
                                     box-shadow: 0 1px 2px rgba(27,42,58,.06);}
      .lg span {margin-right: 16px; font-size: .85rem; color: #51607A;}
      .lg i {display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px;}
      .insight {background: #FFFFFF; border: 1px solid #D9E0EA; border-left: 5px solid #1F5FA8; border-radius: 14px;
                padding: 6px 20px 14px; margin: 1.3rem 0 .8rem; box-shadow: 0 1px 2px rgba(27,42,58,.06);}
      .insight .row {display: grid; grid-template-columns: 104px 1fr; gap: 10px; margin-top: .65rem; font-size: .93rem; line-height: 1.5; color: #15233B;}
      .insight .tag {font-weight: 700; color: #1F5FA8;}
      .insight .row:first-child span:last-child {font-weight: 600; font-size: 1.02rem;}
      .insight .row:last-child {background: #E3F1EC; border-radius: 10px; padding: .55rem .75rem; margin-top: .9rem;}
      .insight .row:last-child .tag {color: #14663F;}
      .baca {font-size: .82rem; color: #51607A; line-height: 1.5; margin: .55rem .2rem .2rem;}
      [data-testid="stExpander"] details {background: #FFFFFF; border: 1px solid #D9E0EA; border-radius: 14px;}
      [data-baseweb="tab-border"], [data-baseweb="tab-highlight"] {display: none !important;}
      [role="tablist"] {display: flex; flex-wrap: wrap; gap: .55rem; width: 100% !important; max-width: 100%;
                        border-bottom: none !important; box-shadow: none !important; margin: .35rem 0 .8rem;}
      button[role="tab"] {background: #FFFFFF !important; border: 2px solid #A9B9CC !important; border-radius: 12px !important;
                          padding: .72rem 1.05rem !important; min-height: 48px !important; height: auto !important;
                          font-weight: 700 !important; color: #15233B !important; box-shadow: 0 2px 5px rgba(21,35,59,.08);}
      button[role="tab"]:hover {border-color: #1F5FA8 !important; background: #E8F1FB !important;}
      button[role="tab"][aria-selected="true"] {background: #1F5FA8 !important; border-color: #1F5FA8 !important;
                          box-shadow: 0 3px 8px rgba(31,95,168,.22) !important;}
      button[role="tab"][aria-selected="true"] * {color: #FFFFFF !important; font-weight: 800 !important;}
      button[role="tab"]:focus-visible {outline: 3px solid #F2B84B !important; outline-offset: 2px;}
      /* Segmen memakai radio horizontal bergaya tombol pilihan */
      div[role="radiogroup"] {display:flex; flex-wrap:wrap; gap:.55rem; align-items:stretch;}
      div[role="radiogroup"] > label {background:#FFFFFF !important; border:1.5px solid #A9B9CC !important;
        border-radius:12px !important; padding:.62rem .95rem !important; margin:0 !important; min-height:44px;
        box-shadow:0 2px 5px rgba(21,35,59,.08);}
      div[role="radiogroup"] > label:has(input:checked) {background:#1F5FA8 !important; border-color:#1F5FA8 !important;}
      div[role="radiogroup"] > label:has(input:checked) * {color:#FFFFFF !important; font-weight:700 !important;}
      div[role="radiogroup"] > label:hover {border-color:#1F5FA8 !important; background:#E8F1FB !important;}
      [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.55rem !important;}
      [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
        background:#F2B84B !important; border:1px solid #F2B84B !important; color:#13294B !important;
        font-weight:800 !important; border-radius:10px !important;
      }
      [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] * {color:#13294B !important;}
      [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]:hover {
        background:#FFD477 !important; border-color:#FFD477 !important;
      }
      .stButton button {border-radius: 10px; border: 1px solid #1F5FA8; color: #1F5FA8; background: #FFFFFF;}
      .stButton button:hover {background: #E4EEF9; border-color: #1F5FA8; color: #1F5FA8;}
      [data-testid="stMain"] [data-testid="stVerticalBlock"] {gap: 1.25rem;}
      [data-testid="stCaptionContainer"] {margin-bottom: .5rem;}
      .note {font-size: .8rem; color: #51607A; margin-top: .9rem;}
      @media (max-width: 900px) {
        .block-container {padding-left: 1rem; padding-right: 1rem;}
        .kpi {min-height: 178px; height: auto; padding: 13px 12px 12px 17px;}
        .kpi .value {white-space: normal; overflow-wrap: anywhere;}
        .insight .row {grid-template-columns: 88px 1fr;}
      }
      @media (max-width: 600px) {
        [role="tablist"] {display: grid !important; grid-template-columns: repeat(2, minmax(0, 1fr));}
        button[role="tab"] {width: 100% !important; justify-content: center !important; padding: .65rem .45rem !important;}
        .insight .row {grid-template-columns: 1fr; gap: 2px;}
      }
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
    bar = ""  # bar persentase dihapus agar semua kartu konsisten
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
                      font=dict(size=12, color=TEXT, family="DM Sans, sans-serif"), separators=",.",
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
    fig = go.Figure(go.Bar(y=labels, x=values, orientation="h", marker_color=colors, customdata=texts, hovertemplate="%{y}<br>%{customdata}<extra></extra>"))
    for lab, tx in zip(labels, texts):
        head_, sep_, tail_ = tx.partition(" · ")
        tx = f"<b>{head_}</b>{sep_}{tail_}"   # angka utama dicetak tebal
        fig.add_annotation(x=1.0, xref="paper", y=lab, yref="y", text=tx, showarrow=False, xanchor="left", xshift=8,
                           font=dict(size=13, color=SUBTEXT))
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
