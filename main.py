"""Bayannor Kontho — offline voice typing + Unicode Bangla keyboard. Entry point."""
import os, sys, tempfile, traceback
if getattr(sys, "frozen", False) and sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, "w")
os.environ.setdefault("QT_LOGGING_RULES", "qt.text.font.db=false")

def _log_error(t, v, tb):
    """PyQt6 closes the whole app on an unhandled error inside a slot or timer. Log it and carry on instead."""
    try:
        from bayannor_kontho.settings import log; log("ERROR: " + "".join(traceback.format_exception(t, v, tb)))
    except Exception: pass

def main():
    sys.excepthook = _log_error
    from PyQt6.QtCore import QLockFile, Qt
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from bayannor_kontho.ui.theme import app_icon
    from bayannor_kontho import settings
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False); app.setApplicationName("BayannorKontho")
    if "--make-icon" in sys.argv:
        app_icon()[1].save(os.path.join(settings.BASE, "bayannor.ico"), "ICO"); return 0
    from bayannor_kontho.ui.theme import load_fonts; load_fonts()
    app.setWindowIcon(app_icon()[0])
    from bayannor_kontho import admin
    lock = QLockFile(os.path.join(tempfile.gettempdir(), "bayannor-kontho-admin.lock" if admin.IS_ADMIN_BUILD else "bayannor-kontho.lock")); lock.setStaleLockTime(0)
    if not lock.tryLock(200):
        QMessageBox.information(None, "Bayannor Kontho", "Bayannor Kontho is already running (look for the toolbar or the tray icon)."); return 0
    from bayannor_kontho.app import BayannorKontho
    k = BayannorKontho(app); k.start()
    try: return app.exec()
    finally: k.hook.stop(); lock.unlock()

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception:
        try:
            from bayannor_kontho.settings import log; log(traceback.format_exc())
        except Exception: pass
        raise
