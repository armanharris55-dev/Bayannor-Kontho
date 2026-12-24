"""Colours, fonts and small painting helpers shared by every window. Look: calm, modern Windows 11 style."""
import os
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QIcon, QLinearGradient, QPainterPath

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

_LOGOS = {}
def lang_logo(key, size=96):
    """Logo for the typing language: Bangla = 52 KONTHO (Bangla), English = 52 KONTHO (English text), Banglish = AMI logo. Cached."""
    k = (key, size); pm = _LOGOS.get(k)
    if pm is None:
        f = asset({"en": "logo_en.png", "bl": "logo_bl.png"}.get(key, "logo.png")); pm = QPixmap(f) if os.path.isfile(f) else QPixmap()
        if pm.isNull(): pm = app_icon()[1]
        pm = pm.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation); _LOGOS[k] = pm
    return pm

def lang_icon(key, size=64):
    """Tray icon for the typing language ('en', 'uni', 'bl')."""
    return QIcon(lang_logo(key, size))

def dark_surface(p, box, radius=7, size=10):
    """Square black glass panel: soft shadow, dark vertical gradient, thin light border and a faint shine on the top half."""
    box = QRectF(box); shadow(p, box, radius, size, 70)
    path = QPainterPath(); path.addRoundedRect(box.adjusted(.5, .5, -.5, -.5), radius, radius)
    g = QLinearGradient(box.topLeft(), box.bottomLeft()); g.setColorAt(0, QColor("#2a2f38")); g.setColorAt(1, QColor("#0a0c10"))
    p.setPen(Qt.PenStyle.NoPen); p.setBrush(g); p.drawPath(path)
    p.save(); p.setClipPath(path)
    sh = QLinearGradient(box.topLeft(), QPointF(box.left(), box.center().y())); sh.setColorAt(0, QColor(255, 255, 255, 46)); sh.setColorAt(1, QColor(255, 255, 255, 0))
    p.setBrush(sh); p.drawRect(QRectF(box.left(), box.top(), box.width(), box.height() / 2)); p.restore()
    p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor("#3d4552"), 1)); p.drawPath(path)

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
