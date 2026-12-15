"""Bayannor Kontho — offline voice typing + Unicode Bangla keyboard. Entry point."""
import os, sys, tempfile, traceback
if getattr(sys, "frozen", False) and sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, "w")
os.environ.setdefault("QT_LOGGING_RULES", "qt.text.font.db=false")

def _crash_guard():
    """An error in any slot or thread is written to log.txt instead of closing the app."""
    import threading, faulthandler
    from july36 import settings
    def hook(t, v, tb): settings.log("UNCAUGHT: " + "".join(traceback.format_exception(t, v, tb)))
    sys.excepthook = hook
    threading.excepthook = lambda a: hook(a.exc_type, a.exc_value, a.exc_traceback)
    try: faulthandler.enable(open(os.path.join(settings.DATA, "crash.txt"), "a"))
    except Exception: pass

def main():
    from PyQt6.QtCore import QLockFile, Qt
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from july36.ui.theme import app_icon
    from july36 import settings
    _crash_guard()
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
    finally: k.hook.stop(); lock.unlock()

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception:
        try:
            from july36.settings import log; log(traceback.format_exc())
        except Exception: pass
        raise
