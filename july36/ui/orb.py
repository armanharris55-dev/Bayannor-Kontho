"""Siri-style voice animation: a glowing, colour-swirling orb at the bottom centre of the screen. It breathes with your voice while you hold the
key ("Go ahead, I'm listening"), then swirls faster after you let go with a friendly line ("Got it, doing it now" / "Thank you"). It never takes the
mouse or the keyboard."""
import math, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QRadialGradient, QPainterPath, QGuiApplication, QFontMetricsF, QCursor
from PyQt6.QtWidgets import QWidget
from .theme import font, SANS
from ..i18n import t as tr

PHRASES = ("Got it, doing it now", "Thank you", "One moment")
BLOBS = ((QColor(0, 170, 255), 0.0, 1.0), (QColor(150, 80, 255), 2.1, 1.3), (QColor(255, 70, 170), 4.2, 0.8), (QColor(60, 230, 200), 5.5, 1.1))

class SiriOrb(QWidget):
    W, H, CY = 340, 230, 92
    def __init__(s, cfg):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus | Qt.WindowType.WindowTransparentForInput)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        s.cfg, s.mode, s.text, s.lvl, s.tgt, s.op, s.want, s.t0 = cfg, "off", "", 0.0, 0.0, 0.0, False, time.time()
        s.resize(s.W, s.H); s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.setWindowOpacity(0.0)
    def set_state(s, st):
        if st in ("rec", "proc") and s.cfg.get("orb", True):
            if st != s.mode: s.text = tr("Go ahead, I'm listening") if st == "rec" else tr(random.choice(PHRASES))
            s.mode, s.want = st, True; s._place()
            if not s.isVisible(): s.show()
            if not s.tm.isActive(): s.tm.start(16)
        else: s.want = False; s.mode = "off" if st not in ("rec", "proc") else s.mode
    def push_level(s, v): s.tgt = max(s.tgt, min(1.0, float(v) * 9))
    def _place(s):
        scr = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry()
        s.move(a.center().x() - s.W // 2, a.bottom() - s.H - 6)
    def _tick(s):
        s.lvl += (s.tgt - s.lvl) * 0.35; s.tgt *= 0.86
        s.op = min(1.0, s.op + 0.12) if s.want else max(0.0, s.op - 0.10); s.setWindowOpacity(s.op)
        if not s.want and s.op <= 0.0: s.tm.stop(); s.hide(); return
        s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); t = time.time() - s.t0; cx, cy = s.W / 2, s.CY; rec = s.mode == "rec"
        lv = s.lvl if rec else 0.28 + 0.12 * math.sin(t * 3.2)                                     # recording: follows your voice; after release: calm breathing
        R = 44 * (1 + 0.24 * lv); sp = 1.0 if rec else 2.4
        g = QRadialGradient(cx, cy, R * 2.3); g.setColorAt(0, QColor(110, 130, 255, 95)); g.setColorAt(1, QColor(110, 130, 255, 0)); p.setBrush(g); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(cx, cy), R * 2.3, R * 2.3)
        clip = QPainterPath(); clip.addEllipse(QPointF(cx, cy), R, R); p.save(); p.setClipPath(clip); p.fillRect(QRectF(0, 0, s.W, s.H), QColor(12, 14, 36, 240))
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        for col, ph, fr in BLOBS:
            a = t * fr * sp + ph; k = 0.6 + 0.8 * lv; bx = cx + math.cos(a) * R * 0.45 * k; by = cy + math.sin(a * 1.3) * R * 0.45 * k; br = R * (0.75 + 0.35 * lv)
            c0 = QColor(col); c0.setAlpha(215); c1 = QColor(col); c1.setAlpha(0); rg = QRadialGradient(bx, by, br); rg.setColorAt(0, c0); rg.setColorAt(1, c1); p.setBrush(rg); p.drawEllipse(QPointF(bx, by), br, br)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver); p.restore()
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(255, 255, 255, 130), 1.5)); p.drawEllipse(QPointF(cx, cy), R, R)
        f = font(SANS, 15, True); p.setFont(f); w = QFontMetricsF(f).horizontalAdvance(s.text) + 36; box = QRectF(cx - w / 2, s.CY + 70, w, 34)
        p.setBrush(QColor(16, 20, 40, 215)); p.setPen(QPen(QColor(255, 255, 255, 45), 1)); p.drawRoundedRect(box, 17, 17)
        p.setPen(QColor("#ffffff")); p.drawText(box, Qt.AlignmentFlag.AlignCenter, s.text)
