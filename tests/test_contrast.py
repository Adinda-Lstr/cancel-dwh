"""Uji kontras warna dashboard terhadap WCAG 2.2.
  - SC 1.4.3  Contrast (Minimum): teks >= 4.5:1     - SC 1.4.11 Non-text Contrast: elemen grafik dan ikon >= 3:1
Jalankan:  python tests/test_contrast.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dashboard"))
import ui  # noqa: E402


def luminance(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def mix(accent, pct=0.12):
    """Latar kartu KPI: campuran warna aksen dan putih (sama dengan color-mix pada CSS)."""
    a = [int(accent.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(c * pct + 255 * (1 - pct)):02X}" for c in a)


TEAL_PALE = "#E3F1EC"
CHECKS = [
    ("Teks utama pada kartu putih", ui.TEXT, ui.PANEL, 4.5), ("Teks sekunder pada kartu putih", ui.SUBTEXT, ui.PANEL, 4.5),
    ("Teks utama pada latar krem", ui.TEXT, ui.BG, 4.5), ("Teks sekunder pada latar krem", ui.SUBTEXT, ui.BG, 4.5),
    ("Label insight (biru tua)", ui.TEXT_ACCENT, ui.PANEL, 4.5), ("Label rekomendasi", ui.TAG2, TEAL_PALE, 4.5),
    ("Teks utama pada baris rekomendasi", ui.TEXT, TEAL_PALE, 4.5),
    ("Teks putih pada tab aktif", "#FFFFFF", ui.BRAND, 4.5),
    ("Teks sidebar", "#E8EEF7", "#13294B", 4.5), ("Teks menu aktif", "#E8EEF7", "#24497E", 4.5),
    ("Batang koral (di atas rata-rata)", ui.RISK, ui.PANEL, 3.0), ("Batang biru tua", ui.BRAND, ui.PANEL, 3.0),
    ("Batang teal laut", ui.LAGOON, ui.PANEL, 3.0), ("Batang oker", ui.OCHRE, ui.PANEL, 3.0), ("Batang hijau lumut", ui.MOSS, ui.PANEL, 3.0),
    ("Batang netral/sampel kecil", ui.MUTED, ui.PANEL, 3.0),
]
for _nama, _acc in [("biru tua", ui.BRAND), ("koral", ui.RISK), ("oker", ui.OCHRE), ("teal laut", ui.LAGOON), ("hijau lumut", ui.MOSS)]:
    CHECKS += [(f"Teks utama pada kartu {_nama}", ui.TEXT, mix(_acc), 4.5), (f"Teks sekunder pada kartu {_nama}", ui.SUBTEXT, mix(_acc), 4.5),
               (f"Ikon putih pada kotak {_nama}", "#FFFFFF", _acc, 3.0)]


def test_contrast():
    gagal = [(n, round(ratio(c, bg), 2), m) for n, c, bg, m in CHECKS if ratio(c, bg) < m]
    assert not gagal, f"Kontras di bawah batas: {gagal}"


if __name__ == "__main__":
    bad = 0
    for n, c, bg, m in CHECKS:
        r = ratio(c, bg); bad += r < m
        print(f"{n:42} {c} on {bg}  {r:5.2f} (min {m})  {'LULUS' if r >= m else 'GAGAL'}")
    print(f"\n{len(CHECKS) - bad}/{len(CHECKS)} lulus"); sys.exit(1 if bad else 0)
