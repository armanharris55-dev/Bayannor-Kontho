import math, sys, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint, QPointF, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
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

DARK_MENU = ("QMenu{background:#17222f;border:1px solid #4a5a6e;padding:3px;color:#eef4fb;font-size:12px}"
             "QMenu::item{padding:5px 18px 5px 8px;border-radius:4px;background:transparent;color:#eef4fb}"
             "QMenu::item:selected{background:#1f5aa6}QMenu::item:disabled{color:#6f8197}"
             "QMenu::separator{height:1px;background:#3a4a5e;margin:3px 6px}")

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

class SuggestPopup(Popup):
    """Numbered spelling suggestions while typing Banglish; Tab moves down the list."""
    def __init__(s, k):
        s.k = k; super().__init__(int(190 * k), int(40 * k)); s.words, s.i = [], 0
        s.t = QTimer(s); s.t.setSingleShot(True); s.t.timeout.connect(s.hide)
    def show_words(s, tb, words, i):
        if len(words) < 2: s.hide(); return
        s.words, s.i = words, i; k = s.k
        w = max(int(60 * k), max(QFontMetrics(font(SANS, 11.5 * k)).horizontalAdvance(x) for x in words) + int(24 * k)); h = int((len(words) * 17 + 4) * k)
        s.box = QRect(M, M, w, h); s.resize(w + 2 * M, h + 2 * M)
        if tb.isVisible(): s.place(tb, 3, int(40 * k))
        else:
            a = QGuiApplication.primaryScreen().availableGeometry(); s.move(a.center().x() - s.width() // 2, a.top() + 40)
        s.show(); s.raise_(); s.update(); s.t.start(5000)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.translate(M, M); k, w = s.k, s.box.width()
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(23, 34, 47, 165)); p.drawRoundedRect(QRectF(0, 0, w, s.box.height()), 4, 4)     # see-through panel
        for n, word in enumerate(s.words):
            r = QRectF(2, (2 + n * 17) * k, w - 4, 17 * k)
            if n == s.i: p.fillRect(r, QColor(31, 90, 166, 215))
            p.setFont(font(SANS, 9 * k)); p.setPen(QColor(255, 255, 255, 150)); p.drawText(r.adjusted(4 * k, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, digits(str(n + 1)))
            p.setFont(font(SANS, 11.5 * k)); p.setPen(WHITE); p.drawText(r.adjusted(15 * k, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, word)

class DockTab(QWidget):
    """The small square tab on the RIGHT edge of the screen. It never moves away, so the user never has to travel with the mouse:
    * toolbar hidden: logo + arrow; after 4 s the logo slides away and only the arrow stays. Click the arrow = the toolbar opens (top centre).
    * toolbar open: the SAME spot shows a close mark (x). Click it = the toolbar hides again.
    Drag it up/down to move it along the edge."""
    HIDE_LOGO_AFTER = 4000
    def __init__(s, tb):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.tb = tb; s.hov = False; s.p0 = None; s.dragging = False; s.lt = 0.0; s.press = False; s.pulse = 0.0; s.pt = QTimer(s); s.pt.timeout.connect(s._pulse)
        s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(lambda: s.slide.start(16))
        s.slide = QTimer(s); s.slide.timeout.connect(s._slide)
        s.setMouseTracking(True); s.setCursor(Qt.CursorShape.PointingHandCursor); s.place()
    def _k(s): return s.tb.k if hasattr(s.tb, "k") else 0.9
    def _aw(s): return max(16, int(18 * s._k() + 4))                                       # arrow part (slimmer)
    def _lw(s): return max(16, int(18 * s._k() + 4)) + 4                                    # logo part when it is shown
    def _range(s, a): return a.top() + TOP_BAND, max(a.top() + TOP_BAND, a.bottom() - s.height() - 6)
    def place(s):
        w = s._aw() + int(s._lw() * s.lt); h = max(32, int(36 * s._k() + 6)); s.resize(w, h)
        g = s.tb.frameGeometry(); scr = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry(); lo, hi = s._range(a)
        y = s.tb.cfg.get("dock_y"); y = (a.center().y() - h // 2) if y is None else y
        s.move(a.right() + 1 - w, min(max(lo, int(y)), hi))
    def set_open(s, opened):
        s.hide_t.stop(); s.slide.stop()
        if opened: s.lt = 0.0                                                                # open: only the close mark
        else: s.lt = 1.0; s.hide_t.start(s.HIDE_LOGO_AFTER)                                  # hidden: logo + arrow, the logo leaves after 4 s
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
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); r = s.rect(); aw = s._aw()
        p.setBrush(PRESS if s.press else (HOVER if s.hov else WHITE)); p.setPen(QPen(LINE, 1)); p.drawRect(r.adjusted(0, 0, 0, -1))            # square, thin border
        if s.pulse > 0:                                                                                                  # click animation: a soft green wave
            a = 1.0 - s.pulse; q = QColor(11, 122, 53, int(70 * s.pulse)); p.setPen(Qt.PenStyle.NoPen); p.setBrush(q); p.drawEllipse(QPointF(r.right() - aw / 2, r.center().y()), max(r.width(), r.height()) * 0.2 + a * r.height() * 0.8, max(r.width(), r.height()) * 0.2 + a * r.height() * 0.8)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(ACCENT); p.drawRect(0, 0, 2, r.height())                              # thin green edge on the inner side
        opened = s.tb.isVisible()
        if s.lt > 0.05 and not opened:
            lg = s.tb.logo or app_icon()[1]; side = aw - 6; dpr = s.devicePixelRatioF()
            sc = lg.scaled(int(side * dpr), int(side * dpr), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation); sc.setDevicePixelRatio(dpr)
            p.save(); p.setClipRect(0, 0, r.width() - aw, r.height()); p.drawPixmap(int(r.width() - aw - s._lw() * s.lt + 5), int(r.center().y() - sc.height() / dpr / 2), sc); p.restore()
        cx = r.width() - aw // 2 + 1; ic = 16 + int(3 * s.pulse)
        p.drawPixmap(int(cx - ic / 2), int(r.center().y() - ic / 2), icons.pixmap("x" if opened else "chevron-left", MUTED_HEX if opened else ACCENT_HEX, 16 + int(3 * s.pulse), 2.6))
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
    lang_changed = pyqtSignal(str); study_req = pyqtSignal(); mode_changed = pyqtSignal(str); translate_changed = pyqtSignal(); settings_req = pyqtSignal(); guide_req = pyqtSignal(); history_req = pyqtSignal(); moved = pyqtSignal(); quit_req = pyqtSignal(); cancel_req = pyqtSignal(); tr_open = pyqtSignal(); mic_start = pyqtSignal(); mic_stop = pyqtSignal(); update_req = pyqtSignal(); restart_req = pyqtSignal()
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
        s.box_h = int(34 * k * kh)
        s.ke = k * min(1.0, kw, kh)                 # everything INSIDE the cells (icons, text, gaps) shrinks together with a narrower or lower bar, so nothing gets cut off
        base = dict(handle=8, mic=34, lang=100, pause=32, tr=32, hist=32, gear=32, logo=36)                      # compact: no wasted space
        s.W = {n: max(int(26 * k), int(v * k * kw)) for n, v in base.items()}
        s.resize(s.total() + s._wpad(), s.box_h + 2 * M)
        for pp in (s.lp, s.tp):
            if pp: pp.hide(); pp.deleteLater()
        s.lp = s.tp = None
        if s.bubble: s.bubble.hide(); s.bubble.deleteLater()
        s.bubble = Bubble(k); s.bubble.cancel.connect(s.cancel_req.emit); s.logo = logo_pixmap()
        if getattr(s, "sg", None): s.sg.hide(); s.sg.deleteLater()
        s.sg = SuggestPopup(k)
        if hasattr(s, "dock_tab"): s.dock_tab.place()
    def cells(s):
        x, out = 0, {}
        if s.state in ("rec", "proc"):                                     # voice mode: stop button + one line of help
            a = int(34 * s.k); return {"stop": QRect(0, 0, a, s.box_h), "msg": QRect(a, 0, int(230 * s.k), s.box_h)}
        for n in ["handle", "mic", "lang", "pause", "tr", "hist", "gear", "logo"]:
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
        s.cfg["collapsed"] = bool(on); s.dock_tab.set_open(not on); s.dock_tab.show()
        if on: s.hide()
        else:
            s.move(s.default_pos()); s.show(); s.raise_(); s.fade_in()
        s.dock_tab.update(); s.moved.emit()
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
        if c.get("autohide", True) and not c.get("collapsed") and now - s.t_act > max(2.0, float(c.get("hide_after", 4))): s.fade()
    # ---- painting ----
    def _fit(s, text, w, px, bold=True):
        f = font(SANS, px, bold)
        while px > 4.5 and QFontMetrics(f).horizontalAdvance(text) > w: px -= 0.5; f = font(SANS, px, bold)
        return f
    def _ic(s, p, name, cx, cy, size, color, stroke=2.0): p.drawPixmap(int(cx - size * s.ke / 2), int(cy - size * s.ke / 2), icons.pixmap(name, color, size * s.ke, stroke))
    def _hl(s, p, r, color, k): p.setBrush(color); p.setPen(Qt.PenStyle.NoPen); p.drawRect(QRectF(r).adjusted(3 * k, 5 * k, -3 * k, -5 * k))
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); c = s.cells(); k = s.ke
        surface(p, QRectF(M, M, s.total(), s.box_h), 4, QColor("#17222f"), QColor("#4a5a6e"), True, M); p.translate(M, M)
        if "stop" in c:
            r, m = c["stop"], QRectF(c["msg"]).adjusted(2, 4, -4, -4)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor("#31445a")); p.drawRoundedRect(QRectF(r).adjusted(4, 4, -2, -4), 4, 4)
            a = 9 * k; p.setBrush(QColor("#ff6b73") if s.state == "rec" else WHITE); p.drawRect(QRectF(r.center().x() - a / 2 + 1, r.center().y() - a / 2 + 1, a, a))
            lv = min(1.0, max(s.levels) * 9); p.setBrush(QColor("#22364d")); p.drawRoundedRect(m, 4, 4)
            p.setBrush(QColor("#1f5aa6")); p.drawRoundedRect(QRectF(m.x(), m.bottom() - 3, m.width() * lv, 3), 1, 1)        # live voice level
            txt = f"Hold {nice(s.cfg.get('ptt', 'lalt'))} & Speak: {'en-US' if s.cfg['lang'] == 'en' else 'bn-BD'}" if s.state == "rec" else "Typing..."
            p.setPen(WHITE); p.setFont(s._fit(txt, m.width() - 10, 11.5 * k)); p.drawText(m, Qt.AlignmentFlag.AlignCenter, txt); return
        for n, r in c.items():
            if n in ("handle", "lang"): continue
            col = QColor("#d63a44") if n == "mic" and s.state == "rec" else QColor("#0b7a35") if n == "mic" and s.state == "proc" else QColor("#31445a") if s.hover == n or (n == "tr" and s.tp and s.tp.isVisible()) else None
            if col: p.setPen(Qt.PenStyle.NoPen); p.setBrush(col); p.drawRoundedRect(QRectF(r).adjusted(2, 3, -2, -3), 4, 4)
        r = QRectF(c["lang"]).adjusted(3, 4, -3, -4); p.setPen(QPen(QColor("#8fc4ff"), 1)); p.setBrush(QColor("#2a6fc4" if s.hover == "lang" else "#1f5aa6")); p.drawRoundedRect(r, 4, 4)
        lt = {"en": "English", "uni": "Bangla", "bl": "Banglish"}[lang_key(s.cfg)]; p.setPen(WHITE); p.setFont(s._fit(lt, r.width() - 8, max(9.0, 13 * k))); p.drawText(r, Qt.AlignmentFlag.AlignCenter, lt)
        for n, name in (("mic", "mic"), ("tr", "languages"), ("hist", "history"), ("gear", "settings")):
            s._ic(p, name, c[n].center().x(), c[n].center().y(), 19, "#eef4fb", 2.1)
        x, y = c["pause"].center().x(), c["pause"].center().y(); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor("#eef4fb"))
        if s.cfg["lang"] == "en":                                             # paused = English: show play
            p.drawPolygon(QPointF(x - 4 * k, y - 7 * k), QPointF(x + 7 * k, y), QPointF(x - 4 * k, y + 7 * k))
        else:
            for dx in (-5, 2): p.drawRoundedRect(QRectF(x + dx * k, y - 7 * k, 3.5 * k, 14 * k), 1, 1)
        r = c["logo"]; side = int(24 * k); p.drawPixmap(QRect(r.center().x() - side // 2, r.center().y() - side // 2, side, side), s.logo or app_icon()[1])
    # ---- state ----
    def set_state(s, st):
        s.state = st; s._close_popups(); s.resize(s.total() + s._wpad(), s.box_h + 2 * M)
        if st != "idle": s.bubble.hide()
        if st == "rec": s.anim.start(66); s.fx.start(66)
        else: s.anim.stop(); s.levels = [0.0] * 9
        if st != "idle": s.wake()
        else: s.t_act = time.time()
        s.update()
    def set_note(s, t):
        if t != s.note: s.note = t; s.update()
    def push_level(s, v): s.levels = s.levels[1:] + [v]
    def say(s, text, kind="info", ms=2500):
        if kind not in ("rec", "proc"): s.bubble.show_msg(s, text, kind, ms)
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
        m = QMenu(); m.setStyleSheet(DARK_MENU); m.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        col = s.cfg.get("collapsed"); m.addAction(icons.icon("eye-off", "#eef4fb", 18), tr("Fade now (double-click to bring back)"), s.fade).setEnabled(not col)
        m.addAction(icons.icon("chevron-left" if col else "chevron-right", "#eef4fb", 18), tr("Open the toolbar") if col else tr("Collapse to the arrow"), lambda: s.set_collapsed(not col))
        m.addAction(icons.icon("eye-off", "#eef4fb", 18), tr("Hide the toolbar (bring it back from the tray icon)"), s.hide_bar)
        m.addSeparator(); m.addAction(icons.icon("book-open", "#eef4fb", 18), tr("How to use Bayannor Kontho"), s.guide_req.emit); m.addAction(icons.icon("history", "#eef4fb", 18), tr("History"), s.history_req.emit); m.addAction(icons.icon("settings", "#eef4fb", 18), tr("Settings"), s.settings_req.emit)
        m.addSeparator(); m.addAction(icons.icon("power", "#eef4fb", 18), tr("Quit"), s.quit_req.emit)
        s.menu_open = True
        try: m.exec(gpos)
        finally: s.menu_open = False; s.t_act = time.time()
    def show_suggest(s, words, i): s.sg.show_words(s, words, i)
    def to_tray(s): s.set_collapsed(True); s.dock_tab.hide()
    def _logo_menu(s):
        m = QMenu(); m.setStyleSheet(DARK_MENU)
        for ic, text, fn in (("minimize-2", "Move to tray", s.to_tray), ("refresh-cw", "Check for update", s.update_req.emit), ("settings", "Settings", s.settings_req.emit), ("cpu", "Cloud / Offline", lambda: s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")),
                             (None, None, None), ("rotate-ccw", "Restart", s.restart_req.emit), ("power", "Exit", s.quit_req.emit)):
            if ic is None: m.addSeparator()
            else: m.addAction(icons.icon(ic, "#eef4fb", 18), tr(text), fn)
        s.menu_open = True
        try: m.exec(s.mapToGlobal(QPoint(M + s.cells()["logo"].x(), M + s.box_h + 4)))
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
        if n == "stop": (s.mic_stop if s.state == "rec" else s.cancel_req).emit()
        elif n == "mic": s._close_popups(); s.mic_start.emit()
        elif n == "logo": s._close_popups(); s._logo_menu()
        elif n == "lang": s._toggle_lang()
        elif n == "pause": s._close_popups(); s.lang_changed.emit("bl" if s.cfg["lang"] == "en" else "en")
        elif n == "mode": s._close_popups(); s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")        # one click flips Cloud <-> Offline
        elif n == "tr": s._toggle_tr()
        elif n == "hist": s._close_popups(); s.history_req.emit()
        elif n == "gear": s._close_popups(); s.settings_req.emit()
        elif n == "toggle": s.set_collapsed(True)
    def default_pos(s):
        a = QGuiApplication.primaryScreen().availableGeometry(); return QPoint(a.center().x() - s.width() // 2, a.top() - M + 14)
