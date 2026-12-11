import os
from PyQt6.QtCore import Qt, QRectF, QRect
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import QWidget
from .theme import *
from ..keyboard.layout import ROWS, effective
from ..settings import DATA

class LayoutChart(QWidget):
    """Shows what every key types in Unicode Bangla mode (normal / Shift / Right-Alt)."""
    def __init__(s):
        super().__init__(); s.setWindowTitle("জুলাই 36 — Bangla keyboard chart (Unicode mode)"); s.setWindowIcon(app_icon()[0]); s.resize(980, 430); s.lay = effective(os.path.join(DATA, "layout.json"))
    def showEvent(s, e): s.lay = effective(os.path.join(DATA, "layout.json")); super().showEvent(e)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(s.rect(), QColor("#f4f7ec")); K = 66
        p.setPen(DARK); p.setFont(font(SANS, 14, True)); p.drawText(QRectF(16, 8, 940, 26), Qt.AlignmentFlag.AlignVCenter, "Unicode Bangla typing: big letter = key, upper-right = Shift, lower-right = Right Alt (AltGr), gray = the English key")
        for r, (chars, scs) in enumerate(ROWS):
            x0 = 16 + [0, 34, 52, 78][r]; y = 44 + r * (K + 8)
            for i, (ch, sc) in enumerate(zip(chars, scs)):
                rc = QRect(x0 + i * (K + 6), y, K, K); p.fillRect(rc, WHITE); p.setPen(QPen(DARK, 1)); p.drawRect(rc)
                n, sh, a3, a4 = s.lay.get(sc, ("", "", "", ""))
                p.setPen(QColor("#8a9a8a")); p.setFont(font(MONO, 11)); p.drawText(QRectF(rc.x() + 4, rc.y() + 2, 24, 16), Qt.AlignmentFlag.AlignLeft, ch.upper() if ch.isalpha() else ch)
                p.setPen(DARK); p.setFont(font(SANS, 24, True)); p.drawText(QRectF(rc.x(), rc.y() + 14, K - 6, K - 20), Qt.AlignmentFlag.AlignCenter, n)
                p.setPen(RED); p.setFont(font(SANS, 15, True)); p.drawText(QRectF(rc.x(), rc.y() + 2, K - 5, 22), Qt.AlignmentFlag.AlignRight, sh)
                p.setPen(MUTED); p.setFont(font(SANS, 14)); p.drawText(QRectF(rc.x(), rc.y() + K - 22, K - 5, 20), Qt.AlignmentFlag.AlignRight, a3)
        p.setPen(DARK); p.setFont(font(SANS, 13)); p.drawText(QRectF(16, 44 + 4 * (K + 8) + 2, 940, 40), Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            "Order: type the consonant first, then the kar sign (Unicode order). Conjunct = consonant + ্ (the G key) + consonant. Reph = র + ্ + consonant. Ctrl / Alt shortcuts are never touched. Different key positions than you are used to? Settings ▸ \"Edit key layout file\".")
