"""Siri-style voice animation at the bottom centre of the screen. Holding the key: the orb pops in, breathes and swirls with your voice, a ring of
colour bars dances around it, ripples travel outwards on every loud word. After you let go: it swirls faster, a light arc circles it and sparkles orbit
while the text is typed, then it finishes with a green tick. It never takes the mouse or the keyboard."""
import math, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QRadialGradient, QConicalGradient, QPainterPath, QGuiApplication, QFontMetricsF, QCursor
from PyQt6.QtWidgets import QWidget
from .theme import font, SANS
from ..i18n import t as tr
from .. import voice

PHRASES = ("Got it, doing it now", "Thank you", "One moment")
BLOBS = ((QColor(0, 170, 255), 0.0, 1.0), (QColor(150, 80, 255), 2.1, 1.3), (QColor(255, 70, 170), 4.2, 0.8), (QColor(60, 230, 200), 5.5, 1.1))
NB = 56                                                                                   # bars in the voice ring

def _out_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

class SiriOrb(QWidget):
    W, H, CY = 380, 270, 112
    def __init__(s, cfg):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus | Qt.WindowType.WindowTransparentForInput)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        s.cfg, s.mode, s.text, s.lvl, s.tgt, s.op, s.want, s.t0 = cfg, "off", "", 0.0, 0.0, 0.0, False, time.time()
        s.t_in, s.t_txt, s.t_done, s.bars, s.ripples, s.t_rip, s.spoke = 0.0, 0.0, 0.0, [0.0] * NB, [], 0.0, False
        s.resize(s.W, s.H); s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.setWindowOpacity(0.0)
    def _say(s, text): s.text = text; s.t_txt = time.time()
    def set_state(s, st):
        now = time.time(); on = s.cfg.get("orb", True)
        if st in ("rec", "proc") and on:
            if st != s.mode:
                if s.mode in ("off", "done") or not s.want: s.t_in = now; s.ripples = []
                s._say(tr("Go ahead, I'm listening") if st == "rec" else tr(random.choice(PHRASES)))
                s.spoke = voice.say("listen" if st == "rec" else "thanks", s.cfg) > 0                    # it SAYS it out loud; the words only show if no voice is available
            s.mode, s.want = st, True; s._place()
            if not s.isVisible(): s.show()
            if not s.tm.isActive(): s.tm.start(16)
        elif st == "idle" and on and s.mode == "proc" and s.want:                         # finished typing: a green tick, then it fades away
            s.mode, s.t_done = "done", now; s._say(tr("Done"))
        elif st == "idle": s.want = False
        else: s.want = False
    def abort(s):
        """Cancelled or failed: fade away quietly (no green tick)."""
        s.want = False
        if s.mode in ("rec", "proc"): s.mode = "cancel"
    def push_level(s, v): s.tgt = max(s.tgt, min(1.0, float(v) * 9))
    def _place(s):
        scr = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry()
        s.move(a.center().x() - s.W // 2, a.bottom() - s.H - 4)
    def _tick(s):
        now = time.time(); s.lvl += (s.tgt - s.lvl) * 0.35; s.tgt *= 0.86
        if s.mode == "done" and now - s.t_done > 1.0: s.want = False
        s.op = min(1.0, s.op + 0.12) if s.want else max(0.0, s.op - 0.09); s.setWindowOpacity(s.op)
        if not s.want and s.op <= 0.0: s.tm.stop(); s.hide(); s.mode = "off"; return
        t = now - s.t0
        for i in range(NB):                                                                # the ring of bars: each bar follows the voice with its own rhythm
            tg = (0.12 + s.lvl * (0.35 + 0.65 * abs(math.sin(t * 7 + i * 0.55) * math.cos(t * 3.1 + i * 0.21)))) if s.mode == "rec" else (0.10 + 0.07 * math.sin(t * 4 + i * 0.4))
            s.bars[i] += (tg - s.bars[i]) * 0.45
        if s.mode == "rec" and s.lvl > 0.38 and now - s.t_rip > 0.32: s.ripples.append(now); s.t_rip = now
        s.ripples = [b for b in s.ripples if now - b < 1.3]
        s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); now = time.time(); t = now - s.t0; cx, cy = s.W / 2, s.CY
        mode = s.mode; rec = mode == "rec"; done = mode == "done"
        pop = 0.55 + 0.45 * _out_back((now - s.t_in) / 0.45)
        lv = s.lvl if rec else (0.22 + 0.10 * math.sin(t * 3.4) if mode == "proc" else 0.1)
        R = 46 * pop * (1 + 0.22 * lv) * (1.0 - 0.06 * math.sin(min(1.0, (now - s.t_done) / 0.35) * math.pi) if done else 1.0)
        for b in s.ripples:                                                                # ripples travel outwards on every loud word
            a = (now - b) / 1.3; rr = R * (1.05 + a * 1.25); c = QColor(150, 170, 255, int(120 * (1 - a) ** 2)); p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(c, 2.0 * (1 - a) + 0.6)); p.drawEllipse(QPointF(cx, cy), rr, rr)
        gl = QRadialGradient(cx, cy, R * 2.5); gc = QColor(80, 220, 150, 110) if done else QColor(110, 130, 255, 105); gc2 = QColor(gc); gc2.setAlpha(0); gl.setColorAt(0, gc); gl.setColorAt(1, gc2)
        p.setBrush(gl); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(cx, cy), R * 2.5, R * 2.5)
        if not done:                                                                       # colour bars all around the orb
            for i in range(NB):
                ang = i / NB * math.tau - math.pi / 2; r0 = R + 7; r1 = r0 + 3 + s.bars[i] * 30 * pop
                col = QColor.fromHsvF((i / NB + t * 0.08) % 1.0, 0.55, 1.0, 0.85 if rec else 0.5); p.setPen(QPen(col, 2.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), QPointF(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1))
        clip = QPainterPath(); clip.addEllipse(QPointF(cx, cy), R, R); p.save(); p.setClipPath(clip); p.fillRect(QRectF(0, 0, s.W, s.H), QColor(10, 12, 32, 245))
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus); sp = 1.0 if rec else 2.6
        blobs = BLOBS + (((QColor(70, 230, 130), 1.0, 1.4),) if done else ())
        for col, ph, fr in blobs:
            a = t * fr * sp + ph; k = 0.6 + 0.8 * lv; bx = cx + math.cos(a) * R * 0.5 * k; by = cy + math.sin(a * 1.3) * R * 0.5 * k; br = R * (0.8 + 0.35 * lv)
            c0 = QColor(col); c0.setAlpha(215); c1 = QColor(col); c1.setAlpha(0); rg = QRadialGradient(bx, by, br); rg.setColorAt(0, c0); rg.setColorAt(1, c1); p.setBrush(rg); p.drawEllipse(QPointF(bx, by), br, br)
        cg = QConicalGradient(QPointF(cx, cy), (t * (50 if rec else 140)) % 360)          # a slowly turning sheen of light inside the orb
        for stop, al in ((0.0, 0), (0.25, 70), (0.5, 0), (0.75, 70), (1.0, 0)): cg.setColorAt(stop, QColor(255, 255, 255, al))
        p.setBrush(cg); p.drawEllipse(QPointF(cx, cy), R, R)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver); p.restore()
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(255, 255, 255, 140), 1.5)); p.drawEllipse(QPointF(cx, cy), R, R)
        if mode == "proc":                                                                 # typing: a light arc circles the orb, sparkles orbit
            arc = QPen(QColor(255, 255, 255, 230), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap); p.setPen(arc)
            p.drawArc(QRectF(cx - R - 10, cy - R - 10, 2 * R + 20, 2 * R + 20), int(-(t * 300) % 360 * 16), 100 * 16)
            for j in range(3):
                a = -t * 2.2 + j * math.tau / 3; rr = R + 24 + 4 * math.sin(t * 5 + j); sx, sy = cx + math.cos(a) * rr, cy + math.sin(a) * rr
                p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor.fromHsvF((j / 3 + t * 0.2) % 1.0, 0.45, 1.0, 0.9)); sz = 2.6 + 1.4 * math.sin(t * 6 + j * 2); p.drawEllipse(QPointF(sx, sy), sz, sz)
        if done:                                                                           # the tick draws itself
            pr = min(1.0, (now - s.t_done) / 0.35); pth = QPainterPath(); pts = [QPointF(cx - 0.36 * R, cy + 0.02 * R), QPointF(cx - 0.1 * R, cy + 0.28 * R), QPointF(cx + 0.4 * R, cy - 0.26 * R)]
            pth.moveTo(pts[0]); f1 = min(1.0, pr / 0.4); pth.lineTo(pts[0] + (pts[1] - pts[0]) * f1)
            if pr > 0.4: f2 = (pr - 0.4) / 0.6; pth.lineTo(pts[1] + (pts[2] - pts[1]) * f2)
            p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor("#ffffff"), 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)); p.drawPath(pth)
            rb = (now - s.t_done) / 0.8
            if rb < 1: p.setPen(QPen(QColor(110, 240, 160, int(160 * (1 - rb))), 2.4)); p.drawEllipse(QPointF(cx, cy), R * (1.0 + rb * 1.0), R * (1.0 + rb * 1.0))
        if s.spoke: return
        ta = min(1.0, (now - s.t_txt) / 0.3); f = font(SANS, 15, True); p.setFont(f); w = QFontMetricsF(f).horizontalAdvance(s.text) + 40; y0 = s.CY + R + 52 + (1 - ta) * 12
        box = QRectF(cx - w / 2, y0, w, 36); p.setBrush(QColor(16, 20, 40, int(220 * ta))); p.setPen(QPen(QColor(255, 255, 255, int(50 * ta)), 1)); p.drawRoundedRect(box, 18, 18)
        p.setPen(QColor(255, 255, 255, int(255 * ta))); p.drawText(box, Qt.AlignmentFlag.AlignCenter, s.text)
