"""Start-up window = your illustration (assets/splash.jpg) with a live progress bar and version on top.
Centred (not full screen), rounded corners, fades in, slowly settles, bar shimmers. Replace assets/splash.jpg to change the artwork
(keep the same layout: bar in the lower middle, footer strip at the bottom)."""
import os, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QPixmap, QColor, QPen, QPainterPath, QGuiApplication, QLinearGradient
from PyQt6.QtWidgets import QWidget
from .theme import *
from .. import VERSION, BRAND

SRC_W, SRC_H, CROP = 1572.0, 872.0, 14.0                 # the picture is 1600x900; 14px white margin was trimmed
BLOCKS = [(323, 415), (421, 507), (513, 600), (605, 692), (699, 784), (790, 879), (885, 974), (978, 1063), (1070, 1155), (1161, 1251)]   # progress blocks in original pixels
BAR_Y0, BAR_Y1 = 566, 602
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class Splash(QWidget):
    skipped = pyqtSignal(); closed = pyqtSignal()
    def __init__(s, first_run=False):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.first, s.target, s.disp, s.text, s.t0, s.leaving, s.t_leave = first_run, 0.0, 0.0, "Starting…", time.time(), False, 0.0
        path = asset("splash.jpg"); s.pm = QPixmap(path) if os.path.isfile(path) else None
        scr = QGuiApplication.primaryScreen().geometry(); W = min(960, int(scr.width() * 0.62)); H = int(W * SRC_H / SRC_W); s.resize(W, H); s.move(scr.center() - s.rect().center())
        s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.tm.start(33); s.show()
    def progress(s, pct, text=None):
        s.target = max(0.0, min(100.0, float(pct)))
        if text: s.text = text
    def finish(s):
        if not s.leaving: s.leaving, s.t_leave = True, time.time()
    def _tick(s):
        s.disp += (s.target - s.disp) * 0.14
        if s.leaving and time.time() - s.t_leave > 0.32: s.tm.stop(); s.hide(); s.closed.emit(); s.deleteLater(); return
        s.update()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.skipped.emit()
    def mousePressEvent(s, e): s.setFocus()
    def paintEvent(s, e):
        t = time.time() - s.t0; W, H = s.width(), s.height(); sx = W / SRC_W; p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        fade = ease(t / 0.45) * (1.0 - ease((time.time() - s.t_leave) / 0.3) if s.leaving else 1.0); p.setOpacity(fade)
        clip = QPainterPath(); clip.addRoundedRect(QRectF(0, 0, W, H), 36 * sx, 36 * sx); p.setClipPath(clip)
        if not s.pm or s.pm.isNull():
            p.fillRect(s.rect(), QColor("#0f5132")); p.setPen(QColor("#f3e8cb")); p.setFont(font(SANS, 54, True)); p.drawText(QRectF(0, 0, W, H), Qt.AlignmentFlag.AlignCenter, BRAND); return
        z = 1.0 + 0.022 * (1 - ease(t / 1.6)); w, h = W * z, H * z; p.drawPixmap(QRectF((W - w) / 2, (H - h) / 2, w, h), s.pm, QRectF(s.pm.rect()))    # slow settle
        X = lambda x: (x - CROP) * sx * z + (W - W * z) / 2; Y = lambda y: (y - CROP) * sx * z + (H - H * z) / 2
        # footer: replace the baked-in version with the real one
        p.fillRect(QRectF(X(140), Y(817), 270 * sx * z, 46 * sx * z), QColor(253, 253, 250)); p.setPen(QColor(18, 70, 34)); p.setFont(font(SANS, 27 * sx * z, True))
        p.drawText(QRectF(X(150), Y(817), 255 * sx * z, 46 * sx * z), Qt.AlignmentFlag.AlignVCenter, f"Version: {VERSION}")
        # progress bar: repaint the 10 blocks (empty), then fill them live
        filled = s.disp / 10.0; sh = (t * 7) % 16 - 3
        for i, (a, b) in enumerate(BLOCKS):
            r = QRectF(X(a), Y(BAR_Y0), (b - a) * sx * z, (BAR_Y1 - BAR_Y0) * sx * z); g = QLinearGradient(r.topLeft(), r.bottomLeft()); g.setColorAt(0, QColor(214, 240, 184)); g.setColorAt(1, QColor(232, 247, 208))
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(g); p.drawRoundedRect(r, 6 * sx * z, 6 * sx * z)
            on = max(0.0, min(1.0, filled - i))
            if on > 0:
                fr = QRectF(r.x(), r.y(), r.width() * on, r.height()); g2 = QLinearGradient(fr.topLeft(), fr.bottomLeft()); g2.setColorAt(0, QColor(34, 148, 52)); g2.setColorAt(1, QColor(8, 104, 26))
                p.setBrush(g2); p.drawRoundedRect(fr, 6 * sx * z, 6 * sx * z)
                d = abs(i + 0.5 - sh)
                if d < 1.5: p.setBrush(QColor(255, 255, 255, int(80 * (1 - d / 1.5)))); p.drawRoundedRect(fr, 6 * sx * z, 6 * sx * z)
        p.setPen(QColor(18, 70, 34)); p.setFont(font(SANS, 17 * sx * z, True)); p.drawText(QRectF(X(318), Y(614), 700 * sx * z, 30 * sx * z), Qt.AlignmentFlag.AlignVCenter, s.text)
        p.drawText(QRectF(X(1060), Y(614), 205 * sx * z, 30 * sx * z), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{int(s.disp)}%")
