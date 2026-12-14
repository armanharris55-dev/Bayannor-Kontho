"""Draws the Bayannor Kontho logo -> assets/logo.png (512x512, transparent). Run:  python tools/make_logo.py
Theme: the July uprising: flag green + red disc, a stencil '36', protest-paint drips. Replace assets/logo.png with your own artwork any time."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QImage, QPainter, QColor, QFont, QPen, QBrush, QLinearGradient, QPainterPath, QGuiApplication
app = QGuiApplication(sys.argv)
S = 512; im = QImage(S, S, QImage.Format.Format_ARGB32); im.fill(Qt.GlobalColor.transparent)
p = QPainter(im); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
# badge
bg = QLinearGradient(0, 0, 0, S); bg.setColorAt(0, QColor("#0a5c43")); bg.setColorAt(1, QColor("#06382a"))
path = QPainterPath(); path.addRoundedRect(QRectF(12, 12, S - 24, S - 24), 96, 96); p.fillPath(path, QBrush(bg))
p.setPen(QPen(QColor("#f3e8cb"), 6)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRoundedRect(QRectF(30, 30, S - 60, S - 60), 80, 80)
# red disc with paint drips
red = QColor("#d6202f"); cx, cy, r = 256, 208, 148
p.setPen(Qt.PenStyle.NoPen); p.setBrush(red)
for dx, ln, w in ((-84, 30, 26), (-22, 50, 30), (46, 22, 24), (100, 38, 26)):
    x = cx + dx; p.drawRoundedRect(QRectF(x - w / 2, cy + r - 60, w, 60 + ln), w / 2, w / 2)
p.drawEllipse(QPointF(cx, cy), r, r)
hl = QColor(255, 255, 255, 22); p.setBrush(hl); p.drawEllipse(QPointF(cx - 46, cy - 62), 62, 40)       # soft highlight
# stencil 36
f = QFont(); f.setFamilies(["Impact", "Arial Black", "DejaVu Sans"]); f.setPixelSize(204); f.setBold(True); p.setFont(f)
p.setPen(QColor("#f3e8cb")); p.drawText(QRectF(cx - 150, cy - 108, 300, 216), Qt.AlignmentFlag.AlignCenter, "36")
# JULY
f2 = QFont(); f2.setFamilies(["Arial", "DejaVu Sans"]); f2.setPixelSize(58); f2.setBold(True); f2.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 20); p.setFont(f2)
p.setPen(QColor("#f3e8cb")); p.drawText(QRectF(0, 418, S, 70), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter, "JULY")
p.end()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.png"); im.save(os.path.normpath(out)); print("saved", os.path.normpath(out))
