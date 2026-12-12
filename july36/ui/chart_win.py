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
    def _phon_paint(s):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(s.rect(), QColor("#f6f9f7"))
        p.setPen(INK); p.setFont(font(SANS, 16, True)); p.drawText(QRectF(18, 10, 960, 28), Qt.AlignmentFlag.AlignVCenter, "Banglish: type English letters, Bangla appears")
        rows = [("ami", "আমি"), ("bangla", "বাংলা"), ("kothay", "কথায়"), ("kolom", "কলম"), ("bhalo", "ভালো"), ("kormo", "কর্ম"), ("prem", "প্রেম"), ("shikkha", "শিক্ষা")]
        for i, (a, b) in enumerate(rows):
            x = 18 + (i % 4) * 242; y = 50 + (i // 4) * 62; p.setBrush(WHITE); p.setPen(QPen(LINE, 1)); p.drawRoundedRect(QRectF(x, y, 230, 52), 8, 8)
            p.setPen(MUTED); p.setFont(font(MONO, 13)); p.drawText(QRectF(x + 12, y, 100, 52), Qt.AlignmentFlag.AlignVCenter, a)
            p.setPen(INK); p.setFont(font(SANS, 22, True)); p.drawText(QRectF(x + 100, y, 120, 52), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, b)
        p.setPen(INK); p.setFont(font(SANS, 13))
        p.drawText(QRectF(18, 190, 960, 260), Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            "Vowels: a আ/া   i ই/ি   ii or I ঈ/ী   u উ/ু   uu or U ঊ/ূ   e এ/ে   oi ঐ/ৈ   ou ঔ/ৌ   O ও/ো   rri ঋ/ৃ   A অ্যা\n"
            "Consonants: k ক  kh খ  g গ  gh ঘ  Ng ঙ  c চ  ch ছ  j জ  jh ঝ  NG ঞ  T ট  Th ঠ  D ড  Dh ঢ  N ণ  t ত  th থ  d দ  dh ধ  n ন  p প  ph/f ফ  b ব  bh/v ভ  m ম  z য  r র  l ল  sh/S শ  Sh ষ  s স  h হ  R ড়  Rh ঢ়  y য়  GG জ্ঞ  kkh ক্ষ\n"
            "Signs: ng ং   ^ ঁ   H ঃ   t`` ৎ   ,, ্ (hasanta)   . ।   $ ৳   digits become ০১২৩৪৫৬৭৮৯\n"
            "Small o inside a word is silent (kolom = কলম); at the end of a word after one consonant it is ো (bhalo = ভালো). Capital O always gives ো.\n"
            "Consonants joined by typing them together make a conjunct (kt = ক্ত, bondhu = বন্ধু). A word typed in CAPITALS is read as small letters (AMI = আমি). Space, Enter or a mouse click ends the word; Backspace edits it.")
    def showEvent(s, e): s._load(); super().showEvent(e)
    def paintEvent(s, e):
        if s.cfg.get("layout") == "banglish": return s._phon_paint()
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
