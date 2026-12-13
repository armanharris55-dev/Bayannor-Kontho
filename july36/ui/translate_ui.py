"""Translation windows: the result card that appears above selected text (web pages, PDFs, any read-only text), and the Study pad
(two panes: type or paste on the left, the translation appears on the right by itself)."""
import threading
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QGuiApplication, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QApplication
from .theme import app_icon, logo_pixmap, ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX, MUTED_HEX, LINE_HEX, INK_HEX, shadow
from .settings_win import CSS
from . import icons
from ..translate import langs
from ..i18n import t as tr

MODE_TXT = {"online": "Online", "gemini": "Gemini AI", "offline": "Offline", "none": ""}

def lname(code): return tr(langs.name(code)) if code != "auto" else tr("Auto-detect")


class TranslateCard(QWidget):
    """Floating card with the translation. Esc or a click outside closes it. Copy, Replace (when the text can be replaced), Study pad."""
    replace = pyqtSignal(str); study = pyqtSignal(str, str, str)

    def __init__(s, orig, out, src, tgt, mode, can_replace, anchor):
        super().__init__(None, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); s.setStyleSheet(CSS); s.M = 18; s.out, s.orig, s.src, s.tgt = out, orig, src, tgt
        long = len(out) > 260; W = 520 if long else 440; s.setFixedWidth(W + 2 * s.M)
        v = QVBoxLayout(s); v.setContentsMargins(s.M + 18, s.M + 14, s.M + 18, s.M + 14); v.setSpacing(10)
        hd = QHBoxLayout(); hd.setSpacing(8); il = QLabel(); il.setPixmap(icons.pixmap("languages", ACCENT_HEX, 18, 2.2)); hd.addWidget(il)
        chip = QLabel(f"{lname(src) if src != 'auto' else tr('Auto-detect')}  →  {lname(tgt)}"); chip.setStyleSheet(f"background:{ACCENT_L_HEX};color:{ACCENT_D_HEX};border-radius:11px;padding:3px 11px;font-weight:700"); hd.addWidget(chip)
        if MODE_TXT.get(mode): m = QLabel(tr(MODE_TXT[mode])); m.setObjectName("sub"); hd.addWidget(m)
        hd.addStretch(1); x = QPushButton("×"); x.setFixedSize(28, 28); x.setCursor(Qt.CursorShape.PointingHandCursor); x.setStyleSheet(f"QPushButton{{border:none;background:transparent;font-size:20px;color:{MUTED_HEX}}}QPushButton:hover{{background:{ACCENT_L_HEX};border-radius:14px}}"); x.clicked.connect(s.close); hd.addWidget(x); v.addLayout(hd)
        s.body = QTextEdit(); s.body.setReadOnly(True); s.body.setPlainText(out); s.body.setFrameShape(QTextEdit.Shape.NoFrame); s.body.setStyleSheet("QTextEdit{background:transparent;border:none;font-size:17px;padding:0}")
        s.body.document().setDocumentMargin(0); s.body.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        s.body.document().setTextWidth(W - 40); h = int(s.body.document().size().height()) + 8; s.body.setFixedHeight(max(34, min(h, 300))); v.addWidget(s.body)
        o = (orig.strip().replace("\n", " "))
        if o: ol = QLabel(o[:140] + ("…" if len(o) > 140 else "")); ol.setObjectName("sub"); ol.setWordWrap(True); ol.setStyleSheet(f"color:{MUTED_HEX};border-top:1px solid {LINE_HEX};padding-top:8px"); v.addWidget(ol)
        bt = QHBoxLayout(); bt.setSpacing(8)
        st = QPushButton(tr("Translator")); st.setIcon(icons.icon("languages", INK_HEX, 16)); st.clicked.connect(lambda: (s.study.emit(orig, src, tgt), s.close())); bt.addWidget(st); bt.addStretch(1)
        s.cp = QPushButton(tr("Copy")); s.cp.setIcon(icons.icon("file-text", INK_HEX, 16)); s.cp.clicked.connect(s._copy); bt.addWidget(s.cp)
        if can_replace: rp = QPushButton(tr("Replace text")); rp.setObjectName("primary"); rp.clicked.connect(lambda: (s.replace.emit(out), s.close())); bt.addWidget(rp)
        for b in s.findChildren(QPushButton):
            if b.text() != "×": b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(34)
        v.addLayout(bt); s.adjustSize(); s._place(anchor)
    def _copy(s): QApplication.clipboard().setText(s.out); s.cp.setText(tr("Copied")); QTimer.singleShot(1200, s.close)
    def _place(s, a):
        """Above the selection (anchor = (x, y, w, h) in screen pixels), or below it when there is no room above. Always inside the screen."""
        x, y, w, h = a; scr = QGuiApplication.screenAt(QPoint(x, y)) or QGuiApplication.primaryScreen(); g = scr.availableGeometry(); M = s.M
        px = x + w // 2 - s.width() // 2; py = y - s.height() + M - 8
        if py < g.top(): py = y + h - M + 10
        px = max(g.left() - M + 6, min(px, g.right() - s.width() + M - 6)); py = max(g.top() - M, min(py, g.bottom() - s.height() + M)); s.move(px, py)
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape: s.close()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 16, 16, 60, 5); p.setBrush(QColor("#ffffff")); p.setPen(QPen(QColor(LINE_HEX), 1)); p.drawRoundedRect(box.adjusted(.5, .5, -.5, -.5), 16, 16)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(ACCENT_HEX)); p.drawRoundedRect(QRectF(box.x() + 16, box.y(), box.width() - 32, 4), 2, 2)


class StudyPad(QWidget):
    """Two panes. Type or paste on the left, the translation appears on the right after a short pause. Uses Gemini or the online
    service when connected, otherwise the offline pack (the app's translator decides)."""
    done = pyqtSignal(int, str, str)

    def __init__(s, app):
        super().__init__(); s.setObjectName("root"); s.app, s.job, s.last = app, 0, ""
        s.setWindowTitle("July 36 - " + tr("Translator")); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS + "QTextEdit{font-size:16px;padding:12px}"); s.resize(940, 540); s.setMinimumSize(640, 380)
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
        s.b.setStyleSheet("QTextEdit{background:#f6faf7}")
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
        s.move(px, py); s.show(); QTimer.singleShot(3600, s.close)
    def enterEvent(s, e): s.hov = True; s.setCursor(Qt.CursorShape.PointingHandCursor); s.update()
    def leaveEvent(s, e): s.hov = False; s.update()
    def mousePressEvent(s, e): s.clicked.emit(); s.close()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 18, 9, 60, 3); p.setBrush(QColor(ACCENT_D_HEX) if s.hov else QColor(ACCENT_HEX)); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(box, 18, 18)
        p.drawPixmap(int(box.x() + 12), int(box.y() + 9), icons.pixmap("languages", "#ffffff", 18, 2.2)); p.setPen(QColor("#ffffff")); f = p.font(); f.setPixelSize(13); f.setBold(True); p.setFont(f)
        p.drawText(QRectF(box.x() + 36, box.y(), box.width() - 44, box.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, s.label)
