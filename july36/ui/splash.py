"""Start-up window, drawn in code (no picture needed): dark green board with drifting Bangla and English letters,
a cream card with the name, a segmented progress bar, and the credits underneath. Texts follow the app language."""
import math, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPainterPath, QGuiApplication, QLinearGradient, QPen, QFontMetricsF
from PyQt6.QtWidgets import QWidget
from .theme import SANS, font
from .. import i18n, VERSION, BRAND, COMPANY

SERIF = ["Georgia", "Cambria", "Noto Serif", "DejaVu Serif", "Nirmala UI", "serif"]
BG1, BG2, CARD, INK, RED, GOLD, SHADOW = QColor("#1c3a29"), QColor("#2e4f3b"), QColor("#f2e8c9"), QColor("#16422a"), QColor("#c0392b"), QColor("#d4912a"), QColor("#0e2418")
GLYPHS = "কখগঘঙচছজঝটঠডঢণতথদধনপফবভমযরলশষসহঅআইঈউএঐওঔ" + "ABCDEFGHIJKLMNOPQRSTUVWXYZabdegkmnrstuy"
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class Splash(QWidget):
    skipped = pyqtSignal(); closed = pyqtSignal()
    def __init__(s, first_run=False):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.target, s.disp, s.text, s.t0, s.leaving, s.t_leave = 0.0, 0.0, i18n.t("Starting…"), time.time(), False, 0.0
        scr = QGuiApplication.primaryScreen().availableGeometry(); w = int(min(720, scr.width() * 0.6)); s.resize(w, int(w * 0.62)); s.move(scr.center() - s.rect().center()); s.setWindowTitle(BRAND)
        r = random.Random(36); s.bits = [(r.choice(GLYPHS), r.random(), r.random(), 0.16 + r.random() * 0.34, r.random() * 6.28, 0.05 + r.random() * 0.07, r.uniform(-14, 14)) for _ in range(26)]
        s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.tm.start(33); s.show()
    def progress(s, pct, text=None):
        s.target = max(0.0, min(100.0, float(pct)))
        if text: s.text = i18n.t(text)
    def finish(s):
        if not s.leaving: s.leaving, s.t_leave = True, time.time()
    def _tick(s):
        s.disp += (s.target - s.disp) * 0.12
        if s.leaving and time.time() - s.t_leave > 0.32: s.tm.stop(); s.hide(); s.closed.emit(); s.deleteLater(); return
        s.update()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.skipped.emit()
    def mousePressEvent(s, e): s.setFocus()
    def paintEvent(s, e):
        W, H = s.width(), s.height(); k = W / 720.0; t = time.time() - s.t0; p = QPainter(s)
        for h in (QPainter.RenderHint.Antialiasing, QPainter.RenderHint.TextAntialiasing, QPainter.RenderHint.SmoothPixmapTransform): p.setRenderHint(h)
        a = ease(t / 0.4)
        if s.leaving: a *= 1.0 - ease((time.time() - s.t_leave) / 0.3)
        p.setOpacity(a); board = QPainterPath(); board.addRoundedRect(QRectF(0.5, 0.5, W - 1, H - 1), 20 * k, 20 * k); p.setClipPath(board)
        g = QLinearGradient(0, 0, W * 0.4, H); g.setColorAt(0, BG1); g.setColorAt(1, BG2); p.fillRect(s.rect(), g)
        for ch, fx, fy, fs, ph, al, rot in s.bits:                                                    # drifting letters
            c = QColor(236, 244, 226); c.setAlphaF(al * (0.8 + 0.2 * math.sin(t * 0.9 + ph))); p.setPen(c); p.setFont(font(SERIF, 70 * k * (0.6 + fs * 2.6), True))
            p.save(); p.translate(fx * W + math.sin(t * 0.35 + ph) * 12 * k, fy * H + math.cos(t * 0.28 + ph) * 10 * k - ((t * 6 * fs) % 12) * k); p.rotate(rot + math.sin(t * 0.3 + ph) * 3)
            p.drawText(QRectF(-120 * k, -120 * k, 240 * k, 240 * k), Qt.AlignmentFlag.AlignCenter, ch); p.restore()
        cw, ch_ = 468 * k, 214 * k; cx, cy = (W - cw) / 2, 74 * k; card = QRectF(cx, cy, cw, ch_); off = 9 * k
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(SHADOW); p.drawRoundedRect(card.translated(off, off), 6 * k, 6 * k)                                 # hard offset shadow
        p.setBrush(CARD); p.setPen(QPen(QColor("#14301f"), 2.2 * k)); p.drawRoundedRect(card, 6 * k, 6 * k)
        p.setPen(RED); p.setFont(font(SERIF, 26 * k, True)); p.drawText(QRectF(cx + 14 * k, cy + 6 * k, 48 * k, 38 * k), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "ক")
        p.setPen(GOLD); p.drawText(QRectF(cx + cw - 62 * k, cy + 6 * k, 48 * k, 38 * k), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "অ")
        p.setPen(RED); p.setFont(font(SERIF, 10.5 * k, False, False, 2.6 * k)); p.drawText(QRectF(cx, cy + 16 * k, cw, 18 * k), Qt.AlignmentFlag.AlignCenter, i18n.t("VOICE TYPING · EST. 2026"))
        p.setPen(INK); p.setFont(font(SERIF, 66 * k, True)); p.drawText(QRectF(cx, cy + 32 * k, cw, 84 * k), Qt.AlignmentFlag.AlignCenter, BRAND)
        p.setPen(QPen(RED, 2.4 * k, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); sw = QPainterPath(); sw.moveTo(cx + cw * 0.3, cy + 117 * k); sw.quadTo(cx + cw * 0.5, cy + 124 * k, cx + cw * 0.7, cy + 117 * k); p.drawPath(sw)
        p.setPen(INK); p.setFont(font(SERIF, 14.5 * k, False, True)); p.drawText(QRectF(cx, cy + 126 * k, cw, 26 * k), Qt.AlignmentFlag.AlignCenter, i18n.t("Speak in any tongue. Watch it type."))
        bx, by, bw, bh, n, gap = cx + 38 * k, cy + 168 * k, cw - 76 * k, 14 * k, 10, 4 * k; sgw = (bw - gap * (n - 1)) / n; f = s.disp / 100.0 * n
        for i in range(n):
            r = QRectF(bx + i * (sgw + gap), by, sgw, bh); part = max(0.0, min(1.0, f - i)); p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(22, 66, 42, 90), 1.2 * k)); p.drawRoundedRect(r, 3 * k, 3 * k)
            if part > 0: p.setPen(Qt.PenStyle.NoPen); p.setBrush(INK); p.drawRoundedRect(QRectF(r.x(), r.y(), max(4 * k, r.width() * part), r.height()), 3 * k, 3 * k)
        p.setPen(QColor(22, 66, 42, 190)); p.setFont(font(SANS, 10.5 * k)); p.drawText(QRectF(bx, by + bh + 4 * k, bw * 0.75, 16 * k), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, s.text)
        p.drawText(QRectF(bx + bw * 0.75, by + bh + 4 * k, bw * 0.25, 16 * k), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, i18n.digits(f"{int(s.disp)}%"))
        fy = cy + ch_ + off + 40 * k; c = QColor(242, 232, 201, 215); p.setPen(c); p.setFont(font(SANS, 11.5 * k, False, False, 0.8 * k))
        bits = [f"{i18n.t('Powered by')} {COMPANY.replace(' ', '')}°", f"{i18n.t('Developed by')} {i18n.t('Arman')}", f"{i18n.t('Version')} {i18n.digits(VERSION)}"]
        p.drawText(QRectF(0, fy, W, 22 * k), Qt.AlignmentFlag.AlignCenter, "      ·      ".join(bits))
        p.setPen(QColor(242, 232, 201, 90)); p.setFont(font(SERIF, 12 * k, False, True)); p.drawText(QRectF(0, fy + 24 * k, W, 20 * k), Qt.AlignmentFlag.AlignCenter, "ক · খ · গ   A · B · C")
