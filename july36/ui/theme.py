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

def shadow(p, box, radius, size=10, strength=34, dy=3):
    """Soft drop shadow under a rounded box (painted as stacked translucent rounded rectangles)."""
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(size, 0, -1):
        a = int(strength * (1 - i / (size + 1)) ** 2.2 / 3.2); c = QColor(8, 30, 15, a); p.setBrush(c)
        p.drawRoundedRect(QRectF(box).adjusted(-i, -i + dy, i, i + dy), radius + i, radius + i)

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
    p.setPen(WHITE); p.setFont(font(SANS, 120, True)); p.drawText(QRectF(0, 0, 256, 256), Qt.AlignmentFlag.AlignCenter, "36"); p.end()
    return QIcon(pm), pm
