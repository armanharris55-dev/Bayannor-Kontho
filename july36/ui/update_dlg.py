"""Update UI: a small pop-up card in the corner of the screen (with a sound) when a new version appears while Bayannor Kontho is open,
and the 'What's new' window that downloads and installs it. Both are shown without stealing the keyboard focus."""
import threading
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPropertyAnimation, QEasingCurve, QPoint, QRectF
from PyQt6.QtGui import QPainter, QColor, QGuiApplication, QPen
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar, QTextEdit
from .theme import app_icon, logo_pixmap, wordmark_html, ACCENT_HEX, ACCENT_L_HEX, MUTED_HEX, LINE_HEX, shadow
from .settings_win import CSS
from .. import VERSION, updater, sounds, i18n
from ..i18n import t as tr


class UpdateToast(QWidget):
    """'Bayannor Kontho 2.6 is available' card, bottom-right of the screen. Update now / Later. Plays the update chime."""
    go = pyqtSignal(object); later = pyqtSignal(object)

    def __init__(s, upd, play_sound=True):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.upd = upd; s.setStyleSheet(CSS)
        s.M = 16; s.resize(400 + 2 * s.M, 188 + 2 * s.M); v = QVBoxLayout(s); v.setContentsMargins(s.M + 18, s.M + 16, s.M + 18, s.M + 16); v.setSpacing(10)
        top = QHBoxLayout(); top.setSpacing(12); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]; lg.setPixmap(pm.scaled(46, 46, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); lg.setFixedSize(48, 48); top.addWidget(lg)
        tx = QLabel(f"<span style='font-size:15px;font-weight:700'>{tr('A new version is ready')}</span><br><span style='color:{MUTED_HEX}'>Bayannor Kontho <b style='color:#14251a'>{i18n.digits(upd.version)}</b> &nbsp;·&nbsp; {tr('You have')} {i18n.digits(VERSION)}</span>")
        tx.setTextFormat(Qt.TextFormat.RichText); top.addWidget(tx, 1)
        x = QPushButton("×"); x.setFixedSize(28, 28); x.setCursor(Qt.CursorShape.PointingHandCursor); x.setStyleSheet(f"QPushButton{{border:none;background:transparent;font-size:20px;color:{MUTED_HEX}}}QPushButton:hover{{background:{ACCENT_L_HEX};border-radius:14px}}"); x.clicked.connect(s._later); top.addWidget(x, 0, Qt.AlignmentFlag.AlignTop); v.addLayout(top)
        note = ""
        for ln in (upd.notes or "").splitlines():
            ln = ln.strip().lstrip("-*# ").strip()
            if ln and not ln.lower().startswith(("full changelog", "what's changed", "what’s changed")): note = ln[:96]; break
        n = QLabel(note or tr("Bug fixes and improvements.")); n.setObjectName("sub"); n.setWordWrap(True); v.addWidget(n)
        h = QHBoxLayout(); h.setSpacing(8); h.addStretch(1); b2 = QPushButton(tr("Later")); b2.clicked.connect(s._later); b1 = QPushButton(tr("Update now")); b1.setObjectName("primary"); b1.clicked.connect(s._go)
        for b in (b2, b1): b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(34); h.addWidget(b)
        v.addLayout(h)
        if play_sound and True: sounds.play("update")
        s.anim = QPropertyAnimation(s, b"pos", s); s.anim.setDuration(380); s.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        ag = QGuiApplication.primaryScreen().availableGeometry(); end = QPoint(ag.right() - s.width() + s.M - 14, ag.bottom() - s.height() + s.M - 14)
        s.move(end + QPoint(s.width() + 30, 0)); s.show(); s.anim.setStartValue(s.pos()); s.anim.setEndValue(end); s.anim.start()
    def _go(s): s.go.emit(s.upd); s._out()
    def _later(s): s.later.emit(s.upd); s._out()
    def _out(s): s.close(); s.deleteLater()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 16, 14, 38, 5); p.setBrush(QColor("#ffffff")); p.setPen(QPen(QColor(LINE_HEX), 1)); p.drawRoundedRect(box.adjusted(.5, .5, -.5, -.5), 16, 16)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(ACCENT_HEX)); p.drawRoundedRect(QRectF(box.x() + 14, box.y(), box.width() - 28, 4), 2, 2)


class UpdateDialog(QWidget):
    """What's new + download + install. required=False (default): Later closes it. autostart=True: downloads straight away (the user already clicked Update now)."""
    prog = pyqtSignal(int, int); ok = pyqtSignal(str); fail = pyqtSignal(str)

    def __init__(s, app, upd, required=False, autostart=False):
        super().__init__(); s.setObjectName("root"); s.app, s.upd, s.cancel, s.busy, s.required, s.done = app, upd, False, False, required, False
        s.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        s.setWindowTitle("Bayannor Kontho - " + tr("Update available")); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(520, 460)
        v = QVBoxLayout(s); v.setContentsMargins(26, 24, 26, 22); v.setSpacing(12)
        top = QHBoxLayout(); top.setSpacing(14); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]; lg.setPixmap(pm.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); lg.setFixedSize(58, 58); top.addWidget(lg)
        t = QLabel(f"<span style='font-size:20px;font-weight:700'>{tr('Version')} {i18n.digits(upd.version)} {tr('is available')}</span><br><span style='color:{MUTED_HEX}'>{tr('You have version')} {i18n.digits(VERSION)}.</span>"); t.setTextFormat(Qt.TextFormat.RichText); top.addWidget(t, 1); v.addLayout(top)
        wn = QLabel(tr("What's new")); wn.setObjectName("h2"); v.addWidget(wn)
        if upd.notes:
            n = QTextEdit(); n.setReadOnly(True); n.setMarkdown(upd.notes[:4000]); v.addWidget(n, 1)
        else: v.addStretch(1)
        s.msg = QLabel(tr("Bayannor Kontho will close and start again by itself after the update.")); s.msg.setWordWrap(True); s.msg.setObjectName("sub"); v.addWidget(s.msg)
        s.bar = QProgressBar(); s.bar.setRange(0, 100); s.bar.setVisible(False); v.addWidget(s.bar)
        h = QHBoxLayout(); h.setSpacing(8); s.go, s.later, s.skip = QPushButton(tr("Update now")), QPushButton(tr("Later")), QPushButton(tr("Skip this version"))
        s.go.setObjectName("primary"); s.go.clicked.connect(s.start); s.later.clicked.connect(s.close); s.skip.clicked.connect(s._skip); s.skip.setObjectName("link")
        for b in (s.go, s.later, s.skip): b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(36)
        h.addWidget(s.skip); h.addStretch(1); h.addWidget(s.later); h.addWidget(s.go); v.addLayout(h)
        if required: s.later.hide(); s.skip.hide()
        s.prog.connect(s._prog); s.ok.connect(s._done); s.fail.connect(s._failed)
        if autostart or required: QTimer.singleShot(300, s.start)

    def start(s):
        s.busy, s.cancel = True, False
        s.go.setEnabled(False); s.skip.setEnabled(False); s.later.setText(tr("Cancel")); s.bar.setVisible(True); s.bar.setValue(0); s.msg.setText(tr("Downloading…"))
        def run():
            try: s.ok.emit(updater.download(s.upd, lambda d, t: s.prog.emit(d, t), lambda: s.cancel))
            except updater.Cancelled: pass
            except updater.UpdateError as e: s.fail.emit(str(e))
            except Exception as e: s.fail.emit(str(e)[:120] or e.__class__.__name__)
        threading.Thread(target=run, daemon=True).start()

    def _prog(s, done, total):
        if total: s.bar.setRange(0, 100); s.bar.setValue(int(done * 100 / total)); s.msg.setText(f"{tr('Downloading…')} {done / 1048576:.0f} / {total / 1048576:.0f} MB")
        else: s.bar.setRange(0, 0); s.msg.setText(f"{tr('Downloading…')} {done / 1048576:.0f} MB")

    def _done(s, path):
        s.done = True; s.msg.setText(tr("Installing. Bayannor Kontho will restart in a moment.")); s.bar.setRange(0, 100); s.bar.setValue(100)
        try: s.app.install_update(path)
        except updater.UpdateError as e: s._failed(str(e))

    def _failed(s, text):
        s.busy = False; s.done = False; s.bar.setVisible(False); s.msg.setText(tr("Update failed:") + " " + text); s.go.setText(tr("Try again")); s.go.setEnabled(True); s.skip.setEnabled(True); s.later.setText(tr("Later"))

    def _skip(s): s.app.cfg["skip_version"] = s.upd.version; s.app.save(); s.close()
    def closeEvent(s, e):
        s.cancel = True; s.app.upd_win = None; e.accept()
        if s.required and not s.done: s.app.quit()


class UpdateMini(QWidget):
    """Small progress card in the screen corner: shown while the update downloads after the start-up screen is put away."""
    def __init__(s):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating); s.setStyleSheet(CSS); s.M = 14; s.d = None; s.resize(340 + 2 * s.M, 112 + 2 * s.M)
        v = QVBoxLayout(s); v.setContentsMargins(s.M + 16, s.M + 12, s.M + 16, s.M + 12); v.setSpacing(8)
        s.t = QLabel(tr("Updating…")); s.t.setObjectName("h2"); hd = QHBoxLayout(); hd.addWidget(s.t, 1)
        for ch, fn in (("—", lambda: s._size(True)), ("□", lambda: s._size(False)), ("×", s.hide)):
            b = QPushButton(ch); b.setFixedSize(28, 24); b.setStyleSheet("QPushButton{border:none;background:transparent;padding:0;font-size:15px}QPushButton:hover{background:#eef4ef}"); b.clicked.connect(fn); hd.addWidget(b)
        v.addLayout(hd); s.bar = QProgressBar(); s.bar.setRange(0, 100); v.addWidget(s.bar); s.sub = QLabel(""); s.sub.setObjectName("sub"); v.addWidget(s.sub)
        ag = QGuiApplication.primaryScreen().availableGeometry(); s.move(ag.right() - s.width() + s.M - 14, ag.bottom() - s.height() + s.M - 14); s.show()
    def _size(s, small):
        s.bar.setVisible(not small); s.sub.setVisible(not small); h = (52 if small else 112) + 2 * s.M; y = s.y() + s.height() - h; s.resize(s.width(), h); s.move(s.x(), y)
    def mousePressEvent(s, e): s.d = e.globalPosition().toPoint() - s.pos()
    def mouseMoveEvent(s, e):
        if s.d is not None: s.move(e.globalPosition().toPoint() - s.d)
    def mouseReleaseEvent(s, e): s.d = None
    def set(s, pct, text=""): s.bar.setValue(int(pct)); s.sub.setText(text)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); box = QRectF(s.M, s.M, s.width() - 2 * s.M, s.height() - 2 * s.M)
        shadow(p, box, 14, 12, 38, 4); p.setBrush(QColor("#ffffff")); p.setPen(QPen(QColor(LINE_HEX), 1)); p.drawRoundedRect(box.adjusted(.5, .5, -.5, -.5), 14, 14)
