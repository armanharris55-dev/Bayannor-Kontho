"""Live caption card: a see-through card at the BOTTOM RIGHT of the screen. While you speak it shows the words (in Cloud mode they appear
while you are still talking), then "Typing…" / "Translating…", then the final text (and the translation). It never takes the mouse or the keyboard."""
import math, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPointF, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QGuiApplication, QCursor, QFontMetrics
from PyQt6.QtWidgets import QWidget
from .theme import font, SANS, shadow
from ..i18n import t as tr
from ..translate import langs
from .toolbar import pop_in

GAP = 18                                                  # distance from the screen edges
MAIN_LINES, SUB_LINES = 7, 2
WRAP = Qt.TextFlag.TextWordWrap.value | Qt.AlignmentFlag.AlignLeft.value | Qt.AlignmentFlag.AlignTop.value          # plain ints: works with every PyQt6 version

class CaptionCard(QWidget):
    M, PAD = 14, 16
    def __init__(s, cfg):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        s.cfg, s.kind, s.main, s.sub, s.label, s.t0 = cfg, "listen", "", "", "", time.time()
        s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(s.hide_now)
        s.tick = QTimer(s); s.tick.timeout.connect(s.update); s.fm, s.fs = font(SANS, 17, True), font(SANS, 13, False); s.W = 400
    def _wrap_h(s, text, f, w, lines):
        fm = QFontMetrics(f); h = fm.boundingRect(QRect(0, 0, w, 10000), WRAP, text).height() if text else 0
        return min(h, lines * fm.lineSpacing()), h
    def show_state(s, kind, main="", sub="", label=""):
        s.kind, s.main, s.sub = kind, main.strip(), sub.strip()
        s.label = label or (tr("Listening") + "…" if kind in ("listen", "partial") else "")
        s.hide_t.stop(); s._relayout()
        if not s.isVisible(): s.t0 = time.time(); s.show(); s.raise_(); pop_in(s, 6, 140)
        s.update()
        if kind == "final": s.tick.stop(); s.hide_t.start(int(min(6000, 2600 + len(s.main) * 45)))        # long text stays a little longer
        else: s.tick.start(120)
    def _xrect(s): return QRectF(s.width() - s.M - s.PAD - 10, s.M + s.PAD - 1, 22, 22)
    def mousePressEvent(s, e):
        if e.button() == Qt.MouseButton.LeftButton and s._xrect().adjusted(-6, -6, 6, 6).contains(e.position()): s.hide_now()
    def hide_now(s): s.tick.stop(); s.hide_t.stop(); s.hide()
    def _geo(s):
        scr = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen(); return scr.availableGeometry()
    def _relayout(s):
        a = s._geo(); s.W = int(max(300, min(440, a.width() * 0.32))); inner = s.W - 2 * s.PAD; M, P = s.M, s.PAD
        s.mh, s.mfull = s._wrap_h(s.main, s.fm, inner, MAIN_LINES); s.sh, s.sfull = s._wrap_h(s.sub, s.fs, inner, SUB_LINES)
        h = P + 20 + (8 + s.sh if s.sub else 0) + (8 + s.mh if s.main else 0) + P - (4 if not (s.main or s.sub) else 0)
        w = s.W + 2 * M; H = h + 2 * M; s.resize(w, H); s.move(a.right() + 1 - w + M - GAP, a.bottom() + 1 - H + M - GAP)          # bottom right; it grows upwards
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); M, P = s.M, s.PAD; box = QRectF(M, M, s.width() - 2 * M, s.height() - 2 * M)
        shadow(p, box, 16, 12, 55, 4); p.setBrush(QColor(14, 30, 20, 226)); p.setPen(QPen(QColor(255, 255, 255, 34), 1)); p.drawRoundedRect(box.adjusted(.5, .5, -.5, -.5), 16, 16)
        x0, y0, inner = box.x() + P, box.y() + P, box.width() - 2 * P
        live = s.kind != "final"; pulse = 0.55 + 0.45 * math.sin((time.time() - s.t0) * 5) if live else 1.0
        c = QColor("#ff5a67") if s.kind in ("listen", "partial") else QColor("#43d17a"); c.setAlphaF(pulse)
        p.setBrush(c); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(x0 + 5, y0 + 10), 5, 5)
        p.setPen(QColor("#b9d2bf")); p.setFont(font(SANS, 12.5, True)); p.drawText(QRectF(x0 + 18, y0, inner * 0.6, 20), Qt.AlignmentFlag.AlignVCenter, s.label)
        if s.cfg.get("tr_voice"):
            pair = f"{langs.short(s.cfg['tr_from'])} → {langs.short(s.cfg['tr_to'])}"; p.setPen(QColor("#8fae98")); p.setFont(font(SANS, 12, False)); p.drawText(QRectF(x0, y0, inner - 30, 20), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, pair)
        xr = s._xrect(); p.setBrush(QColor(255, 255, 255, 40)); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(xr); p.setPen(QPen(QColor("#e8f3ea"), 1.8)); c = xr.center(); d = 4.2
        p.drawLine(QPointF(c.x() - d, c.y() - d), QPointF(c.x() + d, c.y() + d)); p.drawLine(QPointF(c.x() - d, c.y() + d), QPointF(c.x() + d, c.y() - d))          # close (x) in the corner
        y = y0 + 20
        if s.sub:
            y += 8; p.save(); p.setClipRect(QRectF(x0, y, inner, s.sh)); p.setPen(QColor("#9fbaa7")); p.setFont(s.fs)
            top = y + (s.sh - s.sfull if s.sfull > s.sh else 0); p.drawText(QRectF(x0, top, inner, max(s.sfull, s.sh)), WRAP, s.sub); p.restore(); y += s.sh
        if s.main:
            y += 8; p.save(); p.setClipRect(QRectF(x0, y, inner, s.mh)); p.setPen(QColor("#ffffff")); p.setFont(s.fm)
            top = y + (s.mh - s.mfull if s.mfull > s.mh else 0)                                                              # too long: the newest words stay visible
            p.drawText(QRectF(x0, top, inner, max(s.mfull, s.mh)), WRAP, s.main); p.restore()
