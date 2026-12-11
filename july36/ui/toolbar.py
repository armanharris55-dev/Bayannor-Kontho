import math, sys, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint, QPointF, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QPainter, QCursor, QGuiApplication, QFontMetrics
from PyQt6.QtWidgets import QWidget, QListWidget, QListWidgetItem, QCheckBox, QPushButton, QLabel
from .theme import *
from ..translate import langs
from ..keyboard import nice

IS_WIN = sys.platform == "win32"
NOFOCUS = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus
LANG_ITEMS = [("uni", "Unicode", "বাংলা"), ("en", "English", "")]

def lerp(a, b, t): return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t), int(a.blue() + (b.blue() - a.blue()) * t))

def pop_in(w, dy=10, ms=170):
    """Soft appear: fade in while sliding up a few pixels."""
    end = w.pos(); w.setWindowOpacity(0.0); w.move(end.x(), end.y() + dy); anims = []
    for prop, a, b in ((b"windowOpacity", 0.0, 1.0), (b"pos", QPoint(end.x(), end.y() + dy), end)):
        an = QPropertyAnimation(w, prop, w); an.setDuration(ms); an.setStartValue(a); an.setEndValue(b); an.setEasingCurve(QEasingCurve.Type.OutCubic); an.start(); anims.append(an)
    w._anims = anims

def _lmb_down():
    if not IS_WIN: return False
    import ctypes; return bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000)

class Popup(QWidget):
    """Floating panel that never steals keyboard focus from the app you are typing in."""
    def __init__(s, w, h):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.off = 4; s.resize(w + s.off + 3, h + s.off + 3); s.box = QRect(0, 0, w, h)
    def place(s, tb, gap=6):
        g = tb.frameGeometry(); scr = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry()
        x = min(max(a.left(), g.left()), a.right() - s.width()); y = g.top() - s.height() - gap
        if y < a.top(): y = g.top() + tb.box_h + gap + 6
        s.move(x, y)
    def paintEvent(s, e):
        p = QPainter(s); hard_box(p, s.box, WHITE, s.off); s.draw(p)
    def draw(s, p): pass

class LangPopup(Popup):
    chosen = pyqtSignal(str)
    def __init__(s, w, cur, k): s.k = k; s.row = int(38 * k); super().__init__(w, 2 * s.row); s.cur = cur; s.hov = -1; s.setMouseTracking(True)
    def draw(s, p):
        k, R = s.k, s.row
        for i, (key, main, sub) in enumerate(LANG_ITEMS):
            r = QRect(0, i * R, s.box.width(), R)
            if key == s.cur: p.fillRect(r.adjusted(1, 1, -1, 0), LIGHT)
            elif i == s.hov: p.fillRect(r.adjusted(1, 1, -1, 0), QColor("#eef5e0"))
            p.setPen(QPen(DARK, 2)); bx = QRect(int(12 * k), r.y() + int(R / 2 - 8 * k), int(16 * k), int(16 * k)); p.drawRect(bx)
            if key == s.cur: p.fillRect(bx.adjusted(2, 2, -1, -1), DARK)
            p.setPen(DARK); p.setFont(font(SANS, 15 * k, True)); p.drawText(QRect(int(40 * k), r.y(), int(110 * k), R), Qt.AlignmentFlag.AlignVCenter, main)
            if sub: p.setPen(MUTED); p.setFont(font(SANS, 12 * k)); p.drawText(QRect(int(118 * k), r.y(), int(70 * k), R), Qt.AlignmentFlag.AlignVCenter, sub)
            if i: p.setPen(QPen(QColor("#c8d3b6"), 1)); p.drawLine(0, r.y(), s.box.width(), r.y())
    def mouseMoveEvent(s, e):
        i = int(e.position().y() // s.row)
        if i != s.hov: s.hov = i; s.update()
    def leaveEvent(s, e): s.hov = -1; s.update()
    def mousePressEvent(s, e):
        i = int(e.position().y() // s.row)
        if 0 <= i < len(LANG_ITEMS): s.chosen.emit(LANG_ITEMS[i][0])

class TranslatePopup(Popup):
    changed = pyqtSignal()
    def __init__(s, cfg, k):
        S = lambda v: int(v * k); fs = max(10, int(12 * k)); super().__init__(S(372), S(330)); s.cfg = cfg
        css = ("QListWidget{background:#fff;border:1px solid #123d1e;font-size:%dpx;outline:0}QListWidget::item{padding:%dpx %dpx}"
               "QListWidget::item:selected{background:#123d1e;color:#fff}QScrollBar:vertical{width:9px;background:#eef2e4}QScrollBar::handle:vertical{background:#123d1e}") % (fs + 1, S(3), S(6))
        def lab(t, x, y, w):
            l = QLabel(t, s); l.setGeometry(S(x), S(y), S(w), S(18)); l.setStyleSheet(f"color:#123d1e;font-weight:bold;font-size:{fs}px;background:transparent"); return l
        lab("FROM · যে ভাষা থেকে", 10, 6, 160); lab("TO · যে ভাষায়", 202, 6, 160)
        s.lf, s.lt = QListWidget(s), QListWidget(s)
        for lw, x in ((s.lf, 10), (s.lt, 202)):
            lw.setGeometry(S(x), S(26), S(160), S(184)); lw.setStyleSheet(css); lw.setFocusPolicy(Qt.FocusPolicy.NoFocus); lw.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for row in [langs.AUTO] + langs.L:
            for lw in (s.lf, s.lt):
                if row[0] == "auto" and lw is s.lt: continue
                it = QListWidgetItem(row[1] if row[1] == row[2] else f"{row[1]} · {row[2]}"); it.setData(Qt.ItemDataRole.UserRole, row[0]); lw.addItem(it)
        s.sw = QPushButton("⇄", s); s.sw.setGeometry(S(172), S(100), S(28), S(28)); s.sw.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        s.sw.setStyleSheet(f"QPushButton{{background:#d9eec3;border:1px solid #123d1e;font-size:{fs + 4}px;font-weight:bold;color:#123d1e}}QPushButton:hover{{background:#c5e3a8}}")
        s.cv = QCheckBox("Translate my voice · বলা কথা অনুবাদ", s); s.cv.setGeometry(S(10), S(216), S(352), S(20)); s.cv.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        s.hint = QLabel(s); s.hint.setGeometry(S(10), S(238), S(352), S(40)); s.hint.setWordWrap(True)
        s.info = QLabel(s); s.info.setGeometry(S(10), S(280), S(352), S(46)); s.info.setWordWrap(True)
        for w in (s.cv, s.hint, s.info): w.setStyleSheet(f"color:#123d1e;font-size:{fs}px;background:transparent")
        s.info.setStyleSheet(f"color:#4a6650;font-size:{fs - 1}px;background:transparent"); s.refresh()
        s.lf.itemClicked.connect(lambda it: s._set("tr_from", it)); s.lt.itemClicked.connect(lambda it: s._set("tr_to", it))
        s.sw.clicked.connect(s._swap); s.cv.toggled.connect(lambda v: (s.cfg.__setitem__("tr_voice", v), s.changed.emit()))
    def _set(s, key, it): s.cfg[key] = it.data(Qt.ItemDataRole.UserRole); s.changed.emit()
    def _swap(s):
        if s.cfg["tr_from"] == "auto": return
        s.cfg["tr_from"], s.cfg["tr_to"] = s.cfg["tr_to"], s.cfg["tr_from"]; s.refresh(); s.changed.emit()
    def refresh(s):
        for lw, key in ((s.lf, "tr_from"), (s.lt, "tr_to")):
            for i in range(lw.count()):
                if lw.item(i).data(Qt.ItemDataRole.UserRole) == s.cfg[key]: lw.setCurrentRow(i); lw.scrollToItem(lw.item(i), QListWidget.ScrollHint.PositionAtCenter)
        s.cv.blockSignals(True); s.cv.setChecked(bool(s.cfg.get("tr_voice"))); s.cv.blockSignals(False)
        s.hint.setText(f"Typed text: select it, press <b>{nice(s.cfg.get('hk_translate', ''))}</b> to replace it with the translation.")
        s.info.setText("Online when the internet works, otherwise the offline pack (Settings ▸ Translation).")

class Bubble(Popup):
    def __init__(s, k=1.0):
        s.k = k; super().__init__(int(220 * k), int(42 * k)); s.kind, s.text, s.t0 = "info", "", 0; s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(s.hide)
        s.tick = QTimer(s); s.tick.timeout.connect(s.update)
    def show_msg(s, tb, text, kind="info", ms=0):
        k = s.k; s.text, s.kind = text, kind
        w = min(int(460 * k), max(int(130 * k), QFontMetrics(font(SANS, 13 * k, True)).horizontalAdvance(text) + int(74 * k))); h = int(42 * k)
        s.box = QRect(0, 0, w, h); s.resize(w + s.off + 3, h + s.off + 3)
        if kind == "rec": s.t0 = time.time()
        s.tick.start(250) if kind == "rec" else s.tick.stop()
        was = s.isVisible(); s.place(tb); s.show(); s.raise_(); s.update(); s.hide_t.stop()
        if not was: pop_in(s, 6, 140)
        if ms: s.hide_t.start(ms)
    def draw(s, p):
        k, h = s.k, s.box.height(); err = s.kind in ("rec", "err")
        p.setBrush(RED if err else MUTED); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(18 * k, h / 2), 5 * k, 5 * k)
        p.setPen(RED if s.kind == "err" else DARK); p.setFont(font(SANS, 13 * k, True)); p.drawText(QRect(int(34 * k), 0, s.box.width() - int(40 * k), h), Qt.AlignmentFlag.AlignVCenter, s.text)
        if s.kind == "rec":
            t = int(time.time() - s.t0); p.setFont(font(MONO, 11 * k)); p.setPen(MUTED)
            p.drawText(QRect(0, 0, s.box.width() - int(10 * k), h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{t // 60}:{t % 60:02d}")

class Toolbar(QWidget):
    lang_changed = pyqtSignal(str); translate_changed = pyqtSignal(); settings_req = pyqtSignal(); history_req = pyqtSignal(); moved = pyqtSignal()
    def __init__(s, cfg):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.cfg, s.state, s.levels, s.drag, s.hover, s.note = cfg, "idle", [0.0] * 9, None, None, ""
        s.pc, s.p0, s.dragging = None, None, False; s.lp = s.tp = None; s.bubble = None; s.logo = logo_pixmap(); s.hv, s.ripples = {}, []
        s.fx = QTimer(s); s.fx.timeout.connect(s._fx)
        s.anim = QTimer(s); s.anim.timeout.connect(s.update)
        s.poll = QTimer(s); s.poll.timeout.connect(s._outside); s.poll.start(80); s.top = QTimer(s); s.top.timeout.connect(s._keep_top); s.top.start(3000)
        s.setMouseTracking(True); s.apply_scale()
    # ---- geometry ----
    def apply_scale(s):
        k = max(0.5, min(1.6, s.cfg.get("ui_scale", 78) / 100)); s.k = k; s.box_h = int(52 * k)
        s.W = dict(handle=int(16 * k), lang=int(168 * k), tr=int(80 * k), mic=int(158 * k), hist=int(46 * k), gear=int(46 * k), logo=int(52 * k), chev=int(46 * k))
        s.resize(s.total() + 8, s.box_h + 8)
        for pp in (s.lp, s.tp): 
            if pp: pp.hide(); pp.deleteLater()
        s.lp = s.tp = None
        if s.bubble: s.bubble.hide(); s.bubble.deleteLater()
        s.bubble = Bubble(k); s.logo = logo_pixmap()
    def cells(s):
        x, out = 0, {}
        for n in (["handle", "chev"] if s.cfg.get("collapsed") else ["handle", "lang", "tr", "mic", "hist", "gear", "logo"]):
            out[n] = QRect(x, 0, s.W[n], s.box_h); x += s.W[n]
        return out
    def total(s): return sum(r.width() for r in s.cells().values())
    def fade_in(s):
        s.setWindowOpacity(0.0); a = QPropertyAnimation(s, b"windowOpacity", s); a.setDuration(380); a.setStartValue(0.0); a.setEndValue(1.0); a.setEasingCurve(QEasingCurve.Type.OutCubic); a.start(); s._fade = a
    def _fx(s):
        """Advance hover transitions and touch ripples; stops itself when nothing moves."""
        busy = False
        for n in s.cells():
            cur = s.hv.get(n, 0.0); tgt = 1.0 if n == s.hover else 0.0; nv = cur + (tgt - cur) * 0.32
            if abs(nv - tgt) < 0.03: nv = tgt
            else: busy = True
            s.hv[n] = nv
        now = time.time(); s.ripples = [r for r in s.ripples if now - r[2] < 0.5]
        if not busy and not s.ripples and not s.anim.isActive() and s.state != "rec": s.fx.stop()
        s.update()
    def _keep_top(s):
        if s.isVisible(): s.raise_()
    # ---- painting ----
    def _fit(s, p, text, w, px, bold=True):
        f = font(MONO, px, bold)
        while px > 7 and QFontMetrics(f).horizontalAdvance(text) > w: px -= 0.5; f = font(MONO, px, bold)
        p.setFont(f)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); c = s.cells(); u = QRect(0, 0, s.total(), s.box_h)
        k = s.k; sh = max(3, int(4 * k)); p.fillRect(u.translated(sh, sh), DARK); lang = s.cfg["lang"]
        for n, r in c.items():
            fill = {"handle": LIGHT, "chev": DARK}.get(n, WHITE)
            if n == "lang" and s.lp and s.lp.isVisible(): fill = LIGHT
            if n == "tr" and s.tp and s.tp.isVisible(): fill = LIGHT
            if n == "mic": fill = {"rec": DARK, "proc": QColor("#2f6b43")}.get(s.state, WHITE)
            hv = s.hv.get(n, 0.0)
            if hv and fill == WHITE: fill = lerp(WHITE, QColor("#e9f3da"), hv)
            elif hv and n == "logo": fill = lerp(WHITE, DARK, hv)
            elif hv and n == "chev": fill = lerp(DARK, QColor("#1f5a33"), hv)
            if s.pc == n and not s.dragging: fill = lerp(fill, QColor("#c5e3a8") if fill.lightness() > 120 else QColor("#2f6b43"), 0.7)           # pressed
            p.fillRect(r, fill); p.setPen(QPen(DARK, 1)); p.drawRect(r.adjusted(0, 0, -1, -1))
            for rc, pos, t0 in s.ripples:                                                                                                       # touch ripple
                if rc != n: continue
                age = (time.time() - t0) / 0.5; p.save(); p.setClipRect(r); col = QColor(255, 255, 255) if fill.lightness() < 120 else QColor(18, 61, 30)
                col.setAlpha(int(80 * (1 - age))); p.setBrush(col); p.setPen(Qt.PenStyle.NoPen); rad = max(r.width(), r.height()) * 1.15 * (1 - (1 - min(age, 1.0)) ** 3)
                p.drawEllipse(pos, rad, rad); p.restore()
        h = c["handle"]; p.setBrush(DARK); p.setPen(Qt.PenStyle.NoPen)
        for i in range(3):
            for j in range(2): p.drawEllipse(QPointF(h.center().x() - 2.5 * k + j * 5 * k, h.center().y() - 7 * k + i * 7 * k), 1.4 * k, 1.4 * k)
        if "chev" in c: icon_chevron(p, c["chev"].center().x(), c["chev"].center().y(), 24 * k, WHITE, "left")          # collapsed: arrow to expand
        if s.cfg.get("collapsed"): return
        r = c["logo"]                                                                                                   # expanded: the brand logo (arrow on hover = collapse)
        if s.hv.get("logo", 0) > 0.5: icon_chevron(p, r.center().x(), r.center().y(), 24 * k, WHITE, "right")
        else:
            lg = s.logo
            if lg is None: lg = app_icon()[1]
            m = int(7 * k); box = r.adjusted(m, m, -m, -m); sc = lg.scaled(box.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            p.drawPixmap(box.x() + (box.width() - sc.width()) // 2, box.y() + (box.height() - sc.height()) // 2, sc)
        r = c["lang"]; icon_translate(p, r.x() + 24 * k, r.center().y(), 20 * k, DARK)
        p.setPen(MUTED); p.setFont(font(SANS, 10 * k)); p.drawText(QRectF(r.x() + 46 * k, r.y() + 5 * k, 110 * k, 14 * k), Qt.AlignmentFlag.AlignVCenter, "ভাষা · Language")
        p.setPen(DARK); p.setFont(font(SANS, 15 * k, True)); p.drawText(QRectF(r.x() + 46 * k, r.y() + 19 * k, 100 * k, 26 * k), Qt.AlignmentFlag.AlignVCenter, "Unicode" if lang == "uni" else "English")
        icon_chevron(p, r.right() - 16 * k, r.center().y(), 18 * k, DARK, "up" if (s.lp and s.lp.isVisible()) else "down")
        r = c["tr"]; on = s.cfg.get("tr_voice")
        icon_translate(p, r.center().x(), r.y() + 18 * k, 18 * k, DARK if on else MUTED)
        p.setPen(DARK if on else MUTED); lbl = f"{langs.short(s.cfg['tr_from'])}→{langs.short(s.cfg['tr_to'])}" if on else "Translate"
        s._fit(p, lbl, r.width() - 6 * k, 10 * k); p.drawText(QRectF(r.x(), r.y() + 31 * k, r.width(), 16 * k), Qt.AlignmentFlag.AlignCenter, lbl)
        r = c["mic"]; fg = WHITE if s.state == "rec" else DARK; label = nice(s.cfg.get("ptt", "lalt")); avail = r.width() - 60 * k
        if s.state == "rec":
            icon_mic(p, r.x() + 22 * k, r.center().y(), 22 * k, fg); t = time.time()
            for i in range(7):
                lv = min(1.0, s.levels[i + 2] * 9); hgt = (4 + 20 * lv * (0.55 + 0.45 * math.sin(t * 9 + i * 1.3))) * k
                p.fillRect(QRectF(r.x() + 42 * k + i * 6 * k, r.center().y() - hgt / 2, 3 * k, max(4 * k, hgt)), QColor("#c7e6ad"))
            p.setPen(fg); s._fit(p, label, r.width() - 92 * k, 12 * k); p.drawText(QRectF(r.x() + 88 * k, r.y(), r.width() - 90 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, label)
            a = 0.5 + 0.5 * math.sin(t * 5); dot = QColor("#ff5a5a"); dot.setAlpha(int(120 + 120 * a)); p.setBrush(dot); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(r.right() - 9 * k, r.y() + 9 * k), (2.6 + 1.6 * a) * k, (2.6 + 1.6 * a) * k)   # pulsing REC dot
        else:
            icon_mic(p, r.x() + 24 * k, r.center().y(), 22 * k, DARK if s.state == "idle" else WHITE)
            if s.state == "proc": p.setPen(WHITE); p.setFont(font(MONO, 13 * k, True)); p.drawText(QRectF(r.x() + 48 * k, r.y(), 80 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, "· · ·")
            elif s.note: p.setPen(RED); s._fit(p, s.note, avail, 12 * k); p.drawText(QRectF(r.x() + 48 * k, r.y(), avail + 6 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, s.note)
            else: p.setPen(fg); s._fit(p, label, avail, 13 * k); p.drawText(QRectF(r.x() + 48 * k, r.y(), avail + 6 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, label)
        icon_clock(p, c["hist"].center().x(), c["hist"].center().y(), 22 * k, DARK)
        icon_gear(p, c["gear"].center().x(), c["gear"].center().y(), 22 * k, DARK)
    # ---- state ----
    def set_state(s, st):
        s.state = st
        if st == "rec": s.anim.start(55); s.fx.start(30)
        else: s.anim.stop(); s.levels = [0.0] * 9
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
        s._close_popups(); s.lp = LangPopup(s.W["lang"], s.cfg["lang"], s.k); s.lp.chosen.connect(s._picked)
        r = s.cells()["lang"]; s.lp.place(s); s.lp.move(s.x() + r.x(), s.lp.y()); s.lp.show(); pop_in(s.lp); s.update()
    def _picked(s, key): s.lp.hide(); s.lang_changed.emit(key); s.update()
    def _toggle_tr(s):
        if s.tp and s.tp.isVisible(): s.tp.hide(); s.update(); return
        s._close_popups()
        if not s.tp: s.tp = TranslatePopup(s.cfg, s.k); s.tp.changed.connect(lambda: (s.translate_changed.emit(), s.update()))
        s.tp.refresh(); s.tp.place(s); s.tp.show(); pop_in(s.tp, 12, 190); s.update()
    def _outside(s):
        if not (s.lp and s.lp.isVisible() or s.tp and s.tp.isVisible()): return
        if _lmb_down():
            pos = QCursor.pos()
            if not (s.frameGeometry().contains(pos) or any(pp and pp.isVisible() and pp.frameGeometry().contains(pos) for pp in (s.lp, s.tp))): s._close_popups()
    # ---- mouse: press anywhere and drag to move; a short click presses the button ----
    def _hit(s, pos):
        for n, r in s.cells().items():
            if r.contains(pos): return n
    def mouseMoveEvent(s, e):
        if s.pc is not None and e.buttons() & Qt.MouseButton.LeftButton:
            if not s.dragging and (e.globalPosition() - s.p0).manhattanLength() > 6: s.dragging = True; s._close_popups(); s.bubble.hide()
            if s.dragging: s.move((e.globalPosition() - s.drag).toPoint())
            return
        h = s._hit(e.position().toPoint())
        if h != s.hover: s.hover = h; s.fx.start(16); s.update()
    def leaveEvent(s, e): s.hover = None; s.fx.start(16); s.update()
    def mousePressEvent(s, e):
        if e.button() != Qt.MouseButton.LeftButton: return
        s.pc = s._hit(e.position().toPoint()) or "handle"; s.p0 = e.globalPosition(); s.drag = e.globalPosition() - QPointF(s.pos()); s.dragging = False
        s.ripples.append((s.pc, e.position(), time.time())); s.fx.start(16); s.update()
    def mouseReleaseEvent(s, e):
        n, s.pc = s.pc, None; s.update()
        if e.button() != Qt.MouseButton.LeftButton or n is None: return
        if s.dragging: s.dragging = False; s.moved.emit(); return
        if n == "lang": s._toggle_lang()
        elif n == "tr": s._toggle_tr()
        elif n == "hist": s._close_popups(); s.history_req.emit()
        elif n == "gear": s._close_popups(); s.settings_req.emit()
        elif n in ("logo", "chev"): s._close_popups(); s.cfg["collapsed"] = not s.cfg.get("collapsed"); s.hover = None; s.apply_scale(); s.update(); s.moved.emit()
    def default_pos(s):
        a = QGuiApplication.primaryScreen().availableGeometry(); return QPoint(a.center().x() - s.width() // 2, a.bottom() - s.height() - 40)
