import os, random
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPixmap, QColor, QPen, QGuiApplication
from PyQt6.QtWidgets import QWidget
from .theme import *
from .. import VERSION

LETTERS = [("ক", RED, 54, (-.43, -.40), 0), ("A", DARK, 30, (-.36, -.30), 0), ("अ", MUSTARD, 54, (.40, -.40), 0), ("ع", DARK, 34, (.32, -.28), 0),
           ("க", MUSTARD, 52, (-.435, .20), 0), ("ᴝ", RED, 44, (.43, .20), 0)]

class Splash(QWidget):
    skipped = pyqtSignal()
    def __init__(s, fullscreen=False):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.pct, s.text, s.bg = 0, "Starting…", None
        path = asset("background.jpg")
        s.have_bg = os.path.isfile(path)
        if s.have_bg: s.bg = QPixmap(path)
        scr = QGuiApplication.primaryScreen().geometry()
        if fullscreen: s.setGeometry(scr)
        else: s.resize(780, 520); s.move(scr.center() - s.rect().center())
        s.show()
    def progress(s, pct, text=None):
        s.pct = max(0, min(100, int(pct)))
        if text: s.text = text
        s.update()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.skipped.emit()
    def mousePressEvent(s, e): s.setFocus()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); W, H = s.width(), s.height()
        p.fillRect(s.rect(), QColor("#2c4b36"))
        if s.bg and not s.bg.isNull():
            k = max(W / s.bg.width(), H / s.bg.height()); w, h = s.bg.width() * k, s.bg.height() * k
            p.drawPixmap(QRectF((W - w) / 2, (H - h) / 2, w, h), s.bg, QRectF(s.bg.rect()))
        cw, ch = min(600, W - 60), min(400, H - 60); cx, cy = (W - cw) // 2, (H - ch) // 2; card = QRectF(cx, cy, cw, ch)
        if not s.have_bg:
            p.setPen(QPen(QColor("#a9bfa9"), 1, Qt.PenStyle.DashLine)); p.setFont(font(MONO, 11, spacing=1.5))
            p.drawRect(QRectF(W / 2 - 160, cy - 46, 320, 26)); p.drawText(QRectF(W / 2 - 160, cy - 46, 320, 26), Qt.AlignmentFlag.AlignCenter, "YOUR BACKGROUND PICTURE GOES HERE")
        p.setPen(QPen(DARK, 4)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRect(s.rect().adjusted(1, 1, -2, -2))
        p.fillRect(card.translated(8, 8), DARK); p.fillRect(card, CREAM)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(DARK, 3)); p.drawRect(card.adjusted(10, 10, -10, -10)); p.setPen(QPen(DARK, 1)); p.drawRect(card.adjusted(16, 16, -16, -16))
        for g, col, sz, (fx, fy), rot in LETTERS:
            p.save(); p.translate(card.center().x() + fx * cw, card.center().y() + fy * ch); p.rotate(rot); p.setPen(col); p.setFont(font(SANS, sz * cw / 600, True))
            p.drawText(QRectF(-40, -40, 80, 80), Qt.AlignmentFlag.AlignCenter, g); p.restore()
        p.setPen(RED); p.setFont(font(MONO, 13, spacing=5)); p.drawText(QRectF(cx, cy + 34, cw, 24), Qt.AlignmentFlag.AlignCenter, "VOICE TYPING · EST. 2026")
        p.setPen(DARK); p.setFont(font(SERIF, 104 * cw / 600, True)); p.drawText(QRectF(cx, cy + 56, cw, 130), Qt.AlignmentFlag.AlignCenter, "Kotha")
        y = cy + 196; p.setPen(QPen(RED, 1)); p.drawLine(QPointF(cx + 150, y), QPointF(cx + cw / 2 - 16, y)); p.drawLine(QPointF(cx + cw / 2 + 16, y), QPointF(cx + cw - 150, y))
        p.setPen(RED); p.setFont(font(SANS, 14, True)); p.drawText(QRectF(cx, y - 11, cw, 22), Qt.AlignmentFlag.AlignCenter, "✦")
        p.setPen(DARK); p.setFont(font(SERIF, 21, italic=True)); p.drawText(QRectF(cx, y + 14, cw, 40), Qt.AlignmentFlag.AlignCenter, "Speak in any tongue. Watch it type.")
        bx, by, bw, bh = cx + 88, cy + ch - 128, cw - 176, 28; p.setPen(QPen(DARK, 2)); p.drawRect(QRectF(bx, by, bw, bh))
        n, gap = 10, 5; segw = (bw - 8 - gap * (n - 1)) / n
        for i in range(n):
            on = i < round(s.pct / 10)
            p.fillRect(QRectF(bx + 4 + i * (segw + gap), by + 4, segw, bh - 8), DARK if on else QColor("#ddd0aa"))
        p.setPen(DARK); p.setFont(font(SERIF, 15)); p.drawText(QRectF(bx, by + bh + 4, bw - 70, 24), Qt.AlignmentFlag.AlignVCenter, s.text)
        p.drawText(QRectF(bx + bw - 70, by + bh + 4, 70, 24), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{s.pct}%")
        p.setFont(font(MONO, 12, spacing=3)); p.setPen(MUTED); p.drawText(QRectF(cx, cy + ch - 44, cw, 24), Qt.AlignmentFlag.AlignCenter, f"POSSIFY 360 · OFFLINE · v{VERSION}")
