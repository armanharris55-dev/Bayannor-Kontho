import math, os
from PyQt6.QtCore import Qt, QPointF, QRectF, QRect
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QIcon, QBrush

BG, DARK, LIGHT, WHITE = QColor("#dfe6d0"), QColor("#123d1e"), QColor("#d9eec3"), QColor("#ffffff")
CREAM, RED, MUSTARD, MUTED = QColor("#f3e8cb"), QColor("#b5432a"), QColor("#c99a2e"), QColor("#4a6650")
SERIF = ["Georgia", "Palatino Linotype", "DejaVu Serif", "serif"]
MONO = ["Consolas", "Courier New", "DejaVu Sans Mono", "monospace"]
SANS = ["Segoe UI", "Nirmala UI", "FreeSans", "DejaVu Sans", "sans-serif"]       # Latin = Segoe UI, Bangla falls back to Nirmala UI

def font(families, px, bold=False, italic=False, spacing=0.0):
    f = QFont(); f.setFamilies(families); f.setPixelSize(int(px)); f.setBold(bold); f.setItalic(italic)
    if spacing: f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    return f

def hard_box(p, r, fill, off=5, border=DARK):
    """Square box with the vintage hard offset shadow."""
    p.fillRect(r.translated(off, off), DARK); p.fillRect(r, fill)
    p.setPen(QPen(border, 1)); p.drawRect(r.adjusted(0, 0, -1, -1))

def soft_card(p, r, radius=10, fill=WHITE, border=QColor("#d4ddc9"), blur=9, alpha=46):
    """Modern rounded card with a soft drop shadow (replaces the old hard offset shadow)."""
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(blur, 0, -1):
        c = QColor(14, 40, 22, int(alpha * (1 - i / (blur + 1)) ** 2 * 0.55)); p.setBrush(c)
        p.drawRoundedRect(QRectF(r).adjusted(-i, -i + 2, i, i + 2), radius + i, radius + i)
    p.setBrush(fill); p.setPen(QPen(border, 1)); p.drawRoundedRect(QRectF(r).adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)

def pen(c, w=2): 
    q = QPen(c, w); q.setCapStyle(Qt.PenCapStyle.RoundCap); q.setJoinStyle(Qt.PenJoinStyle.RoundJoin); return q

def icon_mic(p, cx, cy, s, c):
    p.setPen(pen(c, max(1.5, s / 11))); p.setBrush(Qt.BrushStyle.NoBrush)
    w, h = s * 0.34, s * 0.55
    p.drawRoundedRect(QRectF(cx - w / 2, cy - s / 2, w, h), w / 2, w / 2)
    p.drawArc(QRectF(cx - s * 0.3, cy - s * 0.22, s * 0.6, s * 0.5), 180 * 16, 180 * 16)
    p.drawLine(QPointF(cx, cy + s * 0.28), QPointF(cx, cy + s * 0.46)); p.drawLine(QPointF(cx - s * 0.15, cy + s * 0.46), QPointF(cx + s * 0.15, cy + s * 0.46))

def icon_gear(p, cx, cy, s, c):
    p.save(); p.translate(cx, cy); r = s * 0.46
    p.setPen(pen(c, max(1.5, s / 10))); p.setBrush(Qt.BrushStyle.NoBrush)
    for _ in range(8): p.rotate(45); p.drawLine(QPointF(0, -r * 0.78), QPointF(0, -r))
    p.drawEllipse(QPointF(0, 0), r * 0.68, r * 0.68); p.drawEllipse(QPointF(0, 0), r * 0.27, r * 0.27); p.restore()

def icon_chevron(p, cx, cy, s, c, d="right"):
    p.setPen(pen(c, max(1.8, s / 9))); k = s * 0.22
    pts = {"right": [(-k, -2 * k), (k, 0), (-k, 2 * k)], "left": [(k, -2 * k), (-k, 0), (k, 2 * k)],
           "up": [(-2 * k, k), (0, -k), (2 * k, k)], "down": [(-2 * k, -k), (0, k), (2 * k, -k)]}[d]
    p.drawPolyline([QPointF(cx + x, cy + y) for x, y in pts])

def icon_clock(p, cx, cy, s, c):
    p.setPen(pen(c, max(1.5, s / 11))); p.setBrush(Qt.BrushStyle.NoBrush); r = s * 0.44
    p.drawEllipse(QPointF(cx, cy), r, r); p.drawLine(QPointF(cx, cy), QPointF(cx, cy - r * 0.62)); p.drawLine(QPointF(cx, cy), QPointF(cx + r * 0.5, cy + r * 0.25))

def icon_translate(p, cx, cy, s, c):
    p.setPen(c); p.setFont(font(SANS, s * 0.62, True)); p.drawText(QRectF(cx - s * 0.62, cy - s * 0.52, s * 0.8, s * 0.9), Qt.AlignmentFlag.AlignCenter, "ক")
    p.setFont(font(SANS, s * 0.55, True)); p.drawText(QRectF(cx - s * 0.05, cy - s * 0.05, s * 0.8, s * 0.7), Qt.AlignmentFlag.AlignCenter, "A")

def logo_pixmap():
    """assets/logo.png (the owner's brand logo, ideally square, transparent PNG) or None."""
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
    p.setBrush(DARK); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(8, 8, 240, 240, 44, 44)
    p.setPen(CREAM); p.setFont(font(SANS, 170, True)); p.drawText(QRectF(0, 0, 256, 256), Qt.AlignmentFlag.AlignCenter, "ক"); p.end()
    return QIcon(pm), pm

def asset(name):
    from ..settings import ASSETS
    return os.path.join(ASSETS, name)
