"""Bayannor Kontho — offline voice typing + Unicode Bangla keyboard. Entry point."""
import os, sys, tempfile, traceback
if getattr(sys, "frozen", False) and sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, "w")
os.environ.setdefault("QT_LOGGING_RULES", "qt.text.font.db=false")

def _crash_log(kind, err, tb):
    """An error in a button or timer is written to crash.log; without this PyQt6 closes the whole app."""
    import os, traceback
    try:
        with open(os.path.join(os.path.expanduser("~"), "bayannor-crash.log"), "a", encoding="utf-8") as f: f.write("".join(traceback.format_exception(kind, err, tb)))
    except OSError: pass
sys.excepthook = _crash_log
try:                                                        # a hard crash (no Python error) is written to the same file
    import faulthandler; faulthandler.enable(open(os.path.join(os.path.expanduser("~"), "bayannor-crash.log"), "a"))
except Exception: pass

def main():
    from PyQt6.QtCore import QLockFile, Qt
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from july36.ui.theme import app_icon
    from july36 import settings
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False); app.setApplicationName("BayannorKontho")
    if "--make-icon" in sys.argv:
        app_icon()[1].save(os.path.join(settings.BASE, "july36.ico"), "ICO"); return 0
    from july36.ui.theme import load_fonts; load_fonts()
    app.setWindowIcon(app_icon()[0])
    lock = QLockFile(os.path.join(tempfile.gettempdir(), "july36.lock")); lock.setStaleLockTime(0)
    if not lock.tryLock(200):
        QMessageBox.information(None, "Bayannor Kontho", "Bayannor Kontho is already running (look for the toolbar or the tray icon)."); return 0
    from july36.app import July36
    k = July36(app); k.start()
    try: return app.exec()
    finally:
        k.hook.stop(); lock.unlock()
        if app.property("restart"):
            from PyQt6.QtCore import QProcess
            QProcess.startDetached(sys.executable, sys.argv[1:] if getattr(sys, "frozen", False) else sys.argv)

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception:
        try:
            from july36.settings import log; log(traceback.format_exc())
        except Exception: pass
        raise
