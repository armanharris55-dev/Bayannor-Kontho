"""Kotha — offline voice typing + Unicode Bangla keyboard. Entry point."""
import os, sys, tempfile, traceback
if getattr(sys, "frozen", False) and sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, "w")
os.environ.setdefault("QT_LOGGING_RULES", "qt.text.font.db=false")

def main():
    from PyQt6.QtCore import QLockFile, Qt
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from kotha.ui.theme import app_icon
    from kotha import settings
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False); app.setApplicationName("Kotha")
    if "--make-icon" in sys.argv:
        app_icon()[1].save(os.path.join(settings.BASE, "kotha.ico"), "ICO"); return 0
    app.setWindowIcon(app_icon()[0])
    lock = QLockFile(os.path.join(tempfile.gettempdir(), "kotha.lock")); lock.setStaleLockTime(0)
    if not lock.tryLock(200):
        QMessageBox.information(None, "Kotha", "Kotha is already running (look for the toolbar or the tray icon)."); return 0
    from kotha.app import Kotha
    k = Kotha(app); k.start()
    try: return app.exec()
    finally: k.hook.stop(); lock.unlock()

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception:
        try:
            from kotha.settings import log; log(traceback.format_exc())
        except Exception: pass
        raise
