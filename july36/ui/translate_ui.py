"""Translation windows: the result card that appears above selected text (web pages, PDFs, any read-only text), and the Study pad
(two panes: type or paste on the left, the translation appears on the right by itself)."""
import threading
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QRectF, QSize
from PyQt6.QtGui import QLinearGradient, QPainter, QColor, QPen, QGuiApplication, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QApplication, QListWidget, QSizeGrip
from .theme import app_icon, logo_pixmap, ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX, MUTED_HEX, LINE_HEX, INK_HEX, shadow
ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX = "#1f5aa6", "#17457f", "#e7f0fb"
from .settings_win import CSS
from . import icons
from ..translate import langs
from ..i18n import t as tr
from . import theme as _th

def _dark(css):
    for a, b in ((_th.INK_HEX, "#f2f2f2"), (_th.MUTED_HEX, "#9a9a9a"), (_th.LINE_HEX, "#3a3a3a"), (_th.ACCENT_L_HEX, "#262626"), ("#ffffff", "#141414"), ("#fff", "#141414"),
                 ("#cfdad2", "#3a3a3a"), ("#c7d3c9", "#3a3a3a"), ("#f0f6f1", "#262626"), ("#fafcfa", "#1c1c1c"), ("#f3f6f4", "#0d0d0d"), ("#eef4ef", "#262626"),
                 ("#e1ece3", "#303030"), ("#9fb3a4", "#6a6a6a"), ("#aebfb2", "#6a6a6a"), ("#8fa395", "#6a6a6a"), ("#c3d0c6", "#555555"), ("#a7b9ac", "#777777"),
                 ("#e3ebe5", "#2a2a2a"), ("#dbe5dd", "#3a3a3a"), ("#33463a", "#e6e6e6"), ("#0e2a1a", "#f2f2f2"), ("#9aa89e", "#777777")): css = css.replace(a, b)
    return re.sub(r"border-radius:\s*\d+px", "border-radius:0px", css)
import re
CSS = _dark(CSS)
LINE_HEX, MUTED_HEX, INK_HEX = "#3a3a3a", "#9a9a9a", "#f2f2f2"

HOLD = 3.5                                                    # seconds a freshly shown card / Translate button stays no matter what the mouse does
MODE_TXT = {"online": "Online", "gemini": "Gemini AI", "offline": "Offline", "none": ""}

def lname(code): return tr(langs.name(code)) if code != "auto" else tr("Auto-detect")


class TranslateCard(QWidget):
    """Floating card with the translation. Drag it anywhere (grab the top or the empty edges), resize it with the corner grip (the size is
    remembered, and the text wraps to it). Esc or x closes it. Copy, Replace (when the text can be replaced), Translator pad, and History:
    the earlier translations of selected text, so nothing is lost."""
    replace = pyqtSignal(str); study = pyqtSignal(str, str, str); done = pyqtSignal(int, str, str, str)

    def __init__(s, orig, out, src, tgt, mode, can_replace, anchor, cfg=None, translate=None):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); s.setStyleSheet(CSS); s.M = 18
        s.out, s.orig, s.src, s.tgt, s.cfg, s.drag, s.hist, s.hl = out, orig, src, tgt, cfg if cfg is not None else {}, None, None, None; s.fn, s.job = translate, 0
        W = max(300, min(900, int(s.cfg.get("card_w", 460) or 460))); s.fixh = int(s.cfg.get("card_h", 0) or 0)
        s.setMinimumWidth(300 + 2 * s.M); v = QVBoxLayout(s); v.setContentsMargins(s.M + 18, s.M + 14, s.M + 18, s.M + 10); v.setSpacing(10); s.v = v
        hd = QHBoxLayout(); hd.setSpacing(8); il = QLabel(); il.setPixmap(icons.pixmap("languages", ACCENT_HEX, 18, 2.2)); hd.addWidget(il)
        s.fc, s.tc = QComboBox(), QComboBox()                                                     # change the languages right here and translate again
        for row in [langs.AUTO] + langs.L:
            s.fc.addItem(lname(row[0]), row[0])
            if row[0] != "auto": s.tc.addItem(lname(row[0]), row[0])
        ar = QLabel("→"); ar.setStyleSheet(f"color:{ACCENT_D_HEX};font-weight:800;font-size:16px")
        for c in (s.fc, s.tc): c.setCursor(Qt.CursorShape.PointingHandCursor); c.setMinimumContentsLength(7); c.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon); c.setToolTip(tr("Change the language and translate again")); c.setEnabled(translate is not None)
        hd.addWidget(s.fc); hd.addWidget(ar); hd.addWidget(s.tc); s.fc.activated.connect(s._retranslate); s.tc.activated.connect(s._retranslate); s.done.connect(s._got)
        s.mt = QLabel(""); s.mt.setObjectName("sub"); hd.addWidget(s.mt)
        hd.addStretch(1); x = QPushButton(); x.setIcon(icons.icon("x", INK_HEX, 16)); x.setIconSize(QSize(16, 16)); x.setFixedSize(32, 32); x.setToolTip(tr("Close")); x.setCursor(Qt.CursorShape.PointingHandCursor)
        x.setStyleSheet(f"QPushButton{{border:1px solid {LINE_HEX};background:#141414;border-radius:0px}}QPushButton:hover{{background:#3a1d1d;border-color:#7a3a3a}}"); x.clicked.connect(s.close); hd.addWidget(x); v.addLayout(hd)
        s.body = QTextEdit(); s.body.setReadOnly(True); s.body.setFrameShape(QTextEdit.Shape.NoFrame); s.body.setStyleSheet("QTextEdit{background:transparent;border:none;font-size:17px;padding:0}")
        s.body.document().setDocumentMargin(0); s.body.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); v.addWidget(s.body, 1)
        s.ol = QLabel(); s.ol.setObjectName("sub"); s.ol.setWordWrap(True); s.ol.setStyleSheet(f"color:{MUTED_HEX};border-top:1px solid {LINE_HEX};padding-top:8px"); v.addWidget(s.ol)
        bt = QHBoxLayout(); bt.setSpacing(8)
        s.st = QPushButton(tr("Translator")); s.st.setIcon(icons.icon("languages", INK_HEX, 16)); s.st.clicked.connect(lambda: (s.study.emit(s.orig, s.src, s.tgt), s.close())); bt.addWidget(s.st)
        s.hb = QPushButton(tr("History")); s.hb.setIcon(icons.icon("history", INK_HEX, 16)); s.hb.setCheckable(True); s.hb.toggled.connect(s._toggle_hist); bt.addWidget(s.hb); bt.addStretch(1)
        s.cp = QPushButton(tr("Copy")); s.cp.setIcon(icons.icon("file-text", INK_HEX, 16)); s.cp.clicked.connect(s._copy); bt.addWidget(s.cp)
        s.rp = QPushButton(tr("Replace text")); s.rp.setObjectName("primary"); s.rp.clicked.connect(lambda: (s.replace.emit(s.out), s.close())); s.rp.setVisible(bool(can_replace)); bt.addWidget(s.rp)
        for b in (s.st, s.hb, s.cp, s.rp): b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(34)
        s.grip = QSizeGrip(s); s.grip.setFixedSize(16, 16); bt.addWidget(s.grip, 0, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight); v.addLayout(bt)
        s._fill(orig, out, src, tgt, mode); W = max(W, s.minimumSizeHint().width() - 2 * s.M)          # never narrower than the button row
        s.body.setFixedHeight(10); s.body.document().setTextWidth(W - 40); h = int(s.body.document().size().height()) + 8
        s.body.setFixedHeight(max(34, min(h, 300))); s.resize(W + 2 * s.M, s.sizeHint().height()); s.resize(W + 2 * s.M, s.sizeHint().height())
        s.body.setMinimumHeight(34); s.body.setMaximumHeight(16777215)
        if s.fixh: s.resize(s.width(), s.fixh + 2 * s.M)
        s._h0 = s.height(); s._place(anchor)
        s._t0 = __import__("time").time(); s._watch = QTimer(s); s._watch.timeout.connect(s._outside); s._watch.start(80)
    def _outside(s):
        """A click anywhere outside the card closes it (clicks inside, dragging and resizing keep it open)."""
        try:
            import sys, ctypes, time
            if sys.platform != "win32": return
            down = bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000); fresh = down and not getattr(s, "_was_down", False); s._was_down = down       # only a NEW press counts (a touch pad can keep the button "down" after a drag)
            if time.time() - s._t0 < HOLD: return                                                                                          # the first seconds: always stay, so there is time to read it
            if fresh and not s.frameGeometry().adjusted(s.M, s.M, -s.M, -s.M).contains(QCursor.pos()):
                if QApplication.activePopupWidget() is None: s.close()
        except Exception: pass
    def _fill(s, orig, out, src, tgt, mode=""):
        s.out, s.orig, s.src, s.tgt = out, orig, src, tgt
        for c, code in ((s.fc, src), (s.tc, tgt)):                                                    # show the pair (setCurrentIndex does not trigger a new translation)
            i = c.findData(code)
            if i >= 0: c.setCurrentIndex(i)
        s.mt.setText(tr(MODE_TXT[mode]) if MODE_TXT.get(mode) else ""); s.body.setPlainText(out)
        o = (orig.strip().replace("\n", " ")); s.ol.setText(o[:140] + ("…" if len(o) > 140 else "")); s.ol.setVisible(bool(o))
    def _retranslate(s, *_):
        """You picked another language in the card: translate the same text again, without going to the toolbar."""
        if not s.fn or not s.orig.strip(): return
        src, tgt = s.fc.currentData(), s.tc.currentData(); s.job += 1; j = s.job
        s.cfg["tr_from"], s.cfg["tr_to"] = src, tgt                                              # the toolbar follows your choice
        s.mt.setText(tr("Translating…"))
        def run():
            try: out, mode = s.fn(s.orig, src, tgt); err = ""
            except Exception as e: out, mode, err = "", "", (str(e) or e.__class__.__name__)[:140]
            try: s.done.emit(j, out, mode, err)
            except RuntimeError: pass                                                           # the card was closed meanwhile
        threading.Thread(target=run, daemon=True).start()
    def _got(s, j, out, mode, err):
        if j != s.job: return                                                                    # an older answer: ignore
        if err: s.mt.setText(err); return
        s._fill(s.orig, out, s.fc.currentData(), s.tc.currentData(), mode)
        s.body.document().setTextWidth(s.body.viewport().width()); h = int(s.body.document().size().height()) + 8
        if not s.fixh and s.body.height() < min(h, 300): s.resize(s.width(), s.height() + min(h, 300) - s.body.height())
    def _copy(s): QApplication.clipboard().setText(s.out); s.cp.setText(tr("Copied")); QTimer.singleShot(1200, lambda: s.cp.setText(tr("Copy")))
    # ---- history: the earlier translations of selected text ----
    def _toggle_hist(s, on):
        if on:
            if s.hist is None:
                s.hist = QListWidget(); s.hist.setFixedHeight(150); s.hist.setStyleSheet(f"QListWidget{{border:1px solid {LINE_HEX};border-radius:0px;padding:4px;font-size:14px}}QListWidget::item{{padding:6px 8px;border-radius:0px}}QListWidget::item:selected{{background:{ACCENT_L_HEX};color:{ACCENT_D_HEX}}}")
                s.hl = QLabel(tr("Earlier translations (click one to read it)")); s.hl.setObjectName("sub")
                from .. import history
                s.items = [e for e in reversed(history.load()) if e.get("kind") == "selection+translate"][:60]
                for e in s.items:
                    t = e["text"].replace("\n", " "); s.hist.addItem(f"{e['t'][5:16]}   {t[:64]}{'…' if len(t) > 64 else ''}")
                if not s.items: s.hist.addItem(tr("Nothing yet. Your translations of selected text are saved here."))
                s.hist.currentRowChanged.connect(s._pick); i = s.v.count() - 1; s.v.insertWidget(i, s.hl); s.v.insertWidget(i + 1, s.hist)
            s._pre_h = s.height(); s.hl.show(); s.hist.show(); s.resize(s.width(), s._pre_h + 176)
        elif s.hist is not None: s.hl.hide(); s.hist.hide(); QTimer.singleShot(0, lambda: s.resize(s.width(), getattr(s, '_pre_h', s._h0)))
    def _pick(s, i):
        if 0 <= i < len(s.items) and s.items[i].get("text"): e = s.items[i]; s._fill(e.get("orig", ""), e["text"], e.get("src", "auto") or "auto", e.get("tgt", "en"))
    # ---- placement, moving, size ----
    def _place(s, a):
        """Above the selection (anchor = (x, y, w, h) in screen pixels), or below it when there is no room above. Always inside the screen."""
        x, y, w, h = a; scr = QGuiApplication.screenAt(QPoint(x, y)) or QGuiApplication.primaryScreen(); g = scr.availableGeometry(); M = s.M
        px = x + w // 2 - s.width() // 2; py = y - s.height() + M - 8
        if py < g.top(): py = y + h - M + 10
        px = max(g.left() - M + 6, min(px, g.right() - s.width() + M - 6)); py = max(g.top() - M, min(py, g.bottom() - s.height() + M)); s.move(px, py)
    def mousePressEvent(s, e):
        if e.button() == Qt.MouseButton.LeftButton: s.drag = e.globalPosition().toPoint() - s.frameGeometry().topLeft(); s.setCursor(Qt.CursorShape.SizeAllCursor)
    def mouseMoveEvent(s, e):
        if s.drag is not None and e.buttons() & Qt.MouseButton.LeftButton: s.move(e.globalPosition().toPoint() - s.drag)
    def mouseReleaseEvent(s, e): s.drag = None; s.unsetCursor()
    def closeEvent(s, ev):
        try:
            if not (s.hist is not None and s.hist.isVisible()):              # remember the size the user gave it (not while the history list is open)
                s.cfg["card_w"] = max(300, min(900, s.width() - 2 * s.M))
                if abs(s.height() - s._h0) > 12: s.cfg["card_h"] = s.height() - 2 * s.M
        except Exception: pass
        ev.accept()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.close()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 16, 16, 60, 5); p.setBrush(QColor("#0c0c0c")); p.setPen(QPen(QColor("#3a3a3a"), 1)); p.drawRect(box.adjusted(.5, .5, -.5, -.5))
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(ACCENT_HEX)); p.drawRoundedRect(QRectF(box.x() + 16, box.y(), box.width() - 32, 4), 2, 2)


class StudyPad(QWidget):
    """Two panes. Type or paste on the left, the translation appears on the right after a short pause. Uses Gemini or the online
    service when connected, otherwise the offline pack (the app's translator decides)."""
    done = pyqtSignal(int, str, str)

    def __init__(s, app):
        super().__init__(); s.setObjectName("root"); s.app, s.job, s.last = app, 0, ""
        s.setWindowTitle("Bayannor Kontho - " + tr("Translator")); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS + "QTextEdit{font-size:16px;padding:12px}"); s.resize(940, 540); s.setMinimumSize(640, 380)
        v = QVBoxLayout(s); v.setContentsMargins(22, 18, 22, 16); v.setSpacing(12)
        hd = QHBoxLayout(); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]; lg.setPixmap(pm.scaled(30, 30, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); hd.addWidget(lg)
        t = QLabel(tr("Translator")); t.setObjectName("h1"); t.setStyleSheet("font-size:20px"); hd.addWidget(t); hd.addStretch(1); s.mode = QLabel(""); s.mode.setObjectName("sub"); hd.addWidget(s.mode); v.addLayout(hd)
        bar = QHBoxLayout(); bar.setSpacing(10); s.fc, s.tc = QComboBox(), QComboBox()
        for row in [langs.AUTO] + langs.L:
            s.fc.addItem(lname(row[0]), row[0])
            if row[0] != "auto": s.tc.addItem(lname(row[0]), row[0])
        s.fc.setCurrentIndex(max(0, s.fc.findData(app.cfg.get("tr_from", "bn")))); s.tc.setCurrentIndex(max(0, s.tc.findData(app.cfg.get("tr_to", "en"))))
        sw = QPushButton(); sw.setIcon(icons.icon("arrow-left-right", INK_HEX, 18)); sw.setFixedSize(40, 36); sw.setToolTip(tr("Swap languages")); sw.clicked.connect(s._swap)
        bar.addWidget(s.fc, 1); bar.addWidget(sw); bar.addWidget(s.tc, 1); v.addLayout(bar)
        cols = QHBoxLayout(); cols.setSpacing(12); s.a, s.b = QTextEdit(), QTextEdit(); s.a.setPlaceholderText(tr("Type or paste here…")); s.b.setReadOnly(True); s.b.setPlaceholderText(tr("The translation appears here."))
        s.b.setStyleSheet("QTextEdit{background:#161616}")
        for w in (s.a, s.b): w.setAcceptRichText(False) if w is s.a else None; cols.addWidget(w, 1)
        v.addLayout(cols, 1)
        ft = QHBoxLayout(); ft.setSpacing(8); s.cnt = QLabel(""); s.cnt.setObjectName("sub"); ft.addWidget(s.cnt); ft.addStretch(1)
        cl = QPushButton(tr("Clear")); cl.clicked.connect(lambda: (s.a.clear(), s.b.clear())); pa = QPushButton(tr("Paste")); pa.clicked.connect(lambda: s.a.setPlainText(QApplication.clipboard().text()))
        cp = QPushButton(tr("Copy translation")); cp.setObjectName("primary"); cp.clicked.connect(lambda: QApplication.clipboard().setText(s.b.toPlainText()))
        for b in (cl, pa, cp): b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(34); ft.addWidget(b)
        v.addLayout(ft)
        s.tm = QTimer(s); s.tm.setSingleShot(True); s.tm.setInterval(650); s.tm.timeout.connect(s._go)
        s.a.textChanged.connect(s._changed); s.fc.activated.connect(s._pair); s.tc.activated.connect(s._pair); s.done.connect(s._show)
    def set_text(s, text, src=None, tgt=None):
        if src and s.fc.findData(src) >= 0: s.fc.setCurrentIndex(s.fc.findData(src))
        if tgt and s.tc.findData(tgt) >= 0: s.tc.setCurrentIndex(s.tc.findData(tgt))
        s.a.setPlainText(text); s.show(); s.raise_(); s.activateWindow()
    def _pair(s):
        s.app.cfg["tr_from"], s.app.cfg["tr_to"] = s.fc.currentData(), s.tc.currentData(); s.app.save(); s._changed()
    def _swap(s):
        f, t = s.fc.currentData(), s.tc.currentData()
        if f == "auto": f = "en" if t == "bn" else "bn"
        s.fc.setCurrentIndex(s.fc.findData(t)); s.tc.setCurrentIndex(s.tc.findData(f)); txt = s.b.toPlainText()
        if txt: s.a.setPlainText(txt)
        s._pair()
    def _changed(s):
        n = len(s.a.toPlainText()); s.cnt.setText(f"{n}" if n else ""); s.tm.start()
    def _go(s):
        text = s.a.toPlainText().strip(); s.job += 1; j = s.job
        if not text: s.b.clear(); s.mode.setText(""); return
        src, tgt = s.fc.currentData(), s.tc.currentData(); s.mode.setText(tr("Translating…"))
        def run():
            try: out, mode = s.app.translator.translate(text, src, tgt); s.done.emit(j, out, mode)
            except Exception as e: s.done.emit(j, "", "ERR " + (str(e) or e.__class__.__name__)[:200])
        threading.Thread(target=run, daemon=True).start()
    def _show(s, j, out, mode):
        if j != s.job: return
        if mode.startswith("ERR"): s.b.setPlainText(""); s.mode.setText(mode[4:]); s.mode.setStyleSheet("color:#d6202f"); return
        s.mode.setStyleSheet(""); s.b.setPlainText(out); s.mode.setText(tr(MODE_TXT.get(mode, "")))


class TranslateChip(QWidget):
    """A small 'Translate' pill that appears next to the mouse after a right-click. Click it to translate the selected text. Fades away by itself."""
    clicked = pyqtSignal()
    def __init__(s, x, y):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); s.setMouseTracking(True); s.hov = False
        s.M = 10; s.label = tr("Translate"); s.resize(122 + 2 * s.M, 36 + 2 * s.M); g = (QGuiApplication.screenAt(QPoint(x, y)) or QGuiApplication.primaryScreen()).availableGeometry()
        px = max(g.left(), min(x - 60 - s.M, g.right() - s.width())); py = y - s.height() - 6 + s.M
        if py < g.top(): py = y + 30
        s.move(px, py); s.show(); QTimer.singleShot(12000, s.close)
        s._t0 = __import__("time").time(); s._watch = QTimer(s); s._watch.timeout.connect(s._away); s._watch.start(70)
    def _away(s):
        """The button goes away by itself when the user clicks somewhere else, or moves the pointer well away from it."""
        try:
            import sys, ctypes, time
            pos = QCursor.pos(); g = s.frameGeometry().adjusted(s.M - 6, s.M - 6, -(s.M - 6), -(s.M - 6)); inside = g.contains(pos)
            far = not g.adjusted(-110, -90, 110, 90).contains(pos)
            down = sys.platform == "win32" and bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000)
            fresh = down and not getattr(s, "_was_down", False); s._was_down = down
            if time.time() - s._t0 < HOLD: return                                                                                          # the first seconds: always stay
            if far or (fresh and not inside): s.close()
        except Exception: pass
    def enterEvent(s, e): s.hov = True; s.setCursor(Qt.CursorShape.PointingHandCursor); s.update()
    def leaveEvent(s, e): s.hov = False; s.update()
    def mousePressEvent(s, e): s.clicked.emit(); s.close()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 18, 9, 60, 3); g = QLinearGradient(box.topLeft(), box.bottomLeft()); g.setColorAt(0, QColor("#454545" if s.hov else "#303030")); g.setColorAt(0.5, QColor("#121212")); g.setColorAt(1, QColor("#000000")); p.setBrush(g); p.setPen(QPen(QColor("#5a5a5a"), 1)); p.drawRect(box.adjusted(.5, .5, -.5, -.5))
        p.drawPixmap(int(box.x() + 12), int(box.y() + 9), icons.pixmap("languages", "#ffffff", 18, 2.2)); p.setPen(QColor("#ffffff")); f = p.font(); f.setPixelSize(13); f.setBold(True); p.setFont(f)
        p.drawText(QRectF(box.x() + 36, box.y(), box.width() - 44, box.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, s.label)
