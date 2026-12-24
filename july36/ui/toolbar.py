import math, sys, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint, QPointF, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QPainter, QCursor, QGuiApplication, QFontMetrics, QColor, QPen
import os
from ..keyboard.layout import effective
from ..settings import DATA
from PyQt6.QtWidgets import QDialog, QLineEdit, QListWidget, QMessageBox, QGridLayout, QScrollArea, QStackedWidget, QFrame, QHBoxLayout, QVBoxLayout, QPushButton, QInputDialog, QWidget, QListWidget, QListWidgetItem, QCheckBox, QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QMenu
from .theme import *
from . import icons, style
from ..translate import langs
from ..keyboard import nice
from ..i18n import t as tr, digits

IS_WIN = sys.platform == "win32"
NOFOCUS = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus
LANG_ITEMS = [("en", "English", "Voice and typing"), ("uni", "Unicode", "Bijoy keyboard"), ("bl", "Banglish", "Type ami, get আমি")]
def lang_key(cfg): return "en" if cfg.get("lang") == "en" else ("bl" if cfg.get("layout") == "banglish" else "uni")
GAP = 12                                                 # the toolbar keeps this much room from the screen edges
RAD = 7                                                  # corner radius: nearly square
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

DARK_MENU = ("QMenu{background:#14171c;border:1px solid #2f3642;padding:3px;color:#e8edf5;font-size:12px}"
             "QMenu::item{padding:5px 18px 5px 8px;border-radius:3px;background:transparent;color:#e8edf5}"
             "QMenu::item:selected{background:#262c36}QMenu::item:disabled{color:#7d8898}"
             "QMenu::separator{height:1px;background:#2f3642;margin:3px 6px}")

from ..keyboard import inject

class Popup(QWidget):
    """Floating rounded panel that never steals keyboard focus from the app you are typing in."""
    R = 8; FILL = WHITE; EDGE = LINE
    def __init__(s, w, h):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.resize(w + 2 * M, h + 2 * M); s.box = QRect(M, M, w, h)
    def place(s, tb, gap=8, dx=0):
        g = tb.frameGeometry(); scr = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen(); a = scr.availableGeometry(); h, w = s.box.height(), s.box.width()
        x = g.x() + M + dx; top = g.y() + M - gap - h
        if top < a.top() + 4: top = g.y() + M + tb.box_h + gap
        x = min(max(a.left() + 4, x), a.right() - w - 4); s.move(x - M, top - M)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); surface(p, s.box, s.R, s.FILL, s.EDGE, True, M); p.translate(M, M); s.draw(p)
    def draw(s, p): pass

class LangPopup(Popup):
    chosen = pyqtSignal(str); FILL = QColor("#14171c"); EDGE = QColor("#323946")
    def __init__(s, cur, k):
        s.k = k; s.row = int(52 * k); super().__init__(int(236 * k), len(LANG_ITEMS) * s.row + int(12 * k)); s.cur = cur; s.hov = -1; s.setMouseTracking(True)
    def draw(s, p):
        k, R = s.k, s.row; pad = int(6 * k); ico = {"en": "globe", "uni": "keyboard", "bl": "sparkles"}
        for i, (key, main, sub) in enumerate(LANG_ITEMS):
            main, sub = tr(main), tr(sub); sel = key == s.cur
            r = QRectF(pad, pad + i * R, s.box.width() - 2 * pad, R)
            if sel: p.setBrush(QColor("#1f5aa6")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(r, 5 * k, 5 * k)
            elif i == s.hov: p.setBrush(QColor("#262c36")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(r, 5 * k, 5 * k)
            p.drawPixmap(int(r.x() + 12 * k), int(r.center().y() - 10 * k), icons.pixmap(ico[key], "#ffffff" if sel else "#aeb8c6", 20 * k, 2.0))
            tx = r.x() + 42 * k; tw = r.width() - 80 * k
            p.setPen(QColor("#ffffff") if sel else QColor("#eef2f8")); p.setFont(font(SANS, 14.5 * k, True)); p.drawText(QRectF(tx, r.y() + 8 * k, tw, 20 * k), Qt.AlignmentFlag.AlignVCenter, main)
            p.setPen(QColor("#c5d6ee") if sel else QColor("#8d98a8")); p.setFont(font(SANS, 11 * k)); p.drawText(QRectF(tx, r.y() + 28 * k, tw, 16 * k), Qt.AlignmentFlag.AlignVCenter, sub)
            if sel: p.drawPixmap(int(r.right() - 30 * k), int(r.center().y() - 9 * k), icons.pixmap("check", "#ffffff", 18 * k, 2.6))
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
        s.cv = QCheckBox(tr("Translate my voice as I speak")); s.cv.setFocusPolicy(Qt.FocusPolicy.NoFocus); s.cv.hide()                              # voice is switched off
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
    R = 7; FILL = QColor("#14171c"); EDGE = QColor("#323946")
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
            t = int(time.time() - s.t0); p.setPen(QColor("#eef2f8")); p.setFont(font(SANS, 13 * k, True)); p.drawText(QRectF(32 * k, 0, 46 * k, h), Qt.AlignmentFlag.AlignVCenter, digits(f"{t // 60}:{t % 60:02d}"))
            xr = s._xrect(); p.setBrush(QColor("#2b313b") if not s.xhov else QColor("#5a2a30")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(xr); p.drawPixmap(int(xr.center().x() - 7 * k), int(xr.center().y() - 7 * k), icons.pixmap("x", "#ff7b84" if s.xhov else "#aeb8c6", 14 * k, 2.6))
            return
        if s.kind == "err": p.drawPixmap(int(10 * k), int(cy - 8 * k), icons.pixmap("triangle-alert", RED_HEX, 16 * k, 2.2)); x0 = 32 * k
        elif s.kind == "proc": x0 = 14 * k
        else: x0 = 14 * k
        rt = (30 * k) if s.kind == "proc" else 0
        p.setPen(QColor("#ff7b84") if s.kind == "err" else QColor("#eef2f8")); p.setFont(font(SANS, 13 * k, s.kind != "info")); p.drawText(QRectF(x0, 0, s.box.width() - x0 - 10 * k - rt, h), Qt.AlignmentFlag.AlignVCenter, s.text)
        if s.kind == "proc":                                                                                      # close while typing / translating: throw the result away
            xr = s._xrect(); p.setBrush(QColor("#2b313b") if not s.xhov else QColor("#5a2a30")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(xr); p.drawPixmap(int(xr.center().x() - 7 * k), int(xr.center().y() - 7 * k), icons.pixmap("x", "#ff7b84" if s.xhov else "#aeb8c6", 14 * k, 2.6))

def caret_point():
    """Where the person is typing: the text caret of the active window (Windows), else the mouse pointer."""
    try:
        import ctypes
        from ctypes import wintypes
        class GTI(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD), ("hwndActive", wintypes.HWND), ("hwndFocus", wintypes.HWND), ("hwndCapture", wintypes.HWND),
                        ("hwndMenuOwner", wintypes.HWND), ("hwndMoveSize", wintypes.HWND), ("hwndCaret", wintypes.HWND), ("rcCaret", wintypes.RECT)]
        g = GTI(); g.cbSize = ctypes.sizeof(g)
        if ctypes.windll.user32.GetGUIThreadInfo(0, ctypes.byref(g)) and g.hwndCaret:
            pt = wintypes.POINT(g.rcCaret.left, g.rcCaret.bottom); ctypes.windll.user32.ClientToScreen(g.hwndCaret, ctypes.byref(pt))
            r = (QGuiApplication.screenAt(QPoint(pt.x, pt.y)) or QGuiApplication.primaryScreen()).devicePixelRatio()
            return QPoint(int(pt.x / r), int(pt.y / r) + 4)
    except Exception: pass
    p = QCursor.pos(); return QPoint(p.x() + 10, p.y() + 22)

class SuggestPopup(Popup):
    """White list of up to 6 numbered suggestions; the + on top saves a shortcut word."""
    def __init__(s, k):
        s.k = k; super().__init__(int(190 * k), int(40 * k)); s.words, s.i, s.tb = [], 0, None
        s.t = QTimer(s); s.t.setSingleShot(True); s.t.timeout.connect(s.hide)
    def show_words(s, tb, words, i):
        if len(words) < 2:
            if not s.geometry().contains(QCursor.pos()): s.hide()      # a click on + must not lose the popup
            return
        s.tb, s.words, s.i = tb, words, i; k = s.k
        w = max(int(120 * k), max(QFontMetrics(font(SANS, 14 * k)).horizontalAdvance(x) for x in words) + int(40 * k)); h = int((len(words) * 24 + 22) * k)
        s.box = QRect(M, M, w, h); s.resize(w + 2 * M, h + 2 * M)
        pt = caret_point(); a = (QGuiApplication.screenAt(pt) or QGuiApplication.primaryScreen()).availableGeometry()
        x = max(a.left(), min(pt.x() - M, a.right() - s.width())); y = pt.y() - M
        if y + s.height() > a.bottom(): y = pt.y() - s.height() - 30                        # no room below: show above the line
        s.move(x, y)
        s.show(); s.raise_(); s.update(); s.t.start(5000)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); k, w = s.k, s.box.width()
        surface(p, s.box, 0, QColor(255, 255, 255, 245), QColor("#d5dae0"), True, M); p.translate(M, M)
        p.setPen(MUTED); p.setFont(font(SANS, 10 * k)); p.drawText(QRectF(7 * k, 0, w - 24 * k, 19 * k), Qt.AlignmentFlag.AlignVCenter, s.words[-1])     # what you typed
        p.setPen(QColor("#1f5aa6")); p.setFont(font(SANS, 14 * k, True)); p.drawText(QRectF(0, 0, w - 7 * k, 19 * k), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "+")
        for n, word in enumerate(s.words):
            r = QRectF(2, (20 + n * 24) * k, w - 4, 24 * k)
            if n == s.i: p.fillRect(r, QColor("#e3eefc"))
            p.setFont(font(SANS, 9 * k)); p.setPen(MUTED); p.drawText(r.adjusted(5 * k, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, str(n + 1))
            p.setFont(font(SANS, 14 * k)); p.setPen(INK); p.drawText(r.adjusted(22 * k, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, word)
    def mousePressEvent(s, e):
        if e.position().y() - M < 20 * s.k and s.tb: s.hide(); s.tb.add_shortcut()

class ShortcutDialog(QDialog):
    """Save your own words: type the short key, Tab in the suggestion box gives the full text."""
    def __init__(s, tb):
        super().__init__(None, Qt.WindowType.WindowStaysOnTopHint); s.tb = tb; s.setWindowTitle("Bayannor Kontho: My words"); s.setFixedWidth(360)
        s.setStyleSheet("QDialog{background:#ffffff}QLabel{color:#17222f}QLineEdit,QListWidget{background:#ffffff;color:#17222f;border:1px solid #cdd4dc;border-radius:4px;padding:6px}"
                        "QPushButton{background:#f4f6f8;color:#17222f;border:1px solid #cdd4dc;border-radius:4px;padding:7px 14px}QPushButton#go{background:#1f5aa6;color:#ffffff}")
        v = QVBoxLayout(s); v.setContentsMargins(18, 16, 18, 16); v.setSpacing(8); v.addWidget(QLabel("<b style='font-size:15px'>Add your own word</b>"))
        s.key = QLineEdit(); s.key.setPlaceholderText("Short key, letters only (example: mda)"); v.addWidget(s.key)
        s.val = QLineEdit(); s.val.setPlaceholderText("Full text (your name, address, reply)"); v.addWidget(s.val)
        add = QPushButton("Save"); add.setObjectName("go"); add.clicked.connect(s.save); v.addWidget(add)
        s.msg = QLabel(""); v.addWidget(s.msg); s.items = QListWidget(); s.items.setFixedHeight(120); v.addWidget(s.items)
        rm = QPushButton("Delete selected"); rm.clicked.connect(s.delete); v.addWidget(rm); s.fill()
    def fill(s):
        s.items.clear(); s.items.addItems([f"{k}  →  {x if isinstance(x, str) else '  |  '.join(x)}" for k, x in s.tb.cfg.get("shortcuts", {}).items()])
    def save(s):
        k, x = s.key.text().strip().lower(), s.val.text().strip()
        if not (k.isascii() and k.isalpha() and x): s.msg.setText("Use English letters for the key, and fill both boxes."); return
        d = s.tb.cfg.setdefault("shortcuts", {}); old = d.get(k, []); old = [old] if isinstance(old, str) else old
        if len(old) >= 7: s.msg.setText("This key already has 7 texts."); return
        d[k] = old + [x] if x not in old else old; s.tb.shortcut_added.emit(); s.val.clear(); s.msg.setText("Saved ✓"); s.fill()
    def delete(s):
        it = s.items.currentItem()
        if it: s.tb.cfg["shortcuts"].pop(it.text().split("  →  ")[0], None); s.tb.shortcut_added.emit(); s.fill()

class PickPanel(Popup):
    """Emoji, symbols and an on-screen Bangla keyboard. Never takes focus, so a click types into the person's app."""
    KEYS = (((0x29,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0B,0x0C,0x0D), "`1234567890-=", '~!@#$%^&*()_+'),
            ((0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1A,0x1B), "qwertyuiop[]", "QWERTYUIOP{}"),
            ((0x1E,0x1F,0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28), "asdfghjkl;'", 'ASDFGHJKL:"'),
            ((0x2C,0x2D,0x2E,0x2F,0x30,0x31,0x32,0x33,0x34,0x35), "zxcvbnm,./", "ZXCVBNM<>?"))
    def keyboard(s):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(3); s.shift = s.bn = False; s.caps = []
        def key(row, text, width, fn):
            b = QPushButton(text); b.setFixedHeight(34); b.setMinimumWidth(width); b.clicked.connect(lambda _: fn()); row.addWidget(b, width); return b
        for n, (codes, low, up) in enumerate(s.KEYS):
            row = QHBoxLayout(); row.setSpacing(3); v.addLayout(row)
            if n == 1: key(row, "Tab", 46, lambda: inject.tap(0x09))
            if n == 3: s.sb = key(row, "⇧ Shift", 70, s.flip_shift)
            for sc, a, b in zip(codes, low, up):
                cap = key(row, a, 30, lambda: None); cap.clicked.connect(lambda _, c=cap: s.type_cap(c)); s.caps.append((cap, sc, a, b))
            if n == 0: key(row, "⌫", 54, lambda: s.send("⌫"))
            if n == 2: key(row, "Enter ⏎", 62, lambda: s.send("⏎"))
        row = QHBoxLayout(); row.setSpacing(3); v.addLayout(row)
        s.lb = key(row, "English → বাংলা", 130, s.flip_lang); key(row, "Space", 300, lambda: s.send("␣")); key(row, "।", 40, lambda: s.send("।"))
        s.layout_map = effective(os.path.join(DATA, "layout.json"), "bijoy"); return w
    def type_cap(s, cap):
        s.send(cap.property("out") or cap.text().replace("&&", "&"))
        if s.shift: s.flip_shift()
    def flip_shift(s): s.shift = not s.shift; s.relabel()
    def flip_lang(s): s.bn = not s.bn; s.lb.setText("বাংলা → English" if s.bn else "English → বাংলা"); s.relabel()
    def relabel(s):
        for cap, sc, a, b in s.caps:
            e = s.layout_map.get(sc); ch = (e[1 if s.shift else 0] if e and s.bn else "") or (b if s.shift else a)
            cap.setProperty("out", ch); cap.setText(ch.replace("&", "&&"))
    PAGES = (("😊 ইমোজি", "😀 😁 😂 🤣 😊 😍 😘 😎 🤔 😢 😭 😡 👍 👎 👏 🙏 🤝 💪 ❤️ 💔 🔥 ✨ 🎉 🎁 ✅ ❌ ⭐ 📌 📞 📦 🚚 💰"),
             ("Ω সিম্বল", "৳ $ € £ % ‰ ° ± × ÷ = ≠ ≤ ≥ ≈ ∞ √ π → ← ↑ ↓ ⇒ • · … — – । ॥ © ® ™ § ¶ † ✓ ✗ ★ ☆ ● ■ ▲ ◆ “ ” ‘ ’"),
             ("⌨ কিবোর্ড", ""))
    def __init__(s):
        super().__init__(600, 270); s.setStyleSheet("QPushButton{background:#ffffff;border:1px solid #e1e6ec;border-radius:3px;color:#17222f;font-size:15px}"
                                                    "QPushButton:hover{background:#e3eefc}QPushButton:checked{background:#1f5aa6;color:#ffffff}")
        v = QVBoxLayout(s); v.setContentsMargins(M + 6, M + 6, M + 6, M + 6); top = QHBoxLayout(); v.addLayout(top); s.stack = QStackedWidget(); v.addWidget(s.stack); s.tabs = []
        for n, (name, chars) in enumerate(s.PAGES):
            b = QPushButton(name); b.setCheckable(True); b.setFixedHeight(26); b.clicked.connect(lambda _, n=n: s.page(n)); top.addWidget(b); s.tabs.append(b)
            if not chars: s.stack.addWidget(s.keyboard()); continue
            area = QScrollArea(); area.setWidgetResizable(True); area.setFrameShape(QFrame.Shape.NoFrame); w = QWidget(); g = QGridLayout(w); g.setSpacing(2); g.setContentsMargins(0, 0, 0, 0)
            for i, ch in enumerate(chars.split()):
                c = QPushButton(ch); c.setFixedSize(31, 30); c.clicked.connect(lambda _, ch=ch: s.send(ch)); g.addWidget(c, i // 17, i % 17)
            area.setWidget(w); s.stack.addWidget(area)
        x = QPushButton("✕"); x.setFixedSize(26, 26); x.clicked.connect(s.hide); top.addWidget(x); s.page(0)
    def page(s, n):
        s.stack.setCurrentIndex(n)
        for i, b in enumerate(s.tabs): b.setChecked(i == n)
    def send(s, ch):
        if ch == "⌫": inject.tap(0x08)
        elif ch == "⏎": inject.tap(0x0D)
        else: inject.send_unicode(" " if ch == "␣" else ch)
    def paintEvent(s, e):
        p = QPainter(s); surface(p, QRect(M, M, s.width() - 2 * M, s.height() - 2 * M), 4, QColor("#ffffff"), QColor("#d5dae0"), True, M)

class Toolbar(QWidget):
    lang_changed = pyqtSignal(str); study_req = pyqtSignal(); mode_changed = pyqtSignal(str); translate_changed = pyqtSignal(); settings_req = pyqtSignal(); guide_req = pyqtSignal(); history_req = pyqtSignal(); moved = pyqtSignal(); quit_req = pyqtSignal(); cancel_req = pyqtSignal(); tr_open = pyqtSignal(); shortcut_added = pyqtSignal(); mic_start = pyqtSignal(); mic_stop = pyqtSignal(); update_req = pyqtSignal(); restart_req = pyqtSignal()
    def __init__(s, cfg):
        super().__init__(None, NOFOCUS); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        s.cfg, s.state, s.levels, s.drag, s.hover, s.note = cfg, "idle", [0.0] * 9, None, None, ""
        s.pc, s.p0, s.dragging = None, None, False; s.lp = s.tp = None; s.bubble = None; s.logo = logo_pixmap(); s.hv, s.ripples = {}, []
        s.faded, s.t_act, s.t_fade, s.menu_open, s._ofade = False, time.time(), 0.0, False, None; s.expanded = False; s.t_exp = 0.0
        s.tuck, s._tuck_to = 0.0, 0.0; s.tk = QTimer(s); s.tk.timeout.connect(s._tuck_step)                     # 0 = arrow out, 1 = tucked into the edge
        s.side = "right"; s.full_pos = QPoint(*cfg["full_pos"]) if cfg.get("full_pos") else None          # screen edge the logo + arrow sits on; where the full bar was
        s.fx = QTimer(s); s.fx.timeout.connect(s._fx)
        s.anim = QTimer(s); s.anim.timeout.connect(s.update)
        s.poll = QTimer(s); s.poll.timeout.connect(s._outside); s.top = QTimer(s); s.top.timeout.connect(s._keep_top); s.top.start(5000)
        s.idle = QTimer(s); s.idle.timeout.connect(s._idle_tick); s.idle.start(800)
        s.setMouseTracking(True); s.apply_scale()
    # ---- geometry ----
    def apply_scale(s):
        """Size: overall scale (ui_scale), plus a separate width and height (tb_w, tb_h, in %). Narrower or lower = tighter cells; the text fits itself to the room."""
        k = max(0.5, min(1.6, s.cfg.get("ui_scale", 90) / 100)); s.k = k; kw = max(0.6, min(1.5, s.cfg.get("tb_w", 100) / 100)); kh = max(0.7, min(1.5, s.cfg.get("tb_h", 100) / 100))
        s.box_h = int(30 * k * kh)
        s.ke = k * min(1.0, kw, kh)                 # everything INSIDE the cells (icons, text, gaps) shrinks together with a narrower or lower bar, so nothing gets cut off
        base = dict(handle=3, mic=26, lang=44, pause=26, tr=24, hist=26, gear=24, logo=28, close=24)
        s.W = {n: max(int(24 * k), int(v * k * kw)) for n, v in base.items()}
        fm = QFontMetrics(font(SANS, 12.5 * s.ke, True)); s.W["lang"] = int(max(fm.horizontalAdvance(x) for x in ("English", "Unicode", "Banglish", "বাংলা")) + 50 * s.ke)
        s.resize(s.total() + s._wpad(), s.box_h + 2 * M)
        for pp in (s.lp, s.tp):
            if pp: pp.hide(); pp.deleteLater()
        s.lp = s.tp = None
        if s.bubble: s.bubble.hide(); s.bubble.deleteLater()
        s.bubble = Bubble(k); s.bubble.cancel.connect(s.cancel_req.emit); s.logo = logo_pixmap()
        if getattr(s, "sg", None): s.sg.hide(); s.sg.deleteLater()
        s.sg = SuggestPopup(k)
    def _rec_text(s):
        return f"Hold {nice(s.cfg.get('ptt', 'ctrl+space'))} & Speak: {'en-US' if s.cfg['lang'] == 'en' else 'bn-BD'}" if s.state == "rec" else "Typing..."
    def cells(s):
        x, out = 0, {}
        if s.state in ("rec", "proc"):                                     # voice mode: stop button + one line of help
            a = int(34 * s.k); mw = min(int(230 * s.k), max(int(110 * s.k), QFontMetrics(font(SANS, 11.5 * s.ke, True)).horizontalAdvance(s._rec_text()) + int(30 * s.k))); return {"stop": QRect(0, 0, a, s.box_h), "msg": QRect(a, 0, mw, s.box_h)}
        for n in (["lang", "mic", "tr", "gear", "logo", "close"] if s.expanded else ["lang", "logo"]):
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
        s.cfg["collapsed"] = bool(on)
        if on: s.hide()
        else:
            s.move(s.default_pos()); s.show(); s.raise_(); s.fade_in()
        s.moved.emit()
    def start(s):
        """App start: the eye is always there; the bar opens unless the user had hidden it."""
        if not s.cfg.get("collapsed"): s.move(s.default_pos()); s.show(); s.fade_in()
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
        """Open toolbar shrinks back to logo + language after collapse_after seconds (default 6) of no use."""
        if not s.isVisible() or s.dragging or not s.expanded: return
        now = time.time(); g = s.frameGeometry(); over = QRect(g.x() + M, g.y() + M, s.total(), s.box_h).contains(QCursor.pos())
        busy = s.state != "idle" or s.pc is not None or s.menu_open or any(pp and pp.isVisible() for pp in (s.lp, s.tp)) or (s.bubble and s.bubble.isVisible())
        if busy or over: s.t_act = now
        elif now - s.t_act > float(s.cfg.get("collapse_after", 6) or 6): s.set_expanded(False)
    def set_expanded(s, on):
        """Open (all buttons + the close cross) or shrink (logo + language only). The logo stays exactly where it is on screen."""
        on = bool(on)
        if on == s.expanded: return
        s._close_popups(); s.bubble.hide(); s.hover = None; s.t_act = time.time(); s.t_exp = time.time()
        lg = s.cells().get("logo"); lx = s.x() + M + lg.center().x() if lg else None
        s.expanded = on; s.resize(s.total() + s._wpad(), s.box_h + 2 * M)
        if lx is not None and s.cells().get("logo"):
            a = s._screen_rect(); x = lx - M - s.cells()["logo"].center().x()
            s.move(max(a.left() + GAP - M, min(x, a.right() + 1 - GAP - M - s.total())), s.y())
        s.update(); s.moved.emit()
    # ---- painting ----
    def _fit(s, text, w, px, bold=True):
        f = font(SANS, px, bold)
        while px > 4.5 and QFontMetrics(f).horizontalAdvance(text) > w: px -= 0.5; f = font(SANS, px, bold)
        return f
    def _ic(s, p, name, cx, cy, size, color, stroke=2.0): p.drawPixmap(int(cx - size * s.ke / 2), int(cy - size * s.ke / 2), icons.pixmap(name, color, size * s.ke, stroke))
    def _hl(s, p, r, color, k): p.setBrush(color); p.setPen(Qt.PenStyle.NoPen); p.drawRect(QRectF(r).adjusted(3 * k, 5 * k, -3 * k, -5 * k))
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); c = s.cells(); k = s.ke
        dark_surface(p, QRectF(M, M, s.total(), s.box_h), RAD, M); p.translate(M, M)
        if "stop" in c:
            r, m = c["stop"], QRectF(c["msg"]).adjusted(2, 4, -4, -4)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor("#2a303b")); p.drawRoundedRect(QRectF(r).adjusted(4, 4, -2, -4), 4, 4)
            a = 9 * k; p.setBrush(QColor("#ff6b73") if s.state == "rec" else WHITE); p.drawRect(QRectF(r.center().x() - a / 2 + 1, r.center().y() - a / 2 + 1, a, a))
            lv = min(1.0, max(s.levels) * 9); p.setBrush(QColor("#232a35")); p.drawRoundedRect(m, 4, 4)
            p.setBrush(QColor("#4c8dff")); p.drawRoundedRect(QRectF(m.x(), m.bottom() - 3, m.width() * lv, 3), 1, 1)        # live voice level
            txt = s._rec_text()
            p.setPen(QColor("#eef2f8")); p.setFont(s._fit(txt, m.width() - 10, 11.5 * k)); p.drawText(m, Qt.AlignmentFlag.AlignCenter, txt); return
        for n, r in c.items():
            if n in ("handle", "lang"): continue
            if n == "close" and s.hover == n: col = QColor(214, 58, 68, 210)
            else: col = QColor("#d63a44") if n == "mic" and s.state == "rec" else QColor("#0b7a35") if n == "mic" and s.state == "proc" else QColor(255, 255, 255, 30) if s.hover == n or (n == "tr" and s.tp and s.tp.isVisible()) else None
            if col: p.setPen(Qt.PenStyle.NoPen); p.setBrush(col); p.drawRoundedRect(QRectF(r).adjusted(2, 4, -2, -4), 4, 4)
        r = QRectF(c["lang"]).adjusted(3, 4, -3, -4); open_ = bool(s.lp and s.lp.isVisible())
        p.setPen(QPen(QColor(255, 255, 255, 60), 1)); p.setBrush(QColor(255, 255, 255, 44 if (s.hover == "lang" or open_) else 22)); p.drawRoundedRect(r, 4, 4)
        lt = {"en": "English", "uni": "বাংলা", "bl": "Banglish"}[lang_key(s.cfg)]; cy = r.center().y()
        s._ic(p, "globe", r.x() + 8 * k + 7 * k, cy, 14, "#e6ebf3", 2.0)
        tx = r.x() + 8 * k + 14 * k + 5 * k; tw = r.right() - 8 * k - 10 * k - 5 * k - tx
        p.setPen(QColor("#f2f5fa")); p.setFont(s._fit(lt, tw, 12.5 * k)); p.drawText(QRectF(tx, r.y(), tw, r.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, lt)
        s._ic(p, "chevron-up" if open_ else "chevron-down", r.right() - 8 * k - 5 * k, cy, 10, "#aeb8c6", 2.4)
        for n, name in (("mic", "mic"), ("tr", "languages"), ("hist", "history"), ("gear", "settings")):
            if n in c: s._ic(p, name, c[n].center().x(), c[n].center().y(), 18, "#e6ebf3", 2.0)
        if "close" in c:
            lx = c["logo"].x() if c["logo"].x() else 0; p.setPen(QPen(QColor(255, 255, 255, 38), 1)); p.drawLine(lx, int(7 * k), lx, int(s.box_h - 7 * k))
            s._ic(p, "x", c["close"].center().x(), c["close"].center().y(), 14, "#ffffff" if s.hover == "close" else "#9aa4b2", 2.6)
        r = c["logo"]; side = int(26 * k); p.drawPixmap(QRect(r.center().x() - side // 2, r.center().y() - side // 2, side, side), lang_logo(lang_key(s.cfg), 96))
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
        s.lp.place(s, 8, s.cells()["lang"].x()); s.lp.show(); pop_in(s.lp); s.poll.start(120); s.update()
    def _picked(s, key): s.lp.hide(); s.lang_changed.emit(key); s.update()
    def _toggle_tr(s):
        if s.tp and s.tp.isVisible(): s.tp.hide(); s.update(); return
        s._close_popups()
        if not s.tp: s.tp = TranslatePopup(s.cfg, s.k); s.tp.changed.connect(lambda: (s.translate_changed.emit(), s.update())); s.tp.study.connect(lambda: (s._close_popups(), s.study_req.emit()))
        s.tp.refresh(); s.tp.place(s, 8, s.cells()["tr"].x()); s.tp.show(); pop_in(s.tp, 10, 180); s.poll.start(120); s.update(); s.tr_open.emit()
    def _outside(s):
        if not (s.lp and s.lp.isVisible() or s.tp and s.tp.isVisible()): s.poll.stop(); return
        if _lmb_down():
            pos = QCursor.pos()
            if not (s.frameGeometry().contains(pos) or any(pp and pp.isVisible() and pp.frameGeometry().contains(pos) for pp in (s.lp, s.tp))): s._close_popups()
    def _menu(s, gpos):
        m = QMenu(); m.setStyleSheet(DARK_MENU); m.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False); I = lambda n: icons.icon(n, "#e8edf5", 18)
        m.addAction(I("eye-off"), tr("Hide to the tray (click the tray icon to bring it back)"), s.hide_bar)
        m.addSeparator(); m.addAction(I("book-open"), tr("How to use Bayannor Kontho"), s.guide_req.emit); m.addAction(I("history"), tr("History"), s.history_req.emit); m.addAction(I("settings"), tr("Settings"), s.settings_req.emit)
        m.addSeparator(); m.addAction(I("refresh-cw"), tr("Check for update"), s.update_req.emit); m.addAction(I("cpu"), tr("Cloud / Offline"), lambda: s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")); m.addAction(I("rotate-ccw"), tr("Restart"), s.restart_req.emit)
        m.addSeparator(); m.addAction(I("power"), tr("Quit"), s.quit_req.emit)
        s.menu_open = True
        try: m.exec(gpos)
        finally: s.menu_open = False; s.t_act = time.time()
    def show_suggest(s, words, i): s.sg.show_words(s, words, i)
    def to_tray(s): s.hide_bar()
    def how_to(s):
        QMessageBox.information(None, "How to use", "Banglish: type ami, get আমি.\nTab: next suggestion.\n+ on the suggestion box: save your own shortcut word.\n"
            "Bijoy: type ে ি ৈ before the letter; type reph (Shift+A) after the letter.\nEmoji and keyboard: click into your text first, then click a key.\nRight-click the toolbar: settings, history, updates.")
    def open_panel(s):
        if not getattr(s, "panel", None): s.panel = PickPanel()
        s.panel.place(s, 3, 0); s.panel.show(); s.panel.raise_()
    def add_shortcut(s):
        s.short_win = ShortcutDialog(s); s.short_win.show(); s.short_win.raise_(); s.short_win.activateWindow()
    def _logo_menu(s):
        m = QMenu(); m.setStyleSheet(DARK_MENU)
        for ic, text, fn in (("info", "How to use", s.how_to), ("sparkles", "Emoji, symbols, keyboard", s.open_panel), ("history", "History", s.history_req.emit), ("keyboard", "Set a shortcut word", s.add_shortcut), ("minimize-2", "Move to tray", s.to_tray), ("refresh-cw", "Check for update", s.update_req.emit), ("settings", "Settings", s.settings_req.emit), ("cpu", "Cloud / Offline", lambda: s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")),
                             (None, None, None), ("rotate-ccw", "Restart", s.restart_req.emit), ("power", "Exit", s.quit_req.emit)):
            if ic is None: m.addSeparator()
            else: m.addAction(icons.icon(ic, "#e8edf5", 18), tr(text), fn)
        s.menu_open = True
        try: m.exec(s.mapToGlobal(QPoint(M + s.cells()["logo"].x(), M + s.box_h + 4)))
        finally: s.menu_open = False; s.t_act = time.time()
    def hide_bar(s):
        """Hide the toolbar (the program keeps running; the tray icon brings it back). It comes back as the small logo + language bar."""
        s.expanded = False; s.resize(s.total() + s._wpad(), s.box_h + 2 * M); s.set_collapsed(True)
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
                a = (QGuiApplication.screenAt(e.globalPosition().toPoint()) or QGuiApplication.primaryScreen()).availableGeometry()
                np_.setX(max(a.left() + GAP - M, min(np_.x(), a.right() + 1 - GAP - M - s.total())))      # the bar stops at the screen edge
                np_.setY(max(a.top() + GAP - M, min(np_.y(), a.bottom() + 1 - GAP - M - s.box_h)))
                s.move(np_)
            return
        h = s._hit(e.position().toPoint())
        if h != s.hover: s.hover = h; s.fx.start(16); s.update()
        if h == "logo" and not s.expanded and s.state == "idle" and not s.dragging: s.set_expanded(True)          # hover the logo = open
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
        elif n == "mic": s._close_popups(); s.say("Under construction", "info", 2000)
        elif n == "logo":
            s._close_popups()
            if not s.expanded: s.set_expanded(True)
            elif time.time() - s.t_exp > 1.0: s.set_expanded(False)
        elif n == "close": s.hide_bar()
        elif n == "lang": s._toggle_lang()
        elif n == "pause": s._close_popups(); s.lang_changed.emit("toggle")
        elif n == "mode": s._close_popups(); s.mode_changed.emit("offline" if s.cfg.get("mode") == "cloud" else "cloud")        # one click flips Cloud <-> Offline
        elif n == "tr": s._toggle_tr()
        elif n == "hist": s._close_popups(); s.history_req.emit()
        elif n == "gear": s._close_popups(); s._logo_menu()
        elif n == "toggle": s.set_collapsed(True)
    def default_pos(s):
        a = QGuiApplication.primaryScreen().availableGeometry(); return QPoint(a.center().x() - s.width() // 2, a.top() - M + GAP + 6)
