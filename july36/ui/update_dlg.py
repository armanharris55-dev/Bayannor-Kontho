"""'A new version is available' window: release notes, Update now / Later / Skip this version, download progress."""
import threading
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar, QTextEdit
from .theme import app_icon
from .settings_win import CSS
from .. import VERSION, updater


class UpdateDialog(QWidget):
    prog = pyqtSignal(int, int); ok = pyqtSignal(str); fail = pyqtSignal(str)

    def __init__(s, app, upd, required=True):
        super().__init__(); s.setObjectName("root"); s.app, s.upd, s.cancel, s.busy, s.required, s.done = app, upd, False, False, required, False
        if required: s.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        s.setWindowTitle("July 36 - Update available"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(500, 420)
        v = QVBoxLayout(s); v.setContentsMargins(20, 18, 20, 18); v.setSpacing(10)
        t = QLabel(f"<span style='font-size:20px;font-weight:bold'>July 36 {upd.version} is available</span><br>"
                   f"<span style='color:#5d6d62'>You have version {VERSION}. This update is required: install it to keep using July 36.</span>"); t.setTextFormat(Qt.TextFormat.RichText); v.addWidget(t)
        if upd.notes:
            n = QTextEdit(); n.setReadOnly(True); n.setMarkdown(upd.notes[:4000]); v.addWidget(n, 1)
        else: v.addStretch(1)
        s.msg = QLabel("The update is installing. July 36 will close and start again by itself."); s.msg.setWordWrap(True); v.addWidget(s.msg)
        s.bar = QProgressBar(); s.bar.setRange(0, 100); s.bar.setVisible(False); v.addWidget(s.bar)
        h = QHBoxLayout(); s.go, s.later, s.skip = QPushButton("Update now"), QPushButton("Later"), QPushButton("Skip this version")
        s.go.setObjectName("primary"); s.go.clicked.connect(s.start); s.later.clicked.connect(s.close); s.skip.clicked.connect(s._skip)
        h.addStretch(1); h.addWidget(s.go); v.addLayout(h); s.later.hide(); s.skip.hide()                  # no Later, no Skip: the update is required
        s.prog.connect(s._prog); s.ok.connect(s._done); s.fail.connect(s._failed)
        QTimer.singleShot(400, s.start)                                                                    # starts by itself, no click needed

    def start(s):
        s.busy, s.cancel = True, False
        s.go.setEnabled(False); s.skip.setEnabled(False); s.bar.setVisible(True); s.bar.setValue(0); s.msg.setText("Downloading…")
        def run():
            try: s.ok.emit(updater.download(s.upd, lambda d, t: s.prog.emit(d, t), lambda: s.cancel))
            except updater.Cancelled: pass
            except updater.UpdateError as e: s.fail.emit(str(e))
            except Exception as e: s.fail.emit(str(e)[:120] or e.__class__.__name__)
        threading.Thread(target=run, daemon=True).start()

    def _prog(s, done, total):
        if total: s.bar.setRange(0, 100); s.bar.setValue(int(done * 100 / total)); s.msg.setText(f"Downloading… {done / 1048576:.0f} / {total / 1048576:.0f} MB")
        else: s.bar.setRange(0, 0); s.msg.setText(f"Downloading… {done / 1048576:.0f} MB")

    def _done(s, path):
        s.done = True
        s.msg.setText("Installing. July 36 will restart in a moment."); s.bar.setRange(0, 100); s.bar.setValue(100)
        try: s.app.install_update(path)
        except updater.UpdateError as e: s._failed(str(e))

    def _failed(s, text):
        s.busy = False; s.done = False; s.bar.setVisible(False); s.msg.setText("Update failed: " + text); s.go.setText("Try again"); s.go.setEnabled(True); s.skip.setEnabled(True)

    def _skip(s): s.app.cfg["skip_version"] = s.upd.version; s.app.save(); s.close()
    def closeEvent(s, e):
        s.cancel = True; s.app.upd_win = None; e.accept()
        if s.required and not s.done: s.app.quit()                              # closing the required-update window closes July 36: the old version is not used
