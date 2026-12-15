import math, sys, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint, QPointF, QTimer, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QPainter, QCursor, QGuiApplication, QFontMetrics, QColor, QPen
from PyQt6.QtWidgets import QWidget, QListWidget, QListWidgetItem, QCheckBox, QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QMenu
from .theme import *
from . import icons, style
from ..translate import langs
from ..keyboard import nice
from ..i18n import t as tr, digits

IS_WIN = sys.platform == "win32"
NOFOCUS = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus
LANG_ITEMS = [("en", "English", "Voice and typing"), ("uni", "Unicode", "Bijoy keyboard"), ("bl", "Banglish", "Type ami, get আমি")]
def lang_key(cfg): return "en" if cfg.get("lang") == "en" else ("bl" if cfg.get("layout") == "banglish" else "uni")
M = 10                                                   # transparent margin around every floating box (room for the soft shadow)
TOP_BAND = 56                                           # the docked arrow never goes into the top strip where the window buttons (minimise / maximise / close) are
TUCK_AFTER = 10.0                                        # seconds the docked arrow stays out before it tucks into the screen edge
FADED = 0.2                                              # window opacity of the "watermark" state

def lerp(a, b, t): return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t), int(a.blue() + (b.blue() - a.blue()) * t))

def pop_in(w, dy=8, ms=160):
    """Soft appear: fade in while sliding up a few pixels."""
    end = w.pos(); w.setWindowOpacity(0.0); w.move(end.x(), end.y() + dy); anims = []
    for prop, a, b in ((b"windowOpacity", 0.0, 1.0), (b"pos", QPoint(end.x(), end.y() + dy), end)):
        an = QPropertyAnimation(w, prop, w); an.setDuration(ms); an.setStartValue(a); an.setEndValue(b); an.setEasingCurve(QEasingCurve.Type.OutCubic); an.start(); anims.append(an)
    w._anims = anims

def _lmb_down():
    if not IS_WIN: return False
    import ctypes; return bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000)

class Popup(QWidget):
    """Floating rounded panel that never steals keyboard focus from the app you are typing in."""
    R = 14
    def __init__(s, w, h):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.resize(w + 2 * M, h + 2 * M); s.box = QRect(M, M, w, h)
    def place(s, tb, gap=8, dx=0):
        g = tb.frameGeometry(); scr = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry(); h, w = s.box.height(), s.box.width()
        x = g.x() + M + dx; top = g.y() + M - gap - h
        if top < a.top() + 4: top = g.y() + M + tb.box_h + gap
        x = min(max(a.left() + 4, x), a.right() - w - 4); s.move(x - M, top - M)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); surface(p, s.box, s.R, WHITE, LINE, True, M); p.translate(M, M); s.draw(p)
    def draw(s, p): pass

class LangPopup(Popup):
    chosen = pyqtSignal(str)
    def __init__(s, cur, k):
        s.k = k; s.row = int(52 * k); super().__init__(int(236 * k), len(LANG_ITEMS) * s.row + int(12 * k)); s.cur = cur; s.hov = -1; s.setMouseTracking(True)
    def draw(s, p):
        k, R = s.k, s.row; pad = int(6 * k)
        for i, (key, main, sub) in enumerate(LANG_ITEMS):
            main, sub = tr(main), tr(sub)
            r = QRectF(pad, pad + i * R, s.box.width() - 2 * pad, R)
            if key == s.cur: p.setBrush(ACCENT_L); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(r, 9 * k, 9 * k)
            elif i == s.hov: p.setBrush(HOVER); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(r, 9 * k, 9 * k)
            p.setPen(ACCENT_D if key == s.cur else INK); p.setFont(font(SANS, 14.5 * k, True)); p.drawText(QRectF(r.x() + 14 * k, r.y() + 8 * k, r.width() - 50 * k, 20 * k), Qt.AlignmentFlag.AlignVCenter, main)
            p.setPen(MUTED); p.setFont(font(SANS, 11 * k)); p.drawText(QRectF(r.x() + 14 * k, r.y() + 28 * k, r.width() - 50 * k, 16 * k), Qt.AlignmentFlag.AlignVCenter, sub)
            if key == s.cur: p.drawPixmap(int(r.right() - 32 * k), int(r.center().y() - 9 * k), icons.pixmap("check", ACCENT_HEX, 18 * k, 2.6))
    def _idx(s, e): return int((e.position().y() - 6 * s.k) // s.row)
    def mouseMoveEvent(s, e):
        i = s._idx(e)
        if i != s.hov: s.hov = i; s.update()
    def leaveEvent(s, e): s.hov = -1; s.update()
    def mousePressEvent(s, e):
        i = s._idx(e)
        if 0 <= i < len(LANG_ITEMS): s.chosen.emit(LANG_ITEMS[i][0])

class TranslatePopup(Popup):
    changed = pyqtSignal(); study = pyqtSignal()
    def __init__(s, cfg, k):
        S = lambda v: int(v * k); fs = max(11, int(13 * k)); super().__init__(S(430), S(496)); s.cfg = cfg
        body = QWidget(s); body.setGeometry(s.box.adjusted(S(16), S(14), -S(16), -S(14))); body.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        body.setStyleSheet(style.controls(fs) + f"QPushButton#chip{{padding:{S(6)}px {S(12)}px;border-radius:{S(15)}px;font-weight:600}}"
                           f"QPushButton#chip:checked{{background:{ACCENT_HEX};color:#fff;border-color:{ACCENT_D_HEX}}}"
                           f"QPushButton#swap{{padding:0;border-radius:{S(15)}px;min-width:{S(30)}px;max-width:{S(30)}px;min-height:{S(30)}px;max-height:{S(30)}px}}")
        v = QVBoxLayout(body); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(S(9))
        hd = QHBoxLayout(); ic = QLabel(); ic.setPixmap(icons.pixmap("languages", ACCENT_HEX, 20 * k, 2.2)); ttl = QLabel(tr("Translate")); ttl.setStyleSheet(f"font-size:{fs + 3}px;font-weight:700")
        hd.addWidget(ic); hd.addWidget(ttl); hd.addStretch(1); v.addLayout(hd)
        ch = QHBoxLayout(); ch.setSpacing(S(8)); s.chips = []
        for txt, a, b in (("Bangla → English", "bn", "en"), ("English → Bangla", "en", "bn")):
            c = QPushButton(tr(txt)); c.setObjectName("chip"); c.setCheckable(True); c.setFocusPolicy(Qt.FocusPolicy.NoFocus); c.clicked.connect(lambda _, a=a, b=b: s._quick(a, b)); ch.addWidget(c); s.chips.append((c, a, b))
        ch.addStretch(1); v.addLayout(ch)
        cols = QHBoxLayout(); cols.setSpacing(S(8)); s.lf, s.lt = QListWidget(), QListWidget()
        for lw, title in ((s.lf, "From"), (s.lt, "To")):
            col = QVBoxLayout(); col.setSpacing(S(4)); lab = QLabel(tr(title)); lab.setStyleSheet(f"color:{MUTED_HEX};font-weight:600"); col.addWidget(lab)
            lw.setFocusPolicy(Qt.FocusPolicy.NoFocus); lw.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); col.addWidget(lw, 1); cols.addLayout(col, 1)
            if lw is s.lf:
                mid = QVBoxLayout(); mid.addStretch(1); s.sw = QPushButton(); s.sw.setObjectName("swap"); s.sw.setIcon(icons.icon("arrow-left-right", INK_HEX, 16 * k)); s.sw.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                mid.addWidget(s.sw); mid.addStretch(1); cols.addLayout(mid)
        for row in [langs.AUTO] + langs.L:
            for lw in (s.lf, s.lt):
                if row[0] == "auto" and lw is s.lt: continue
                it = QListWidgetItem(tr(row[1])); it.setData(Qt.ItemDataRole.UserRole, row[0]); lw.addItem(it)
        v.addLayout(cols, 1)
        s.cv = QCheckBox(tr("Translate my voice as I speak")); s.cv.setFocusPolicy(Qt.FocusPolicy.NoFocus); v.addWidget(s.cv)
        s.hint = QLabel(); s.hint.setWordWrap(True); s.hint.setStyleSheet(f"color:{MUTED_HEX};font-size:{fs - 1}px"); v.addWidget(s.hint)
        sb = QPushButton("  " + tr("Translator pad")); sb.setIcon(icons.icon("languages", INK_HEX, 16 * k)); sb.setFocusPolicy(Qt.FocusPolicy.NoFocus); sb.setCursor(Qt.CursorShape.PointingHandCursor); sb.setMinimumHeight(S(36)); sb.clicked.connect(s.study.emit); v.addWidget(sb)
        s.refresh()
        s.lf.itemClicked.connect(lambda it: s._set("tr_from", it)); s.lt.itemClicked.connect(lambda it: s._set("tr_to", it))
        s.sw.clicked.connect(s._swap); s.cv.toggled.connect(lambda x: (s.cfg.__setitem__("tr_voice", x), s.changed.emit()))
    def _set(s, key, it): s.cfg[key] = it.data(Qt.ItemDataRole.UserRole); s.refresh(); s.changed.emit()
    def _quick(s, a, b): s.cfg["tr_from"], s.cfg["tr_to"] = a, b; s.refresh(); s.changed.emit()
    def _swap(s):
        if s.cfg["tr_from"] == "auto": return
        s.cfg["tr_from"], s.cfg["tr_to"] = s.cfg["tr_to"], s.cfg["tr_from"]; s.refresh(); s.changed.emit()
    def refresh(s):
        for lw, key in ((s.lf, "tr_from"), (s.lt, "tr_to")):
            for i in range(lw.count()):
                if lw.item(i).data(Qt.ItemDataRole.UserRole) == s.cfg[key]: lw.setCurrentRow(i); lw.scrollToItem(lw.item(i), QListWidget.ScrollHint.PositionAtCenter)
        for c, a, b in s.chips: c.setChecked(s.cfg["tr_from"] == a and s.cfg["tr_to"] == b)
        s.cv.blockSignals(True); s.cv.setChecked(bool(s.cfg.get("tr_voice"))); s.cv.blockSignals(False)
        s.hint.setText(tr(f"To translate typed text: select it and press {nice(s.cfg.get('hk_translate', ''))}. Works online, or offline after you download the pack in Settings."))

class Bubble(Popup):
    """Small pill above the toolbar: recording timer + cancel button, processing, short messages."""
    R = 12
    cancel = pyqtSignal()
    def __init__(s, k=1.0):
        s.k = k; super().__init__(int(90 * k), int(32 * k)); s.kind, s.text, s.t0, s.xhov = "info", "", 0, False; s.setMouseTracking(True); s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(s.hide)
        s.tick = QTimer(s); s.tick.timeout.connect(s.update)
    def show_msg(s, tb, text, kind="info", ms=0):
        k = s.k; s.text, s.kind = tr(text), kind; text = s.text
        if kind == "rec": w = int(112 * k)
        else: w = min(int(440 * k), max(int(70 * k), QFontMetrics(font(SANS, 13 * k, True)).horizontalAdvance(text) + int(44 * k) + (int(30 * k) if kind == "proc" else 0)))
        h = int(32 * k); s.box = QRect(M, M, w, h); s.resize(w + 2 * M, h + 2 * M)
        if kind == "rec": s.t0 = time.time()
        s.tick.start(250) if kind in ("rec", "proc") else s.tick.stop()
        was = s.isVisible(); r = tb.cells().get("mic"); s.place(tb, 6, (r.center().x() - w // 2) if r else 0); s.show(); s.raise_(); s.update(); s.hide_t.stop()
        if not was: pop_in(s, 5, 120)
        if ms: s.hide_t.start(ms)
    def _xrect(s): k = s.k; return QRectF(s.box.width() - 30 * k, (s.box.height() - 22 * k) / 2, 22 * k, 22 * k)
    def _on_x(s, e): return s.kind in ("rec", "proc") and s._xrect().adjusted(-4, -4, 4, 4).contains(e.position() - QPointF(M, M))
    def mouseMoveEvent(s, e):
        h = s._on_x(e)
        if h != s.xhov: s.xhov = h; s.setCursor(Qt.CursorShape.PointingHandCursor if h else Qt.CursorShape.ArrowCursor); s.update()
    def leaveEvent(s, e): s.xhov = False; s.update()
    def mousePressEvent(s, e):
        if s._on_x(e): s.cancel.emit()
    def draw(s, p):
        k, h = s.k, s.box.height(); err = s.kind in ("rec", "err"); cy = h / 2
        if s.kind == "rec":
            a = 0.55 + 0.45 * math.sin(time.time() * 5); c = QColor(RED); c.setAlphaF(a)
            p.setBrush(c); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(18 * k, cy), 5 * k, 5 * k)
            t = int(time.time() - s.t0); p.setPen(INK); p.setFont(font(SANS, 13 * k, True)); p.drawText(QRectF(32 * k, 0, 46 * k, h), Qt.AlignmentFlag.AlignVCenter, digits(f"{t // 60}:{t % 60:02d}"))
            xr = s._xrect(); p.setBrush(QColor("#eef1ee") if not s.xhov else QColor("#f9d6d9")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(xr); p.drawPixmap(int(xr.center().x() - 7 * k), int(xr.center().y() - 7 * k), icons.pixmap("x", RED_HEX if s.xhov else MUTED_HEX, 14 * k, 2.6))
            return
        if s.kind == "err": p.drawPixmap(int(10 * k), int(cy - 8 * k), icons.pixmap("triangle-alert", RED_HEX, 16 * k, 2.2)); x0 = 32 * k
        elif s.kind == "proc": x0 = 14 * k
        else: x0 = 14 * k
        rt = (30 * k) if s.kind == "proc" else 0
        p.setPen(RED if s.kind == "err" else INK); p.setFont(font(SANS, 13 * k, s.kind != "info")); p.drawText(QRectF(x0, 0, s.box.width() - x0 - 10 * k - rt, h), Qt.AlignmentFlag.AlignVCenter, s.text)
        if s.kind == "proc":                                                                                      # close while typing / translating: throw the result away
            xr = s._xrect(); p.setBrush(QColor("#eef1ee") if not s.xhov else QColor("#f9d6d9")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(xr); p.drawPixmap(int(xr.center().x() - 7 * k), int(xr.center().y() - 7 * k), icons.pixmap("x", RED_HEX if s.xhov else MUTED_HEX, 14 * k, 2.6))

class FlyGhost(QWidget):
    """A soft green shadow of the bar that flies between the edge tab and the bar's place (open / close animation)."""
    def __init__(s):
        super().__init__(None, NOFOCUS | Qt.WindowType.WindowTransparentForInput); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    def paintEvent(s, e):
        p = QPainter(s); p.fillRect(s.rect(), QColor(11, 122, 53, 120)); p.setPen(QPen(QColor(242, 182, 50, 220), 2)); p.drawRect(s.rect().adjusted(1, 1, -2, -2))

class DockTab(QWidget):
    """The small square tab on the RIGHT edge of the screen. It never moves away, so the user never has to travel with the mouse:
    * toolbar hidden: logo + arrow; after 4 s the logo slides away and only the arrow stays. Click the arrow = the toolbar opens (top centre).
    * toolbar open: the SAME spot shows a close mark (x). Click it = the toolbar hides again.
    Drag it up/down to move it along the edge."""
    HIDE_LOGO_AFTER = 4000
    def __init__(s, tb):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.tb = tb; s.hov = False; s.p0 = None; s.dragging = False; s.lt = 0.0; s.press = False; s.pulse = 0.0; s.pt = QTimer(s); s.pt.timeout.connect(s._pulse); s.bt = QTimer(s); s.bt.timeout.connect(lambda: (not s.tb.isVisible()) and s.update()); s.bt.start(60)
        s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(lambda: s.slide.start(16))
        s.slide = QTimer(s); s.slide.timeout.connect(s._slide)
        s.setMouseTracking(True); s.setCursor(Qt.CursorShape.PointingHandCursor); s.place()
    def _k(s): return s.tb.k if hasattr(s.tb, "k") else 0.9
    def _aw(s): return max(30, int(34 * s._k()))                                       # arrow part (slimmer)
    def _lw(s): return max(16, int(18 * s._k() + 4)) + 4                                    # logo part when it is shown
    def _range(s, a): return a.top() + TOP_BAND, max(a.top() + TOP_BAND, a.bottom() - s.height() - 6)
    def place(s):
        w = s._aw() + 9 + int(s._lw() * s.lt); h = max(70, int(78 * s._k())); s.resize(w, h)
        g = s.tb.frameGeometry(); scr = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry(); lo, hi = s._range(a)
        y = s.tb.cfg.get("dock_y"); y = (a.center().y() - h // 2) if y is None else y
        s.move(a.right() + 1 - w, min(max(lo, int(y)), hi))
    def set_open(s, opened):
        s.hide_t.stop(); s.slide.stop()
        s.lt = 0.0                                                                           # always the same slim tab; no sliding logo
        s.place(); s.update()
    def _pulse(s):
        s.pulse = max(0.0, s.pulse - 0.09)
        if s.pulse <= 0 and not s.press: s.pt.stop()
        s.update()
    def _slide(s):
        s.lt *= 0.72
        if s.lt < 0.03: s.lt = 0.0; s.slide.stop()
        s.place(); s.update()
    def paintEvent(s, e):
        import math
        from PyQt6.QtGui import QLinearGradient, QBrush, QPainterPath
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); r = s.rect(); opened = s.tb.isVisible(); dn = s.press
        br = 0.5 + 0.5 * math.sin(time.time() * 3.0)                                                                        # slow breathing while the bar is hidden
        rr = QRectF(9, 2, r.width() - 9 + 14, r.height() - 6); rad = 13.0; p.setPen(Qt.PenStyle.NoPen)
        for i in range(7): p.setBrush(QColor(0, 30, 10, 16)); p.drawRoundedRect(rr.adjusted(-i, 3 - i * 0.4 + 1, 0, i * 0.4 + 3), rad + i, rad + i)           # soft shadow on the screen
        body = QPainterPath(); body.addRoundedRect(rr, rad, rad)
        g = QLinearGradient(0, rr.top(), 0, rr.bottom())                                                                     # 3D: light top, deep bottom
        top, bot = (QColor("#0a7a38"), QColor("#2bc46a")) if dn else (QColor("#38d27a"), QColor("#075c2a")); g.setColorAt(0, top); g.setColorAt(0.55, QColor("#0b8a3f") if not dn else QColor("#0a6a30")); g.setColorAt(1, bot)
        p.setBrush(QBrush(g)); p.drawPath(body)
        hl = QLinearGradient(0, rr.top(), 0, rr.top() + rr.height() * 0.5); hl.setColorAt(0, QColor(255, 255, 255, 0 if dn else 95)); hl.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(hl)); p.drawRoundedRect(QRectF(rr.x() + 2, rr.y() + 2, rr.width(), rr.height() * 0.5), rad - 2, rad - 2)       # glossy top
        if s.hov: p.setBrush(QColor(255, 255, 255, 36)); p.drawPath(body)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(242, 182, 50, 255 if opened else int(150 + 105 * br)), 2)); p.drawPath(body)    # gold rim, glows while hidden
        if s.pulse > 0:
            a = 1.0 - s.pulse; p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(255, 255, 255, int(90 * s.pulse))); p.drawEllipse(QPointF(rr.center().x() - 4, rr.center().y()), 6 + a * rr.height() * 0.5, 6 + a * rr.height() * 0.5)
        ic = 20 + int(3 * s.pulse); cx = rr.x() + (r.width() - rr.x()) / 2 + 1 - (0 if opened else int(3 * br)); cy = r.center().y() + (1 if dn else 0); nm = "x" if opened else "chevron-left"
        p.drawPixmap(int(cx - ic / 2) + 1, int(cy - ic / 2) + 2, icons.pixmap(nm, "#043d1a", ic, 3.0))                         # engraved shadow under the arrow
        p.drawPixmap(int(cx - ic / 2), int(cy - ic / 2), icons.pixmap(nm, "#ffffff", ic, 2.8))
        s.setToolTip(tr("Hide the toolbar") if opened else tr("Show the toolbar"))
    def enterEvent(s, e): s.hov = True; s.update()
    def leaveEvent(s, e): s.hov = False; s.update()
    def mousePressEvent(s, e):
        if e.button() == Qt.MouseButton.LeftButton: s.p0 = e.globalPosition(); s.dragging = False; s.y0 = s.y(); s.press = True; s.pulse = 1.0; s.pt.start(16); s.update()
    def mouseMoveEvent(s, e):
        if s.p0 is None: return
        dy = e.globalPosition().y() - s.p0.y()
        if not s.dragging and abs(dy) > 6: s.dragging = True
        if s.dragging:
            scr = QGuiApplication.screenAt(s.geometry().center()) or QGuiApplication.primaryScreen(); lo, hi = s._range(scr.availableGeometry()); y = min(max(lo, int(s.y0 + dy)), hi)
            s.move(s.x(), y); s.tb.cfg["dock_y"] = y
    def mouseReleaseEvent(s, e):
        if e.button() != Qt.MouseButton.LeftButton or s.p0 is None: return
        s.p0 = None; s.press = False; s.update()
        if s.dragging: s.dragging = False; s.tb.moved.emit(); return
        s.tb.set_collapsed(s.tb.isVisible())

class Toolbar(QWidget):
    lang_changed = pyqtSignal(str); study_req = pyqtSignal(); mode_changed = pyqtSignal(str); translate_changed = pyqtSignal(); settings_req = pyqtSignal(); guide_req = pyqtSignal(); history_req = pyqtSignal(); moved = pyqtSignal(); quit_req = pyqtSignal(); cancel_req = pyqtSignal(); tr_open = pyqtSignal()
    def __init__(s, cfg):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.cfg, s.state, s.levels, s.drag, s.hover, s.note = cfg, "idle", [0.0] * 9, None, None, ""
        s.pc, s.p0, s.dragging = None, None, False; s.lp = s.tp = None; s.bubble = None; s.logo = logo_pixmap(); s.hv, s.ripples = {}, []
        s.faded, s.t_act, s.t_fade, s.menu_open, s._ofade = False, time.time(), 0.0, False, None
        s.tuck, s._tuck_to = 0.0, 0.0; s.tk = QTimer(s); s.tk.timeout.connect(s._tuck_step)                     # 0 = arrow out, 1 = tucked into the edge
        s.side = "right"; s.full_pos = QPoint(*cfg["full_pos"]) if cfg.get("full_pos") else None          # screen edge the logo + arrow sits on; where the full bar was
        s.fx = QTimer(s); s.fx.timeout.connect(s._fx)
        s.anim = QTimer(s); s.anim.timeout.connect(s.update)
        s.poll = QTimer(s); s.poll.timeout.connect(s._outside); s.poll.start(120); s.top = QTimer(s); s.top.timeout.connect(s._keep_top); s.top.start(5000)
        s.idle = QTimer(s); s.idle.timeout.connect(s._idle_tick); s.idle.start(500)
        s.dock_tab = DockTab(s); s.setMouseTracking(True); s.apply_scale()
    # ---- geometry ----
    def apply_scale(s):
        """Size: overall scale (ui_scale), plus a separate width and height (tb_w, tb_h, in %). Narrower or lower = tighter cells; the text fits itself to the room."""
        k = max(0.5, min(1.6, s.cfg.get("ui_scale", 90) / 100)); s.k = k; kw = max(0.6, min(1.5, s.cfg.get("tb_w", 100) / 100)); kh = max(0.7, min(1.5, s.cfg.get("tb_h", 100) / 100))
        s.box_h = int(54 * k * kh)
        s.ke = k * min(1.0, kw, kh)                 # everything INSIDE the cells (icons, text, gaps) shrinks together with a narrower or lower bar, so nothing gets cut off
        base = dict(handle=14, lang=122, mode=98, tr=106, mic=130, hist=38, gear=38, toggle=30)                      # compact: no wasted space
        s.W = {n: max(int(26 * k), int(v * k * kw)) for n, v in base.items()}; s.W["logo"] = int(48 * k)
        s.W["hist"], s.W["gear"], s.W["toggle"] = int(38 * k), int(38 * k), int(30 * k)                                # icon cells keep their size
        s.resize(s.total() + s._wpad(), s.box_h + 2 * M)
        for pp in (s.lp, s.tp):
            if pp: pp.hide(); pp.deleteLater()
        s.lp = s.tp = None
        if s.bubble: s.bubble.hide(); s.bubble.deleteLater()
        s.bubble = Bubble(k); s.bubble.cancel.connect(s.cancel_req.emit); s.logo = logo_pixmap()
        if hasattr(s, "dock_tab"): s.dock_tab.place()
    def cells(s):
        x, out = 0, {}
        for n in ["handle", "lang", "mode", "tr", "mic", "hist", "gear", "toggle"]:
            out[n] = QRect(x, 0, s.W[n], s.box_h); x += s.W[n]
        return out
    def _wpad(s): return 2 * M                                                       # docked on the right edge: no margin on that side
    def total(s): return sum(r.width() for r in s.cells().values())
    def fade_in(s):
        s.setWindowOpacity(0.0); a = QPropertyAnimation(s, b"windowOpacity", s); a.setDuration(380); a.setStartValue(0.0); a.setEndValue(1.0); a.setEasingCurve(QEasingCurve.Type.OutCubic); a.start(); s._fade = a; s.t_act = time.time()
    def _fx(s):
        """Advance hover transitions and touch ripples; stops itself when nothing moves."""
        busy = False
        for n in s.cells():
            cur = s.hv.get(n, 0.0); tgt = 1.0 if n == s.hover else 0.0; nv = cur + (tgt - cur) * 0.34
            if abs(nv - tgt) < 0.03: nv = tgt
            else: busy = True
            s.hv[n] = nv
        now = time.time(); s.ripples = [r for r in s.ripples if now - r[2] < 0.45]
        if not busy and not s.ripples and not s.anim.isActive() and s.state != "rec": s.fx.stop()
        s.update()
    def _keep_top(s):
        if s.isVisible(): s.raise_()
        s.dock_tab.raise_()
    # ---- watermark / collapse behaviour ----
    def _opacity_to(s, v, ms):
        if s._ofade: s._ofade.stop()
        a = QPropertyAnimation(s, b"windowOpacity", s); a.setDuration(ms); a.setStartValue(s.windowOpacity()); a.setEndValue(v); a.setEasingCurve(QEasingCurve.Type.InOutCubic); a.start(); s._ofade = a
    def fade(s):
        """Become a see-through watermark. Only a double-click brings the toolbar back."""
        if s.cfg.get("collapsed"): return
        s.set_collapsed(True)                                           # idle: the bar tucks itself to the screen edge as a logo + arrow (always visible, click = open)
    def wake(s):
        if not s.faded: return
        s.faded = False; s.t_act = time.time(); s._opacity_to(1.0, 160); s.update()
    def set_collapsed(s, on):
        """on = hide the bar (only the small eye on the right screen edge stays); off = show the bar again at the top centre."""
        s._close_popups(); s.bubble.hide(); s.faded = False; s.hover = None; s.t_act = time.time(); s.setWindowOpacity(1.0)
        was = s.isVisible(); gm = s.frameGeometry(); box = QRect(gm.x() + M, gm.y() + M, s.total(), s.box_h)
        s.cfg["collapsed"] = bool(on); s.dock_tab.set_open(not on); s.dock_tab.show()
        if on:
            s.hide()
            if was: s._fly(box, s.dock_tab.geometry())                                        # the bar shrinks back into the tab
        else:
            s.move(s.default_pos()); s.show(); s.raise_(); s.fade_in(); gm = s.frameGeometry()
            s._fly(s.dock_tab.geometry(), QRect(gm.x() + M, gm.y() + M, s.total(), s.box_h))  # a shadow flies out of the tab and the bar lands on it
        s.dock_tab.update(); s.moved.emit()
    def _fly(s, a, b):
        try:
            if getattr(s, "_ghost", None): s._ghost.close()
            gh = FlyGhost(); s._ghost = gh; gh.setGeometry(a); gh.show()
            g = QPropertyAnimation(gh, b"geometry", gh); g.setDuration(360); g.setStartValue(a); g.setEndValue(b); g.setEasingCurve(QEasingCurve.Type.OutCubic)
            o = QPropertyAnimation(gh, b"windowOpacity", gh); o.setDuration(360); o.setStartValue(0.95); o.setEndValue(0.0)
            grp = QParallelAnimationGroup(gh); grp.addAnimation(g); grp.addAnimation(o); grp.finished.connect(gh.close); gh._grp = grp; grp.start()
        except Exception: pass
    def start(s):
        """App start: the eye is always there; the bar opens unless the user had hidden it."""
        s.dock_tab.set_open(not s.cfg.get("collapsed")); s.dock_tab.show()
        if not s.cfg.get("collapsed"): s.move(s.default_pos()); s.show(); s.fade_in()
    def showEvent(s, e): s.dock_tab.update()
    def hideEvent(s, e): s.dock_tab.update()
    def _screen_rect(s):
        scr = QGuiApplication.screenAt(s.frameGeometry().center()) or QGuiApplication.primaryScreen(); return scr.availableGeometry()
    def _dock_range(s, a):
        """Lowest and highest top of the window while docked: below the window-button strip of the top edge, above the taskbar (availableGeometry already leaves the taskbar out)."""
        return a.top() + TOP_BAND - M, a.bottom() - s.height() + M - 6
    def _dock(s, y=None, a=None):
        """Stick the small arrow pill flush to the right screen edge, at the same height as before."""
        a = a or s._screen_rect(); lo, hi = s._dock_range(a); y = (a.center().y() - s.height() // 2) if y is None else y
        s.move(a.right() + 1 - s.width(), min(max(lo, y), max(lo, hi)))
    def _undock(s, a=None):                                                                                         # the open bar always appears at the top centre of the screen
        a = a or s._screen_rect(); s.move(a.center().x() - s.width() // 2, a.top() - M + 14)
    def _tuck(s, on):
        """Slide the arrow into the screen edge (on) or back out (off)."""
        t = 1.0 if on else 0.0
        if t != s._tuck_to: s._tuck_to = t; s.tk.start(16)
    def _tuck_step(s):
        s.tuck += (s._tuck_to - s.tuck) * 0.3
        if abs(s.tuck - s._tuck_to) < 0.02: s.tuck = s._tuck_to; s.tk.stop()
        if s.cfg.get("collapsed"):
            a = s._screen_rect(); y = s.y(); s.resize(s.total() + s._wpad(), s.height()); s.move(a.right() + 1 - s.width(), y)
        s.update()
    def reveal(s):
        """Bring the toolbar back from the tray: open bar, top centre."""
        s.wake()
        if s.cfg.get("collapsed") or not s.isVisible(): s.set_collapsed(False)
    def _idle_tick(s):
        if not s.isVisible() or s.dragging: return
        now = time.time(); c = s.cfg; g = s.frameGeometry(); over = QRect(g.x() + M, g.y() + M, s.total(), s.box_h).contains(QCursor.pos())
        if s.faded:
            if s.state != "idle": s.wake(); return
            ca = float(c.get("collapse_after", 6) or 0)
            if ca > 0 and now - s.t_fade > ca: s.set_collapsed(True)
            return
        busy = s.state != "idle" or s.pc is not None or s.menu_open or any(pp and pp.isVisible() for pp in (s.lp, s.tp)) or (s.bubble and s.bubble.isVisible())
        if busy or over: s.t_act = now
        if c.get("autohide", False) and not c.get("collapsed") and now - s.t_act > max(2.0, float(c.get("hide_after", 4))): s.fade()
    # ---- painting ----
    def _fit(s, text, w, px, bold=True):
        f = font(SANS, px, bold)
        while px > 4.5 and QFontMetrics(f).horizontalAdvance(text) > w: px -= 0.5; f = font(SANS, px, bold)
        return f
    def _ic(s, p, name, cx, cy, size, color, stroke=2.0): p.drawPixmap(int(cx - size * s.ke / 2), int(cy - size * s.ke / 2), icons.pixmap(name, color, size * s.ke, stroke))
    def _hl(s, p, r, color, k): p.setBrush(color); p.setPen(Qt.PenStyle.NoPen); p.drawRect(QRectF(r).adjusted(3 * k, 5 * k, -3 * k, -5 * k))
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); c = s.cells(); k = s.ke
        dock = False; surface(p, QRectF(M, M, s.total(), s.box_h), 0, WHITE, LINE, True, M); p.translate(M, M); lang = s.cfg["lang"]
        for n, r in c.items():                                                                                         # hover / pressed / state backgrounds
            if n == "handle": continue
            hv = s.hv.get(n, 0.0); col = None
            if n == "lang" and s.lp and s.lp.isVisible(): col = ACCENT_L
            elif n == "tr" and s.tp and s.tp.isVisible(): col = ACCENT_L
            elif n == "mic" and s.state == "rec": col = RED
            elif n == "mic" and s.state == "proc": col = ACCENT_D
            elif hv: col = lerp(WHITE, HOVER, hv)
            if s.pc == n and not s.dragging and n != "mic": col = PRESS
            if col is not None: s._hl(p, r, col, k)
            for rc, pos, t0 in s.ripples:
                if rc != n: continue
                age = (time.time() - t0) / 0.45; p.save(); pp = QRectF(r).adjusted(3 * k, 5 * k, -3 * k, -5 * k); from PyQt6.QtGui import QPainterPath; cp = QPainterPath(); cp.addRect(pp); p.setClipPath(cp)
                rc2 = QColor(11, 122, 53, int(55 * (1 - age))); p.setBrush(rc2); p.setPen(Qt.PenStyle.NoPen); rad = max(r.width(), r.height()) * 1.1 * (1 - (1 - min(age, 1.0)) ** 3); p.drawEllipse(pos - QPointF(M, M), rad, rad); p.restore()
        if "handle" in c:
            h = c["handle"]; p.setBrush(QColor("#a9b8ad")); p.setPen(Qt.PenStyle.NoPen)                                    # grip
            for i in range(3):
                for j in range(2): p.drawEllipse(QPointF(h.center().x() - 2.4 * k + j * 4.8 * k, h.center().y() - 6.5 * k + i * 6.5 * k), 1.3 * k, 1.3 * k)
        for n in ("lang", "mode", "tr", "mic"):                                                                      # thin separators
            r = c[n]; p.setPen(QPen(LINE, 1)); p.drawLine(QPointF(r.right() + .5, 14 * k), QPointF(r.right() + .5, s.box_h - 14 * k))
        ty = (s.box_h - 38 * k) / 2                                                                                       # the two text lines stay centred at any height
        cap, main = None, max(9.0, 14 * k)
        r = c["lang"]; s._ic(p, "globe", r.x() + 20 * k, r.center().y(), 20, ACCENT_HEX, 1.9)
        p.setPen(MUTED); p.setFont(s._fit(tr("Language"), r.width() - 60 * k, 10.5 * k, False)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty, r.width() - 60 * k, 15 * k), Qt.AlignmentFlag.AlignVCenter, tr("Language"))
        lt = tr({"en": "English", "uni": "Unicode", "bl": "Banglish"}[lang_key(s.cfg)]); p.setPen(INK); p.setFont(s._fit(lt, r.width() - 60 * k, main, True)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty + 16 * k, r.width() - 60 * k, 22 * k), Qt.AlignmentFlag.AlignVCenter, lt)
        s._ic(p, "chevron-up" if (s.lp and s.lp.isVisible()) else "chevron-down", r.right() - 14 * k, r.center().y(), 15, MUTED_HEX, 2.4)
        r = c["mode"]; cl = s.cfg.get("mode") == "cloud"; s._ic(p, "sparkles" if cl else "cpu", r.x() + 20 * k, r.center().y(), 20, ACCENT_HEX if cl else MUTED_HEX, 1.9)
        p.setPen(MUTED); p.setFont(s._fit(tr("Mode"), r.width() - 42 * k, 10.5 * k, False)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty, r.width() - 42 * k, 15 * k), Qt.AlignmentFlag.AlignVCenter, tr("Mode"))
        mt = tr("Cloud") if cl else tr("Offline"); p.setPen(ACCENT_D if cl else INK); p.setFont(s._fit(mt, r.width() - 42 * k, main, True)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty + 16 * k, r.width() - 40 * k, 22 * k), Qt.AlignmentFlag.AlignVCenter, mt)
        r = c["tr"]; on = bool(s.cfg.get("tr_voice")); s._ic(p, "languages", r.x() + 20 * k, r.center().y(), 20, ACCENT_HEX if on else MUTED_HEX, 1.9)
        p.setPen(MUTED); p.setFont(s._fit(tr("Translate"), r.width() - 42 * k, 10.5 * k, False)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty, r.width() - 42 * k, 15 * k), Qt.AlignmentFlag.AlignVCenter, tr("Translate"))
        lbl = f"{langs.short(s.cfg['tr_from'])} → {langs.short(s.cfg['tr_to'])}"; p.setPen(ACCENT_D if on else INK); p.setFont(s._fit(lbl, r.width() - 42 * k, main, True)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty + 16 * k, r.width() - 40 * k, 22 * k), Qt.AlignmentFlag.AlignVCenter, lbl)
        r = c["mic"]; label = nice(s.cfg.get("ptt", "lalt"))
        if s.state == "rec":
            s._ic(p, "mic", r.x() + 20 * k, r.center().y(), 20, "#ffffff", 2.0); t = time.time()
            for i in range(5):
                lv = min(1.0, s.levels[i + 3] * 9); hgt = (4 + 20 * lv * (0.55 + 0.45 * math.sin(t * 9 + i * 1.3))) * k
                p.setBrush(QColor(255, 255, 255, 235)); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(QRectF(r.x() + 38 * k + i * 6.2 * k, r.center().y() - hgt / 2, 3.4 * k, max(4 * k, hgt)), 1.7 * k, 1.7 * k)
            p.setPen(WHITE); p.setFont(s._fit(tr("Listening"), r.width() - 78 * k, 12.5 * k, True)); p.drawText(QRectF(r.x() + 72 * k, r.y(), r.width() - 74 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, tr("Listening"))
        elif s.state == "proc":
            s._ic(p, "mic", r.x() + 20 * k, r.center().y(), 20, "#ffffff", 2.0); dots = "." * (1 + int(time.time() * 3) % 3)
            p.setPen(WHITE); p.setFont(font(SANS, 12 * k, True)); p.drawText(QRectF(r.x() + 38 * k, r.y(), r.width() - 40 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, tr("Typing") + dots)
        else:
            s._ic(p, "mic", r.x() + 20 * k, r.center().y(), 20, ACCENT_HEX, 1.9)
            p.setPen(MUTED); p.setFont(s._fit(tr("Voice"), r.width() - 40 * k, 10.5 * k, False)); p.drawText(QRectF(r.x() + 36 * k, r.y() + ty, r.width() - 40 * k, 15 * k), Qt.AlignmentFlag.AlignVCenter, tr("Voice"))
            if s.note: p.setPen(RED); p.setFont(s._fit(s.note, r.width() - 44 * k, 12.5 * k)); txt = s.note
            else: p.setPen(INK); txt = tr(f"Hold {label}"); p.setFont(s._fit(txt, r.width() - 44 * k, main, True))
            p.drawText(QRectF(r.x() + 36 * k, r.y() + ty + 16 * k, r.width() - 40 * k, 22 * k), Qt.AlignmentFlag.AlignVCenter, txt)
        s._ic(p, "history", c["hist"].center().x(), c["hist"].center().y(), 20, INK_HEX, 1.9)
        s._ic(p, "settings", c["gear"].center().x(), c["gear"].center().y(), 20, INK_HEX, 1.9)
        s._ic(p, "x", c["toggle"].center().x(), c["toggle"].center().y(), 16, MUTED_HEX, 2.4)                          # close: hide the toolbar (the eye on the right screen edge brings it back)
    # ---- state ----
    def set_state(s, st):
        s.state = st
        if st == "rec": s.anim.start(66); s.fx.start(66)
        else: s.anim.stop(); s.levels = [0.0] * 9
        if st != "idle": s.wake()
        else: s.t_act = time.time()
        s.update()
    def set_note(s, t):
        if t != s.note: s.note = t; s.update()
    def push_level(s, v): s.levels = s.levels[1:] + [v]
    def say(s, text, kind="info", ms=2500): s.bubble.show_msg(s, text, kind, ms)
    def hide_bubble(s): s.bubble.hide()
    # ---- popups ----
    def _close_popups(s, keep=None):
        for pp in (s.lp, s.tp):
            if pp and pp is not keep and pp.isVisible(): pp.hide()
        s.update()
    def _toggle_lang(s):
        if s.lp and s.lp.isVisible(): s.lp.hide(); s.update(); return
        s._close_popups(); s.lp = LangPopup(lang_key(s.cfg), s.k); s.lp.chosen.connect(s._picked)
        s.lp.place(s, 8, s.cells()["lang"].x()); s.lp.show(); pop_in(s.lp); s.update()
    def _picked(s, key): s.lp.hide(); s.lang_changed.emit(key); s.update()
    def _toggle_tr(s):
        if s.tp and s.tp.isVisible(): s.tp.hide(); s.update(); return
        s._close_popups()
        if not s.tp: s.tp = TranslatePopup(s.cfg, s.k); s.tp.changed.connect(lambda: (s.translate_changed.emit(), s.update())); s.tp.study.connect(lambda: (s._close_popups(), s.study_req.emit()))
        s.tp.refresh(); s.tp.place(s, 8, s.cells()["tr"].x()); s.tp.show(); pop_in(s.tp, 10, 180); s.update(); s.tr_open.emit()
    def _outside(s):
        if not (s.lp and s.lp.isVisible() or s.tp and s.tp.isVisible()): return
        if _lmb_down():
            pos = QCursor.pos()
            if not (s.frameGeometry().contains(pos) or any(pp and pp.isVisible() and pp.frameGeometry().contains(pos) for pp in (s.lp, s.tp))): s._close_popups()
    def _menu(s, gpos):
        m = QMenu(); m.setStyleSheet(style.controls(13)); m.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        col = s.cfg.get("collapsed"); m.addAction(icons.icon("eye-off", INK_HEX, 18), tr("Fade now (double-click to bring back)"), s.fade).setEnabled(not col)
        m.addAction(icons.icon("chevron-left" if col else "chevron-right", INK_HEX, 18), tr("Open the toolbar") if col else tr("Collapse to the arrow"), lambda: s.set_collapsed(not col))
        m.addAction(icons.icon("eye-off", INK_HEX, 18), tr("Hide the toolbar (bring it back from the tray icon)"), s.hide_bar)
        m.addSeparator(); m.addAction(icons.icon("book-open", INK_HEX, 18), tr("How to use Bayannor Kontho"), s.guide_req.emit); m.addAction(icons.icon("history", INK_HEX, 18), tr("History"), s.history_req.emit); m.addAction(icons.icon("settings", INK_HEX, 18), tr("Settings"), s.settings_req.emit)
        m.addSeparator(); m.addAction(icons.icon("power", INK_HEX, 18), tr("Quit"), s.quit_req.emit)
        s.menu_open = True
        try: m.exec(gpos)
        finally: s.menu_open = False; s.t_act = time.time()
    def hide_bar(s): s.set_collapsed(True)
    # ---- mouse: press anywhere and drag to move; a short click presses the button ----
    def _hit(s, pos):
        pos = pos - QPoint(M, M)
        for n, r in s.cells().items():
            if r.contains(pos): return n
    def mouseMoveEvent(s, e):
        if s.faded: return
        if s.pc is not None and e.buttons() & Qt.MouseButton.LeftButton:
            if not s.dragging and (e.globalPosition() - s.p0).manhattanLength() > 6: s.dragging = True; s._close_popups(); s.bubble.hide()
            if s.dragging:
                np_ = (e.globalPosition() - s.drag).toPoint()
                if s.cfg.get("collapsed"): a = s._screen_rect(); lo, hi = s._dock_range(a); np_ = QPoint(s.x(), min(max(lo, np_.y()), max(lo, hi))); s.cfg["dock_y"] = np_.y()      # docked: slide up/down along the edge only
                s.move(np_)
            return
        h = s._hit(e.position().toPoint())
        if h != s.hover: s.hover = h; s.fx.start(16); s.update()
    def leaveEvent(s, e): s.hover = None; s.fx.start(16); s.update()
    def mousePressEvent(s, e):
        if s.faded: return                                              # watermark: nothing happens until a double-click
        if e.button() == Qt.MouseButton.RightButton: s._menu(e.globalPosition().toPoint()); return
        if e.button() != Qt.MouseButton.LeftButton: return
        s.t_act = time.time(); s.pc = s._hit(e.position().toPoint()) or "handle"; s.p0 = e.globalPosition(); s.drag = e.globalPosition() - QPointF(s.pos()); s.dragging = False
        s.ripples.append((s.pc, e.position(), time.time())); s.fx.start(16); s.update()
    def mouseDoubleClickEvent(s, e):
        if s.faded and e.button() == Qt.MouseButton.LeftButton: s.wake()
        else: s.mousePressEvent(e)
    def mouseReleaseEvent(s, e):
        n, s.pc = s.pc, None; s.update(); s.t_act = time.time()
        if s.faded or e.button() != Qt.MouseButton.LeftButton or n is None: return
        if s.dragging: s.dragging = False; s.moved.emit(); return
        if n == "mic" and s.state in ("rec", "proc"): s.cancel_req.emit()          # click the red mic = cancel this recording / this typing
        elif n == "lang": s._toggle_lang()
        elif n == "mode": s._close_popups(); s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")        # one click flips Cloud <-> Offline
        elif n == "tr": s._toggle_tr()
        elif n == "hist": s._close_popups(); s.history_req.emit()
        elif n == "gear": s._close_popups(); s.settings_req.emit()
        elif n == "toggle": s.set_collapsed(True)
    def default_pos(s):
        a = QGuiApplication.primaryScreen().availableGeometry(); return QPoint(a.center().x() - s.width() // 2, a.top() - M + 14)
