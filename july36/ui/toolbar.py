import math, sys, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint, QPointF, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QPainter, QCursor, QGuiApplication, QFontMetrics, QPainterPath, QColor
from PyQt6.QtWidgets import QWidget, QListWidget, QListWidgetItem, QCheckBox, QPushButton, QLabel
from .theme import *
from . import icons
from ..translate import langs
from ..keyboard import nice
from ..i18n import t

IS_WIN = sys.platform == "win32"
NOFOCUS = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus
TXT, GRAY, LINE, HOVER, PRESS = QColor("#123d1e"), QColor("#6b7d6e"), QColor("#e1e8d9"), QColor("#edf3e4"), QColor("#dbe8cc")
GREEN, GREEN2 = QColor("#0f5132"), QColor("#2f7a4f")
M = 10                                   # transparent margin around the toolbar / popups for the soft shadow

def lerp(a, b, x): return QColor(int(a.red() + (b.red() - a.red()) * x), int(a.green() + (b.green() - a.green()) * x), int(a.blue() + (b.blue() - a.blue()) * x))

def pop_in(w, dy=8, ms=150):
    """Soft appear: fade in while sliding up a few pixels."""
    end = w.pos(); w.setWindowOpacity(0.0); w.move(end.x(), end.y() + dy); anims = []
    for prop, a, b in ((b"windowOpacity", 0.0, 1.0), (b"pos", QPoint(end.x(), end.y() + dy), end)):
        an = QPropertyAnimation(w, prop, w); an.setDuration(ms); an.setStartValue(a); an.setEndValue(b); an.setEasingCurve(QEasingCurve.Type.OutCubic); an.start(); anims.append(an)
    w._anims = anims

def _lmb_down():
    if not IS_WIN: return False
    import ctypes; return bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000)

class Popup(QWidget):
    """Floating card that never steals keyboard focus from the app you are typing in."""
    def __init__(s, w, h):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.box = QRect(M, M, w, h); s.resize(w + 2 * M, h + 2 * M)
    def set_box(s, w, h): s.box = QRect(M, M, w, h); s.resize(w + 2 * M, h + 2 * M)
    def place(s, tb, ax=None, gap=6):
        cap = tb.capsule_global(); scr = QGuiApplication.screenAt(cap.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry()
        bx = cap.left() if ax is None else ax; bx = min(max(a.left() + 4, bx), a.right() - s.box.width() - 4)
        by = cap.top() - s.box.height() - gap
        if by < a.top() + 4: by = cap.bottom() + gap
        s.move(bx - M, by - M)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); soft_card(p, s.box, 11); s.draw(p)
    def draw(s, p): pass

class MenuPopup(Popup):
    """Clean list menu: items = [("item", id, text, checked, hint) | ("head", text) | ("sep",)]"""
    chosen = pyqtSignal(str)
    def __init__(s, items, w, k):
        s.k, s.items, s.hov = k, items, -1; s.rh = int(32 * k); s.hh = int(26 * k); s.sp = int(9 * k)
        h = int(8 * k) * 2 + sum(s.rh if it[0] == "item" else s.hh if it[0] == "head" else s.sp for it in items); super().__init__(w, h); s.setMouseTracking(True)
    def _rows(s):
        y = int(8 * s.k)
        for i, it in enumerate(s.items):
            hgt = s.rh if it[0] == "item" else s.hh if it[0] == "head" else s.sp; yield i, it, QRect(M + int(6 * s.k), M + y, s.box.width() - int(12 * s.k), hgt); y += hgt
    def draw(s, p):
        k = s.k
        for i, it, r in s._rows():
            if it[0] == "sep": p.setPen(QPen(LINE, 1)); p.drawLine(r.left(), r.center().y(), r.right(), r.center().y()); continue
            if it[0] == "head": p.setPen(GRAY); p.setFont(font(SANS, 10.5 * k, True)); p.drawText(r.adjusted(int(8 * k), int(4 * k), 0, 0), Qt.AlignmentFlag.AlignVCenter, it[1].upper()); continue
            _, key, text, checked, hint = it
            if i == s.hov: p.setPen(Qt.PenStyle.NoPen); p.setBrush(HOVER); p.drawRoundedRect(QRectF(r), 7 * k, 7 * k)
            if checked: icons.draw_icon(p, "check", r.x() + 8 * k, r.center().y() - 7 * k, 14 * k, "#0f7a3d", 2.4)
            p.setPen(TXT); p.setFont(font(SANS, 12.5 * k, bool(checked))); p.drawText(QRectF(r.x() + 30 * k, r.y(), r.width() - 36 * k, r.height()), Qt.AlignmentFlag.AlignVCenter, text)
            if hint: p.setPen(GRAY); p.setFont(font(SANS, 11 * k)); p.drawText(QRectF(r.x(), r.y(), r.width() - 10 * k, r.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, hint)
    def _at(s, pos):
        for i, it, r in s._rows():
            if it[0] == "item" and r.contains(pos.toPoint()): return i
        return -1
    def mouseMoveEvent(s, e):
        i = s._at(e.position())
        if i != s.hov: s.hov = i; s.update()
    def leaveEvent(s, e): s.hov = -1; s.update()
    def mousePressEvent(s, e):
        i = s._at(e.position())
        if i >= 0: s.chosen.emit(s.items[i][1])

LIST_CSS = ("QListWidget{background:#fff;border:1px solid #d4ddc9;border-radius:8px;font-size:%dpx;outline:0;padding:3px}QListWidget::item{padding:%dpx %dpx;border-radius:6px}"
            "QListWidget::item:hover{background:#edf3e4}QListWidget::item:selected{background:#0f5132;color:#fff}QScrollBar:vertical{width:8px;background:transparent;margin:4px 1px}"
            "QScrollBar::handle:vertical{background:#c3d0b6;border-radius:3px;min-height:24px}QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}")
class TranslatePopup(Popup):
    changed = pyqtSignal()
    def __init__(s, cfg, k):
        S = lambda v: int(v * k); fs = max(10, int(12.5 * k)); super().__init__(S(366), S(318)); s.cfg = cfg
        G = lambda x, y, w, h: (M + S(x), M + S(y), S(w), S(h))
        def lab(txt, x, y, w):
            l = QLabel(txt, s); l.setGeometry(*G(x, y, w, 18)); l.setStyleSheet(f"color:#6b7d6e;font-weight:bold;font-size:{fs - 2}px;background:transparent"); return l
        lab(t("From").upper(), 14, 10, 150); lab(t("To").upper(), 200, 10, 150)
        s.lf, s.lt = QListWidget(s), QListWidget(s); css = LIST_CSS % (fs, S(4), S(8))
        for lw, x in ((s.lf, 12), (s.lt, 198)):
            lw.setGeometry(*G(x, 30, 156, 176)); lw.setStyleSheet(css); lw.setFocusPolicy(Qt.FocusPolicy.NoFocus); lw.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for row in [langs.AUTO] + langs.L:
            label = t("Auto-detect") if row[0] == "auto" else row[1]
            for lw in (s.lf, s.lt):
                if row[0] == "auto" and lw is s.lt: continue
                it = QListWidgetItem(label); it.setData(Qt.ItemDataRole.UserRole, row[0]); lw.addItem(it)
        s.sw = QPushButton(s); s.sw.setGeometry(*G(166, 100, 30, 30)); s.sw.setFocusPolicy(Qt.FocusPolicy.NoFocus); s.sw.setIcon(icons.qicon("swap", "#0f5132", S(16))); s.sw.setCursor(Qt.CursorShape.PointingHandCursor)
        s.sw.setStyleSheet("QPushButton{background:#fff;border:1px solid #cdd9bf;border-radius:15px}QPushButton:hover{background:#edf3e4}")
        s.cv = QCheckBox(t("Translate my voice"), s); s.cv.setGeometry(*G(14, 214, 340, 22)); s.cv.setFocusPolicy(Qt.FocusPolicy.NoFocus); s.cv.setStyleSheet(f"color:#123d1e;font-size:{fs}px;font-weight:600;background:transparent")
        s.hint = QLabel(s); s.hint.setGeometry(*G(14, 240, 340, 40)); s.hint.setWordWrap(True); s.hint.setStyleSheet(f"color:#123d1e;font-size:{fs - 1}px;background:transparent")
        s.info = QLabel(t("Online when the internet works, otherwise the offline pack (Settings > Translation)."), s); s.info.setGeometry(*G(14, 280, 340, 32)); s.info.setWordWrap(True)
        s.info.setStyleSheet(f"color:#6b7d6e;font-size:{fs - 2}px;background:transparent"); s.refresh()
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
        s.hint.setText(t("Typed text: select it, press {key} to replace it with the translation.").format(key=f"<b>{nice(s.cfg.get('hk_translate', ''))}</b>"))

class Bubble(Popup):
    def __init__(s, k=1.0):
        s.k = k; super().__init__(int(220 * k), int(36 * k)); s.kind, s.text, s.t0 = "info", "", 0; s.hide_t = QTimer(s); s.hide_t.setSingleShot(True); s.hide_t.timeout.connect(s.hide)
        s.tick = QTimer(s); s.tick.timeout.connect(s.update)
    def show_msg(s, tb, text, kind="info", ms=0):
        k = s.k; s.text, s.kind = text, kind
        w = min(int(440 * k), max(int(120 * k), QFontMetrics(font(SANS, 12 * k, True)).horizontalAdvance(text) + int(66 * k))); s.set_box(w, int(36 * k))
        if kind == "rec": s.t0 = time.time()
        s.tick.start(250) if kind == "rec" else s.tick.stop()
        was = s.isVisible(); s.place(tb, gap=8); s.show(); s.raise_(); s.update(); s.hide_t.stop()
        if not was: pop_in(s, 6, 140)
        if ms: s.hide_t.start(ms)
    def draw(s, p):
        k, h = s.k, s.box.height(); r = s.box; err = s.kind in ("rec", "err")
        p.setBrush(QColor("#d6202f") if err else QColor("#2f7a4f")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(r.x() + 16 * k, r.y() + h / 2), 4.5 * k, 4.5 * k)
        p.setPen(QColor("#b3131f") if s.kind == "err" else TXT); p.setFont(font(SANS, 12 * k, True)); p.drawText(QRect(r.x() + int(30 * k), r.y(), r.width() - int(36 * k), h), Qt.AlignmentFlag.AlignVCenter, s.text)
        if s.kind == "rec":
            sec = int(time.time() - s.t0); p.setFont(font(MONO, 10.5 * k)); p.setPen(GRAY)
            p.drawText(QRect(r.x(), r.y(), r.width() - int(10 * k), h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{sec // 60}:{sec % 60:02d}")

class Toolbar(QWidget):
    lang_changed = pyqtSignal(str); translate_changed = pyqtSignal(); settings_req = pyqtSignal(); history_req = pyqtSignal(); quit_req = pyqtSignal(); moved = pyqtSignal(); autohide_changed = pyqtSignal()
    def __init__(s, cfg):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.cfg, s.state, s.levels, s.drag, s.hover, s.note = cfg, "idle", [0.0] * 9, None, None, ""
        s.pc, s.p0, s.dragging = None, None, False; s.lp = s.tp = s.mp = None; s.bubble = None; s.logo = logo_pixmap(); s.hv, s.ripples = {}, []
        s.stage, s.stage_t, s.last_act, s.micw = 0, 0.0, time.time(), 90.0
        s.fx = QTimer(s); s.fx.timeout.connect(s._fx); s.anim = QTimer(s); s.anim.timeout.connect(s.update)
        s.poll = QTimer(s); s.poll.timeout.connect(s._outside); s.poll.start(80); s.top = QTimer(s); s.top.timeout.connect(s._keep_top); s.top.start(3000)
        s.idle = QTimer(s); s.idle.timeout.connect(s._idle_tick); s.idle.start(400)
        s.setMouseTracking(True); s.apply_scale()
    # ---------- geometry ----------
    def collapsed(s): return bool(s.cfg.get("collapsed")) or s.stage == 2
    def apply_scale(s):
        k = max(0.5, min(1.6, s.cfg.get("ui_scale", 78) / 100)); s.k = k; s.box_h = int(52 * k); s.logo = logo_pixmap()
        fm = QFontMetrics(font(MONO, 12 * k, True)); lab = nice(s.cfg.get("ptt", "lalt"))
        s.mic_idle = max(int(84 * k), int(46 * k) + fm.horizontalAdvance(lab) + int(14 * k)); s.mic_rec = s.mic_idle + int(52 * k)
        s.micw = float(s.mic_rec if s.state == "rec" else s.mic_idle)
        for pp in (s.lp, s.tp, s.mp):
            if pp: pp.hide(); pp.deleteLater()
        s.lp = s.tp = s.mp = None
        if s.bubble: s.bubble.hide(); s.bubble.deleteLater()
        s.bubble = Bubble(k); s._relayout()
    def widths(s):
        k = s.k
        return dict(logo=int(46 * k), lang=int(150 * k), tr=int(66 * k), mic=int(s.micw), hist=int(40 * k), gear=int(40 * k), arrow=int(34 * k))
    def cells(s):
        W = s.widths(); x, out = 0, {}
        for n in (["logo"] if s.collapsed() else ["logo", "lang", "tr", "mic", "hist", "gear", "arrow"]): out[n] = QRect(x, 0, W[n], s.box_h); x += W[n]
        return out
    def total(s): return sum(r.width() for r in s.cells().values())
    def _relayout(s): s.resize(s.total() + 2 * M, s.box_h + 2 * M); s.update()
    def capsule(s): return QRect(M, M, s.total(), s.box_h)
    def capsule_global(s): c = s.capsule(); return QRect(s.mapToGlobal(c.topLeft()), c.size())
    def _keep_top(s):
        if s.isVisible(): s.raise_()
    # ---------- painting ----------
    def _fit(s, p, text, w, px, bold=True, fam=MONO):
        f = font(fam, px, bold)
        while px > 7 and QFontMetrics(f).horizontalAdvance(text) > w: px -= 0.5; f = font(fam, px, bold)
        p.setFont(f)
    def _hl(s, r, n, p, hv, pressed):
        hr = QRectF(r).adjusted(3 * s.k, 5 * s.k, -3 * s.k, -5 * s.k); col = lerp(WHITE, HOVER, hv)
        if pressed: col = PRESS
        if hv > 0.01 or pressed: p.setPen(Qt.PenStyle.NoPen); p.setBrush(col); p.drawRoundedRect(hr, 8 * s.k, 8 * s.k)
        return hr
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.TextAntialiasing); k = s.k; c = s.cells()
        cap = s.capsule(); soft_card(p, cap, 13 * k, blur=9, alpha=52); p.translate(M, M); lang = s.cfg["lang"]; now = time.time()
        for n, r in c.items():
            hv = s.hv.get(n, 0.0); pressed = s.pc == n and not s.dragging
            if n in ("lang", "tr", "hist", "gear", "arrow") or (n == "logo" and s.collapsed()): hr = s._hl(r, n, p, hv, pressed)
            else: hr = QRectF(r)
            for rc, pos, t0 in s.ripples:                                                                                   # touch ripple
                if rc != n: continue
                age = (now - t0) / 0.5; p.save(); path = QPainterPath(); path.addRoundedRect(QRectF(r).adjusted(3 * k, 5 * k, -3 * k, -5 * k), 8 * k, 8 * k); p.setClipPath(path)
                col = QColor(15, 81, 50, int(70 * max(0.0, 1 - age))); p.setBrush(col); p.setPen(Qt.PenStyle.NoPen); rad = max(r.width(), r.height()) * 1.1 * (1 - (1 - min(age, 1.0)) ** 3); p.drawEllipse(pos, rad, rad); p.restore()
        # logo
        r = c["logo"]; lg = s.logo or app_icon()[1]; ls = int(30 * k); sc = lg.scaled(ls, ls, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        p.drawPixmap(r.x() + (r.width() - sc.width()) // 2, r.y() + (r.height() - sc.height()) // 2, sc)
        if s.collapsed(): return
        for n in ("logo", "tr", "mic", "gear"):                                                                            # group dividers
            x = c[n].right(); p.setPen(QPen(LINE, 1)); p.drawLine(x, int(12 * k), x, s.box_h - int(12 * k))
        r = c["lang"]; icons.draw_icon(p, "globe", r.x() + 11 * k, r.center().y() - 9 * k, 18 * k, TXT)
        p.setPen(GRAY); p.setFont(font(SANS, 9.5 * k)); p.drawText(QRectF(r.x() + 36 * k, r.y() + 8 * k, 90 * k, 15 * k), Qt.AlignmentFlag.AlignVCenter, t("Language"))
        p.setPen(TXT); p.setFont(font(SANS, 12.5 * k, True)); p.drawText(QRectF(r.x() + 36 * k, r.y() + 22 * k, 92 * k, 22 * k), Qt.AlignmentFlag.AlignVCenter, t("Unicode") if lang == "uni" else t("English"))
        icons.draw_icon(p, "chev_u" if (s.lp and s.lp.isVisible()) else "chev_d", r.right() - 20 * k, r.center().y() - 6 * k, 12 * k, GRAY, 2.2)
        r = c["tr"]; on = s.cfg.get("tr_voice"); col = TXT if on else GRAY
        icons.draw_icon(p, "translate", r.center().x() - 9 * k, r.y() + 9 * k, 18 * k, col, 1.9)
        lbl = f"{langs.short(s.cfg['tr_from'])}>{langs.short(s.cfg['tr_to'])}" if on else t("Translate"); p.setPen(col); s._fit(p, lbl, r.width() - 6 * k, 9.5 * k, True, SANS)
        p.drawText(QRectF(r.x(), r.y() + 29 * k, r.width(), 16 * k), Qt.AlignmentFlag.AlignCenter, lbl)
        r = c["mic"]; label = nice(s.cfg.get("ptt", "lalt")); pill = QRectF(r).adjusted(4 * k, 6 * k, -4 * k, -6 * k)
        if s.state in ("rec", "proc"):
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(GREEN if s.state == "rec" else GREEN2); p.drawRoundedRect(pill, 9 * k, 9 * k)
            icons.draw_icon(p, "mic", pill.x() + 9 * k, pill.center().y() - 9 * k, 18 * k, "#ffffff", 2.0)
            if s.state == "rec":
                t_ = time.time()
                for i in range(6):
                    lv = min(1.0, s.levels[i + 3] * 9); hgt = (4 + 16 * lv * (0.55 + 0.45 * math.sin(t_ * 9 + i * 1.3))) * k
                    p.fillRect(QRectF(pill.x() + 32 * k + i * 6 * k, pill.center().y() - hgt / 2, 3 * k, max(4 * k, hgt)), QColor("#bfe3a8"))
                p.setPen(QColor("#ffffff")); s._fit(p, label, r.width() - 78 * k, 11 * k); p.drawText(QRectF(pill.x() + 72 * k, pill.y(), pill.width() - 74 * k, pill.height()), Qt.AlignmentFlag.AlignVCenter, label)
                a = 0.5 + 0.5 * math.sin(t_ * 5); dot = QColor("#ff6b6b"); dot.setAlpha(int(130 + 120 * a)); p.setBrush(dot); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(pill.right() - 8 * k, pill.y() + 8 * k), (2.4 + 1.4 * a) * k, (2.4 + 1.4 * a) * k)
            else: p.setPen(QColor("#ffffff")); p.setFont(font(MONO, 13 * k, True)); p.drawText(QRectF(pill.x() + 34 * k, pill.y(), 60 * k, pill.height()), Qt.AlignmentFlag.AlignVCenter, "· · ·")
        else:
            hv = s.hv.get("mic", 0.0); p.setPen(QPen(lerp(QColor("#d4ddc9"), QColor("#9db98f"), hv), 1)); p.setBrush(lerp(QColor("#f7faf2"), HOVER, hv)); p.drawRoundedRect(pill, 9 * k, 9 * k)
            icons.draw_icon(p, "mic", pill.x() + 9 * k, pill.center().y() - 9 * k, 18 * k, TXT, 2.0)
            if s.note: p.setPen(QColor("#b3131f")); s._fit(p, s.note, pill.width() - 34 * k, 11 * k); p.drawText(QRectF(pill.x() + 32 * k, pill.y(), pill.width() - 34 * k, pill.height()), Qt.AlignmentFlag.AlignVCenter, s.note)
            else: p.setPen(TXT); s._fit(p, label, pill.width() - 38 * k, 12 * k); p.drawText(QRectF(pill.x() + 32 * k, pill.y(), pill.width() - 34 * k, pill.height()), Qt.AlignmentFlag.AlignVCenter, label)
        icons.draw_icon(p, "clock", c["hist"].center().x() - 9 * k, c["hist"].center().y() - 9 * k, 18 * k, TXT)
        icons.draw_icon(p, "gear", c["gear"].center().x() - 9 * k, c["gear"].center().y() - 9 * k, 18 * k, TXT)
        icons.draw_icon(p, "chev_r", c["arrow"].center().x() - 7 * k, c["arrow"].center().y() - 7 * k, 14 * k, TXT, 2.3)
    # ---------- state ----------
    def set_state(s, st):
        s.state = st; s.touch()
        if st == "rec": s.anim.start(55)
        else: s.anim.stop(); s.levels = [0.0] * 9
        s.fx.start(16); s.update()
    def set_note(s, txt):
        if txt != s.note: s.note = txt; s.update()
    def push_level(s, v): s.levels = s.levels[1:] + [v]
    def say(s, text, kind="info", ms=2500): s.touch(); s.bubble.show_msg(s, text, kind, ms)
    def hide_bubble(s): s.bubble.hide()
    def touch(s): s.last_act = time.time()
    def fade_in(s): s.setWindowOpacity(0.0); s.fx.start(16)
    # ---------- auto-hide (watermark) ----------
    def set_stage(s, n):
        s.stage, s.stage_t = n, time.time(); s._close_popups(); s.bubble.hide(); s._relayout(); s.fx.start(16)
    def reveal(s):
        s.cfg["collapsed"] = False; s.touch(); s.set_stage(0)
    def _target_opacity(s):
        if s.stage == 0 or s.state != "idle": return 1.0
        return 0.62 if s.hover else 0.2
    def _idle_tick(s):
        secs = s.cfg.get("autohide", 0); now = time.time()
        busy = s.state != "idle" or s.hover is not None or s.dragging or any(pp and pp.isVisible() for pp in (s.lp, s.tp, s.mp))
        if busy: s.last_act = now; return
        if s.stage == 0 and secs > 0 and now - s.last_act > secs: s.set_stage(1)
        elif s.stage == 1 and now - s.stage_t > 6: s.set_stage(2)
    def _fx(s):
        """Advance hover transitions, ripples and the fade; stops itself when nothing moves."""
        busy = False
        for n in s.cells():
            cur = s.hv.get(n, 0.0); tgt = 1.0 if n == s.hover else 0.0; nv = cur + (tgt - cur) * 0.32
            if abs(nv - tgt) < 0.03: nv = tgt
            else: busy = True
            s.hv[n] = nv
        now = time.time(); s.ripples = [r for r in s.ripples if now - r[2] < 0.5]
        tgt_w = float(s.mic_rec if s.state == "rec" else s.mic_idle)
        if abs(s.micw - tgt_w) > 0.5: s.micw += (tgt_w - s.micw) * 0.3; busy = True; s._relayout()
        elif s.micw != tgt_w: s.micw = tgt_w; s._relayout()
        op = s.windowOpacity(); tg = s._target_opacity(); nv = op + (tg - op) * 0.22
        if abs(nv - tg) < 0.01: nv = tg
        else: busy = True
        if abs(nv - op) > 0.001: s.setWindowOpacity(nv)
        if not busy and not s.ripples and not s.anim.isActive() and s.state != "rec": s.fx.stop()
        s.update()
    # ---------- popups ----------
    def _close_popups(s, keep=None):
        for pp in (s.lp, s.tp, s.mp):
            if pp and pp is not keep and pp.isVisible(): pp.hide()
        s.update()
    def _cell_gx(s, n): return s.mapToGlobal(QPoint(M + s.cells()[n].x(), 0)).x()
    def _toggle_lang(s):
        if s.lp and s.lp.isVisible(): s.lp.hide(); s.update(); return
        s._close_popups(); items = [("item", "uni", t("Unicode (Bangla)"), s.cfg["lang"] == "uni", ""), ("item", "en", t("English"), s.cfg["lang"] == "en", "")]
        s.lp = MenuPopup(items, int(208 * s.k), s.k); s.lp.chosen.connect(s._picked); s.lp.place(s, s._cell_gx("lang")); s.lp.show(); pop_in(s.lp); s.update()
    def _picked(s, key): s.lp.hide(); s.lang_changed.emit(key); s.update()
    def _toggle_tr(s):
        if s.tp and s.tp.isVisible(): s.tp.hide(); s.update(); return
        s._close_popups()
        if not s.tp: s.tp = TranslatePopup(s.cfg, s.k); s.tp.changed.connect(lambda: (s.translate_changed.emit(), s.update()))
        s.tp.refresh(); s.tp.place(s, s._cell_gx("tr")); s.tp.show(); pop_in(s.tp, 10, 180); s.update()
    def _open_menu(s):
        if s.mp and s.mp.isVisible(): s.mp.hide(); return
        s._close_popups(); ah = s.cfg.get("autohide", 0)
        items = [("head", t("Toolbar")), ("item", "hide", t("Hide now"), False, ""), ("sep",), ("head", t("Auto-hide after")), ("item", "ah0", t("Never"), ah == 0, ""),
                 ("item", "ah3", t("3 seconds"), ah == 3, ""), ("item", "ah4", t("4 seconds"), ah == 4, ""), ("item", "ah5", t("5 seconds"), ah == 5, ""), ("item", "ah10", t("10 seconds"), ah == 10, ""),
                 ("sep",), ("item", "history", t("History"), False, ""), ("item", "settings", t("Settings"), False, ""), ("item", "quit", t("Quit"), False, "")]
        s.mp = MenuPopup(items, int(210 * s.k), s.k); s.mp.chosen.connect(s._menu_pick); pos = QCursor.pos(); s.mp.place(s, pos.x() - s.mp.box.width() // 2); s.mp.show(); pop_in(s.mp); s.update()
    def _menu_pick(s, key):
        s.mp.hide()
        if key == "hide": s.set_stage(1)
        elif key.startswith("ah"): s.cfg["autohide"] = int(key[2:]); s.touch(); s.autohide_changed.emit()
        elif key == "history": s.history_req.emit()
        elif key == "settings": s.settings_req.emit()
        elif key == "quit": s.quit_req.emit()
    def _outside(s):
        pops = [pp for pp in (s.lp, s.tp, s.mp) if pp and pp.isVisible()]
        if not pops or not _lmb_down(): return
        pos = QCursor.pos()
        if not (s.capsule_global().contains(pos) or any(pp.frameGeometry().adjusted(M, M, -M, -M).contains(pos) for pp in pops)): s._close_popups()
    # ---------- mouse: press anywhere and drag to move; a short click presses the button ----------
    def _hit(s, pos):
        pos = QPoint(int(pos.x()) - M, int(pos.y()) - M)
        for n, r in s.cells().items():
            if r.contains(pos): return n
    def enterEvent(s, e): s.touch(); s.fx.start(16)
    def mouseMoveEvent(s, e):
        if s.pc is not None and e.buttons() & Qt.MouseButton.LeftButton:
            if not s.dragging and (e.globalPosition() - s.p0).manhattanLength() > 6: s.dragging = True; s._close_popups(); s.bubble.hide()
            if s.dragging: s.move((e.globalPosition() - s.drag).toPoint())
            return
        h = s._hit(e.position())
        if h != s.hover: s.hover = h; s.fx.start(16); s.update()
    def leaveEvent(s, e): s.hover = None; s.touch(); s.fx.start(16); s.update()
    def mousePressEvent(s, e):
        s.touch()
        if e.button() == Qt.MouseButton.RightButton: s._open_menu(); return
        if e.button() != Qt.MouseButton.LeftButton: return
        s.pc = s._hit(e.position()) or "logo"; s.p0 = e.globalPosition(); s.drag = e.globalPosition() - QPointF(s.pos()); s.dragging = False
        if s.stage == 0: s.ripples.append((s.pc, QPointF(e.position().x() - M, e.position().y() - M), time.time())); s.fx.start(16)
        s.update()
    def mouseDoubleClickEvent(s, e):
        if e.button() == Qt.MouseButton.LeftButton and s.stage >= 1: s.pc = None; s.reveal()
    def mouseReleaseEvent(s, e):
        n, s.pc = s.pc, None; s.update()
        if e.button() != Qt.MouseButton.LeftButton or n is None: return
        if s.dragging: s.dragging = False; s.moved.emit(); return
        if s.stage >= 1: return                                          # watermark mode: ignore single clicks, a double-click brings the toolbar back
        if n == "lang": s._toggle_lang()
        elif n == "tr": s._toggle_tr()
        elif n == "hist": s._close_popups(); s.history_req.emit()
        elif n == "gear": s._close_popups(); s.settings_req.emit()
        elif n == "arrow": s._close_popups(); s.cfg["collapsed"] = True; s.hover = None; s._relayout(); s.moved.emit()
        elif n == "logo" and s.cfg.get("collapsed"): s.cfg["collapsed"] = False; s.hover = None; s._relayout(); s.moved.emit()
    def default_pos(s):
        a = QGuiApplication.primaryScreen().availableGeometry(); return QPoint(a.center().x() - s.width() // 2, a.bottom() - s.height() - 36)
