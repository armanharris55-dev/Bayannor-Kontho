"""Renders the pictures used by the in-app guide from the REAL app widgets.
Run:  python tools/make_guide_images.py      (offscreen; works on Windows and Linux)
Output: assets/guide/<en|bn>/*.png"""
import os, sys, types
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from PyQt6.QtWidgets import QApplication, QMenu, QWidget
from PyQt6.QtGui import QPainter, QColor, QPixmap, QFont, QPen
from PyQt6.QtCore import Qt, QPoint, QRect, QTimer
app = QApplication.instance() or QApplication([])
from july36 import i18n, settings
from july36.ui import theme
try: theme.load_fonts()
except Exception: pass

def pump(n=6):
    for _ in range(n): app.processEvents()

def mark(pm, items, r=15):
    """items: [(n, x, y)] numbered green circles"""
    pm = pm.copy(); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    for n, x, y in items:
        p.setBrush(QColor("#d6342b")); p.setPen(QPen(QColor("#ffffff"), 2)); p.drawEllipse(QPoint(x, y), r, r)
        f = QFont(); f.setPixelSize(17); f.setBold(True); p.setFont(f); p.setPen(QColor("#ffffff")); p.drawText(QRect(x - r, y - r, 2 * r, 2 * r), Qt.AlignmentFlag.AlignCenter, str(n))
    p.end(); return pm

def on_desk(pm, w=None, h=None, pad=26, bg="#e9efe9"):
    out = QPixmap((w or pm.width() + 2 * pad), (h or pm.height() + 2 * pad)); out.fill(QColor(bg)); p = QPainter(out); p.drawPixmap(pad, pad, pm); p.end(); return out

def make(lang, out):
    os.makedirs(out, exist_ok=True); i18n.set_lang(lang)
    cfg = dict(settings.DEFAULTS); cfg.update(ui_lang=lang, mode="offline", first_run=False, autohide=False, collapse_after=0, hide_after=0)
    save = lambda n, pm: pm.save(os.path.join(out, n + ".png"))
    from july36.ui.toolbar import Toolbar, LangPopup, TranslatePopup
    tb = Toolbar(cfg); tb.show(); pump(); cells = tb.cells(); M = 14
    from july36.ui import toolbar as TBm
    M = getattr(TBm, "M", 14)
    base = tb.grab(); save("toolbar", on_desk(base, pad=10))
    order = ["handle", "lang", "mode", "tr", "mic", "hist", "gear", "toggle"]
    save("toolbar_numbered", on_desk(mark(base, [(i + 1, cells[n].center().x() + M, cells[n].top() + M - 2 if False else M + 2) for i, n in enumerate(order)]), pad=10))
    tb.state = "rec"; tb.levels = [0.2, 0.5, 0.9, 0.6, 0.8, 0.4, 0.7, 0.3, 0.15]; tb.update(); pump(); save("toolbar_rec", on_desk(tb.grab(), pad=10)); tb.state = "idle"; tb.update()
    cfgc = dict(cfg, collapsed=True); tc = Toolbar(cfgc); tc.show(); pump(); save("toolbar_collapsed", on_desk(tc.grab(), pad=10)); tc.close()
    for nm, cls, arg in (("lang_popup", LangPopup, (cfg.get("lang", "uni"), tb.k)), ("translate_popup", TranslatePopup, (cfg, tb.k))):
        try:
            pp = cls(*arg); pp.show(); pump(); save(nm, on_desk(pp.grab(), pad=10)); pp.close()
        except Exception as e: print("skip", nm, e)
    tb.close()
    # tray menu
    from july36.ui import icons, style
    I = lambda n: icons.icon(n, "#14251a", 18); T = i18n.t; m = QMenu(); m.setStyleSheet(style.controls(13))
    m.addAction(I("panel-left-close"), T("Show toolbar")); m.addAction(I("book-open"), T("How to use July 36")); m.addAction(I("languages"), T("Translator pad")); m.addAction(I("history"), T("History")); m.addAction(I("settings"), T("Settings"))
    m.addAction(I("refresh-cw"), T("Check for updates")); m.addSeparator(); m.addAction(I("power"), T("Quit")); m.ensurePolished(); m.resize(m.sizeHint()); save("tray_menu", on_desk(m.grab(), pad=14))
    # translate card + chip
    from july36.ui.translate_ui import TranslateCard, TranslateChip
    ch = TranslateChip(300, 200); pump(); chp = ch.grab(); ch.close()
    card = TranslateCard("Hello, how are you today? I hope you are doing well.", "হ্যালো, আজ আপনি কেমন আছেন? আশা করি আপনি ভালো আছেন।", "en", "bn", "offline", True, (100, 100, 10, 10), dict(cfg)); card.show(); pump(); cp = card.grab(); save("card", on_desk(cp, pad=12))
    try:
        card.hb.setChecked(True)
    except Exception: pass
    pump(); save("card_history", on_desk(card.grab(), pad=12)); card.close()
    # selection + chip composite
    W, H = 560, 230; sel = QPixmap(W, H); sel.fill(QColor("#ffffff")); p = QPainter(sel); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    f = QFont("Noto Sans", 14); p.setFont(f); p.setPen(QColor("#222")); p.drawText(30, 60, "Please send me the report by tomorrow morning."); 
    p.fillRect(30, 84, 300, 30, QColor("#b6d7ff")); p.setPen(QColor("#222")); p.drawText(34, 106, "Hello, how are you today?"); p.drawText(30, 150, "Thank you very much for your help.")
    p.drawPixmap(160, 118, chp.scaledToWidth(int(chp.width() * 1.0))); p.end(); save("select_translate", on_desk(sel, pad=14))
    # settings pages
    from july36.ui import settings_win as SW
    class A:
        hook = types.SimpleNamespace(ok=True, err="", elevated=False); model_status = lambda s, k=None: ("ok", "Ready", False)
        def pack_status(s): return ("ok", "Offline translation pack installed. It works without internet.", None, False)
        elevated_issue = lambda s: False; busy = False
        def __getattr__(s, k): return lambda *a, **kw: None
    a = A(); a.cfg = cfg; sw = SW.SettingsWindow(cfg, a); sw.resize(960, 680); sw.show()
    for i, nm in ((0, "set_general"), (1, "set_hotkeys"), (3, "set_models"), (4, "set_gemini"), (5, "set_translation"), (6, "set_typing"), (7, "set_updates")):
        sw.grp.button(i).click(); pump(10); save(nm, sw.grab())
    sw.close()
    # update toast
    try:
        from july36.ui.update_dlg import UpdateToast
        u = types.SimpleNamespace(version="2.6", notes="- A translate card you can move, with history.\n- Models download by themselves.")
        t = UpdateToast(u, play_sound=False); t.show(); pump(); save("update_toast", on_desk(t.grab(), pad=10)); t.close()
    except Exception as e: print("skip update", e)

if __name__ == "__main__":
    for lang in ("en", "bn"): make(lang, os.path.join(ROOT, "assets", "guide", lang)); print("done", lang)
