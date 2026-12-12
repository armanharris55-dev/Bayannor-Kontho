import os
from PyQt6.QtCore import Qt, QRectF, QRect
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import QWidget
from .theme import *
from ..keyboard.layout import ROWS, effective
from ..settings import DATA

class LayoutChart(QWidget):
    """Shows what every key types in Unicode Bangla mode (normal / Shift / Right Alt)."""
    def __init__(s, cfg=None):
        super().__init__(); s.cfg = cfg or {}; s.setWindowTitle("July 36 - Keyboard chart"); s.setWindowIcon(app_icon()[0]); s.resize(1000, 470); s._load()
    def _load(s): s.lay = effective(os.path.join(DATA, "layout.json"), s.cfg.get("layout", "bijoy"))
    def showEvent(s, e): s._load(); super().showEvent(e)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(s.rect(), QColor("#f6f9f7")); K = 66
        p.setPen(INK); p.setFont(font(SANS, 15, True)); p.drawText(QRectF(18, 10, 960, 26), Qt.AlignmentFlag.AlignVCenter, "Bangla typing: big letter = the key, red = with Shift, grey = with Right Alt (AltGr), small = the English key")
        for r, (chars, scs) in enumerate(ROWS):
            x0 = 18 + [0, 34, 52, 78][r]; y = 48 + r * (K + 8)
            for i, (ch, sc) in enumerate(zip(chars, scs)):
                rc = QRectF(x0 + i * (K + 6), y, K, K); p.setBrush(WHITE); p.setPen(QPen(LINE, 1)); p.drawRoundedRect(rc, 8, 8)
                n, sh, a3, a4 = s.lay.get(sc, ("", "", "", ""))
                p.setPen(QColor("#8a9a8e")); p.setFont(font(MONO, 11)); p.drawText(QRectF(rc.x() + 6, rc.y() + 3, 24, 16), Qt.AlignmentFlag.AlignLeft, ch.upper() if ch.isalpha() else ch)
                p.setPen(INK); p.setFont(font(SANS, 24, True)); p.drawText(QRectF(rc.x(), rc.y() + 14, K - 6, K - 20), Qt.AlignmentFlag.AlignCenter, n)
                p.setPen(RED); p.setFont(font(SANS, 15, True)); p.drawText(QRectF(rc.x(), rc.y() + 3, K - 7, 22), Qt.AlignmentFlag.AlignRight, sh)
                p.setPen(MUTED); p.setFont(font(SANS, 14)); p.drawText(QRectF(rc.x(), rc.y() + K - 23, K - 7, 20), Qt.AlignmentFlag.AlignRight, a3)
        p.setPen(INK); p.setFont(font(SANS, 13)); p.drawText(QRectF(18, 48 + 4 * (K + 8) + 4, 960, 70), Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            "Bijoy order: type ি ে ৈ before the consonant. Conjunct = consonant + ্ (the G key) + consonant. Reph = Shift+A (র্) before the consonant. A kar at the start of a word becomes the whole vowel (ি = ই). "
            "Ctrl and Alt shortcuts are never touched. Want a key somewhere else? Settings, Typing, Edit the key layout file.")
