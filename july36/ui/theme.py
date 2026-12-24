"""Colours, fonts and small painting helpers shared by every window. Look: calm, modern Windows 11 style."""
import os
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QIcon

ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX = "#0b7a35", "#085f29", "#e7f4eb"
INK_HEX, MUTED_HEX, LINE_HEX, RED_HEX = "#14251a", "#5d6d62", "#dce4de", "#d6202f"
ACCENT, ACCENT_D, ACCENT_L = QColor(ACCENT_HEX), QColor(ACCENT_D_HEX), QColor(ACCENT_L_HEX)
INK, MUTED, LINE, RED, WHITE = QColor(INK_HEX), QColor(MUTED_HEX), QColor(LINE_HEX), QColor(RED_HEX), QColor("#ffffff")
HOVER, PRESS = QColor("#edf3ee"), QColor("#dbe8de")
DARK = INK                      # (name used by older code)
SANS = ["Segoe UI Variable Text", "Segoe UI", "Nirmala UI", "Noto Sans", "DejaVu Sans", "sans-serif"]
MONO = ["Cascadia Mono", "Consolas", "DejaVu Sans Mono", "monospace"]

def font(families, px, bold=False, italic=False, spacing=0.0):
    f = QFont(); f.setFamilies(families); f.setPixelSize(max(1, int(px))); f.setBold(bold); f.setItalic(italic)
    if spacing: f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    return f

_SH = {}
def _shadow_paint(p, box, radius, size, strength, dy):
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(size, 0, -1):
        a = int(strength * (1 - i / (size + 1)) ** 2.2 / 3.2); c = QColor(8, 30, 15, a); p.setBrush(c)
        p.drawRoundedRect(QRectF(box).adjusted(-i, -i + dy, i, i + dy), radius + i, radius + i)

def shadow(p, box, radius, size=10, strength=34, dy=3):
    """Soft drop shadow under a box. Painted ONCE into a small pixmap and then only copied: repainting the toolbar every frame
    used to redraw ten translucent rectangles each time (CPU/GPU heavy on weak PCs)."""
    box = QRectF(box); dpr = p.device().devicePixelRatioF(); key = (int(box.width()), int(box.height()), int(radius * 10), size, strength, dy, dpr)
    pm = _SH.get(key)
    if pm is None:
        pad = size + dy + 2; w, h = int(box.width()) + 2 * pad, int(box.height()) + 2 * pad
        pm = QPixmap(int(w * dpr), int(h * dpr)); pm.setDevicePixelRatio(dpr); pm.fill(Qt.GlobalColor.transparent)
        q = QPainter(pm); q.setRenderHint(QPainter.RenderHint.Antialiasing); _shadow_paint(q, QRectF(pad, pad, int(box.width()), int(box.height())), radius, size, strength, dy); q.end()
        if len(_SH) > 24: _SH.clear()
        _SH[key] = pm
    pad = size + dy + 2; p.drawPixmap(int(box.x()) - pad, int(box.y()) - pad, pm)

def surface(p, box, radius, fill=WHITE, border=LINE, sh=True, size=10):
    if sh: shadow(p, box, radius, size)
    p.setBrush(fill); p.setPen(QPen(border, 1)); p.drawRoundedRect(QRectF(box).adjusted(.5, .5, -.5, -.5), radius, radius)

def asset(name):
    from ..settings import ASSETS
    return os.path.join(ASSETS, name)

def logo_pixmap():
    """assets/logo.png (your brand logo: square, transparent PNG, at least 256x256) or None."""
    f = asset("logo.png")
    if os.path.isfile(f):
        pm = QPixmap(f)
        if not pm.isNull(): return pm
    return None

def app_icon():
    lg = logo_pixmap()
    if lg is not None:
        pm = lg.scaled(256, 256, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation); return QIcon(pm), pm
    pm = QPixmap(256, 256); pm.fill(Qt.GlobalColor.transparent); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(ACCENT_D); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(8, 8, 240, 240, 52, 52)
    p.setPen(WHITE); p.setFont(font(SANS, 120, True)); p.drawText(QRectF(0, 0, 256, 256), Qt.AlignmentFlag.AlignCenter, "52"); p.end()
    return QIcon(pm), pm

def lang_logo(text):
    """The brand logo with Latin text instead of the Bangla digits (English: 52, Banglish: AMI). Same green square + red disc."""
    pm = QPixmap(256, 256); pm.fill(Qt.GlobalColor.transparent); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor("#0b4f32")); p.setPen(QPen(QColor("#f1e6c8"), 8)); p.drawRoundedRect(10, 10, 236, 236, 40, 40)
    p.setBrush(QColor("#d6202f")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QRectF(48, 36, 160, 160))
    p.setPen(QColor("#f1e6c8")); p.setFont(font(SANS, 78 if len(text) < 3 else 62, True)); p.drawText(QRectF(48, 36, 160, 160), Qt.AlignmentFlag.AlignCenter, text)
    p.setFont(font(SANS, 34, True)); p.drawText(QRectF(10, 196, 236, 44), Qt.AlignmentFlag.AlignCenter, "KONTHO" if len(text) < 3 else "BANGLISH"); p.end(); return QIcon(pm)

def lang_icon(bangla, base=None, key=None):
    if key == "en": return lang_logo("52")
    if key == "bl": return lang_logo("AMI")
    """Tray icon for the typing language: the app logo for Bangla, a blue EN badge for English."""
    if bangla: return base if base is not None else app_icon()[0]
    pm = QPixmap(64, 64); pm.fill(Qt.GlobalColor.transparent); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor("#1f5aa6")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(2, 2, 60, 60, 14, 14)
    p.setPen(WHITE); p.setFont(font(SANS, 30, True)); p.drawText(QRectF(0, 0, 64, 64), Qt.AlignmentFlag.AlignCenter, "EN"); p.end()
    return QIcon(pm)

# ---------- brand fonts: Bungee (English wordmark) and Baloo Da 2 (Bangla wordmark), bundled in assets/fonts ----------
_fonts = {}
def load_fonts():
    """Register the bundled brand fonts once (call after QApplication exists). Falls back silently to system fonts."""
    if _fonts: return _fonts
    from PyQt6.QtGui import QFontDatabase
    for key, f in (("en", "Bungee-Regular.ttf"), ("bn", "BalooDa2-ExtraBold.ttf")):
        try:
            i = QFontDatabase.addApplicationFont(asset(os.path.join("fonts", f)))
            fam = QFontDatabase.applicationFontFamilies(i) if i >= 0 else []
            _fonts[key] = fam[0] if fam else ""
        except Exception: _fonts[key] = ""
    return _fonts

def brand_fam(bangla=False):
    """Font family list for the wordmark. bangla=True -> Baloo Da 2 (for Bangla text), else Bungee."""
    f = load_fonts(); k = f.get("bn" if bangla else "en", "")
    return ([k] if k else []) + (["Nirmala UI", "Noto Sans Bengali"] if bangla else ["Impact", "Arial Black"]) + SANS

def brand_name():
    """The product name in the current app language: 'Bayannor Kontho' or 'বায়ান্নর কন্ঠ' (bangla flag tells which font to use)."""
    from .. import i18n, BRAND
    return ("বায়ান্নর কন্ঠ", True) if getattr(i18n, "lang", "en") == "bn" else (BRAND, False)

def wordmark_html(px, dark="#0b7a35", red="#d6202f", stacked=False):
    """Rich text wordmark: first word dark green + second word red, in the brand font."""
    f = load_fonts(); name, bn = brand_name()
    if bn: fam = f.get("bn") or "Nirmala UI"; a, b = "বায়ান্নর", "কন্ঠ"
    else: fam = f.get("en") or "Impact"; a, b = "Bayannor", "Kontho"
    return f"<span style=\"font-family:'{fam}';font-size:{px}px;color:{dark}\">{a}{'<br>' if stacked else ' '}<span style=\"color:{red}\">{b}</span></span>"
