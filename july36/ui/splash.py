"""Animated start-up window (centred, not full screen): fade-in, floating letters of many scripts, pulsing logo,
shimmering progress bar. On the very first launch it also cycles a welcome word in several languages."""
import math, os, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QPixmap, QColor, QPen, QGuiApplication
from PyQt6.QtWidgets import QWidget
from .theme import *
from .. import VERSION, BRAND

GLYPHS = ["ক", "অ", "ম", "ধ", "ع", "अ", "க", "A", "36", "ম্ম", "ж", "字", "ന", "ა", "ᚠ", "ਹ"]
WELCOME = ["স্বাগতম", "Welcome", "स्वागत है", "مرحبا", "வரவேற்கிறோம்", "ようこそ", "Bienvenue", "Bienvenido"]
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class Splash(QWidget):
    skipped = pyqtSignal(); closed = pyqtSignal()
    def __init__(s, first_run=False):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.first, s.target, s.disp, s.text, s.t0, s.leaving, s.t_leave = first_run, 0.0, 0.0, "Starting…", time.time(), False, 0.0
        path = asset("background.jpg"); s.bg = QPixmap(path) if os.path.isfile(path) else None; s.logo = logo_pixmap() or app_icon()[1]
        rnd = random.Random(7); s.parts = [dict(g=rnd.choice(GLYPHS), x=rnd.random(), y=rnd.random(), sz=rnd.uniform(40, 130), vx=rnd.uniform(-.012, .012), vy=rnd.uniform(-.02, -.006), ph=rnd.random() * 6.3) for _ in range(15)]
        scr = QGuiApplication.primaryScreen().geometry(); s.resize(780, 520); s.move(scr.center() - s.rect().center())
        s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.tm.start(33); s.show()
    def progress(s, pct, text=None):
        s.target = max(0.0, min(100.0, float(pct)))
        if text: s.text = text
    def finish(s):
        if not s.leaving: s.leaving, s.t_leave = True, time.time()
    def _tick(s):
        s.disp += (s.target - s.disp) * 0.14
        for q in s.parts: q["x"] = (q["x"] + q["vx"] * 0.033) % 1.0; q["y"] = (q["y"] + q["vy"] * 0.033) % 1.0
        if s.leaving and time.time() - s.t_leave > 0.32: s.tm.stop(); s.hide(); s.closed.emit(); s.deleteLater(); return
        s.update()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.skipped.emit()
    def mousePressEvent(s, e): s.setFocus()
    def paintEvent(s, e):
        t = time.time() - s.t0; W, H = s.width(), s.height(); p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        fade_out = 1.0 - ease((time.time() - s.t_leave) / 0.3) if s.leaving else 1.0; p.setOpacity(fade_out)
        p.fillRect(s.rect(), QColor("#1f4a33"))
        if s.bg and not s.bg.isNull():
            k = max(W / s.bg.width(), H / s.bg.height()); w, h = s.bg.width() * k, s.bg.height() * k; p.drawPixmap(QRectF((W - w) / 2, (H - h) / 2, w, h), s.bg, QRectF(s.bg.rect()))
        for q in s.parts:                                                          # floating letters, gently breathing
            a = 26 + 18 * math.sin(t * .8 + q["ph"]); p.setPen(QColor(120, 190, 140, int(a))); p.setFont(font(SANS, q["sz"], True))
            p.drawText(QRectF(q["x"] * W - 80, q["y"] * H - 80, 160, 160), Qt.AlignmentFlag.AlignCenter, q["g"])
        p.setPen(QPen(DARK, 4)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRect(s.rect().adjusted(1, 1, -2, -2))
        # card enters with a soft rise
        e1 = ease(t / 0.55); cw, ch = 600, 400; cx, cy = (W - cw) / 2, (H - ch) / 2 + (1 - e1) * 26; p.setOpacity(fade_out * e1)
        card = QRectF(cx, cy, cw, ch); p.fillRect(card.translated(8, 8), DARK); p.fillRect(card, CREAM)
        p.setPen(QPen(DARK, 3)); p.drawRect(card.adjusted(10, 10, -10, -10)); p.setPen(QPen(DARK, 1)); p.drawRect(card.adjusted(16, 16, -16, -16))
        p.setPen(RED); p.setFont(font(MONO, 12, spacing=5)); p.drawText(QRectF(cx, cy + 26, cw, 22), Qt.AlignmentFlag.AlignCenter, "VOICE TYPING · EST. 2026")
        pulse = 1.0 + 0.035 * math.sin(t * 3.2); ls = 82 * pulse                                                         # logo pulses
        p.drawPixmap(QRectF(cx + (cw - ls) / 2, cy + 54 + (82 - ls) / 2, ls, ls), s.logo, QRectF(s.logo.rect()))
        p.setPen(DARK); p.setFont(font(SANS, 54, True)); p.drawText(QRectF(cx, cy + 138, cw, 76), Qt.AlignmentFlag.AlignCenter, BRAND)
        lw = 150 * ease((t - 0.3) / 0.6); y = cy + 222; p.setPen(QPen(RED, 2)); p.drawLine(QPointF(cx + cw / 2 - lw, y), QPointF(cx + cw / 2 - 14, y)); p.drawLine(QPointF(cx + cw / 2 + 14, y), QPointF(cx + cw / 2 + lw, y))
        p.setPen(RED); p.setFont(font(SANS, 12, True)); p.drawText(QRectF(cx, y - 10, cw, 20), Qt.AlignmentFlag.AlignCenter, "✦")
        p.setPen(DARK); p.setFont(font(SERIF, 19, italic=True)); p.drawText(QRectF(cx, y + 10, cw, 34), Qt.AlignmentFlag.AlignCenter, "Speak in any tongue. Watch it type.")
        if s.first:                                                                                                        # first launch: welcome in many languages
            i = int(t / 1.0) % len(WELCOME); ph = (t % 1.0); a = min(1.0, ph / 0.2, (1 - ph) / 0.2) if ph < 1 else 1
            p.setOpacity(fade_out * e1 * max(0.0, a)); p.setPen(MUTED); p.setFont(font(SANS, 17, True)); p.drawText(QRectF(cx, y + 42, cw, 30), Qt.AlignmentFlag.AlignCenter, WELCOME[i]); p.setOpacity(fade_out * e1)
        bx, by, bw, bh = cx + 88, cy + ch - 98, cw - 176, 26; p.setPen(QPen(DARK, 2)); p.drawRect(QRectF(bx, by, bw, bh)); n, gap = 10, 5; segw = (bw - 8 - gap * (n - 1)) / n
        filled = s.disp / 10.0
        for i in range(n):
            on = max(0.0, min(1.0, filled - i)); r = QRectF(bx + 4 + i * (segw + gap), by + 4, segw, bh - 8); p.fillRect(r, QColor("#ddd0aa"))
            if on > 0: p.fillRect(QRectF(r.x(), r.y(), r.width() * on, r.height()), DARK)
        sh = (t * 7) % (n + 6) - 3                                                                                         # shimmer travelling along the bar
        for i in range(n):
            d = abs(i + 0.5 - sh)
            if d < 1.6 and i < filled: p.fillRect(QRectF(bx + 4 + i * (segw + gap), by + 4, segw, bh - 8), QColor(255, 255, 255, int(70 * (1 - d / 1.6))))
        p.setPen(DARK); p.setFont(font(SERIF, 14)); p.drawText(QRectF(bx, by + bh + 4, bw - 70, 22), Qt.AlignmentFlag.AlignVCenter, s.text)
        p.drawText(QRectF(bx + bw - 70, by + bh + 4, 70, 22), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{int(s.disp)}%")
        p.setFont(font(MONO, 11, spacing=3)); p.setPen(MUTED); p.drawText(QRectF(cx, cy + ch - 40, cw, 22), Qt.AlignmentFlag.AlignCenter, f"POSSIFY 360 · OFFLINE · v{VERSION}")
