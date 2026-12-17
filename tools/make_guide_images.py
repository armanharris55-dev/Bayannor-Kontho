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
from bayannor_kontho import i18n, settings
from bayannor_kontho.ui import theme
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
    from bayannor_kontho.ui.toolbar import Toolbar, LangPopup, TranslatePopup
    tb = Toolbar(cfg); tb.show(); pump(); cells = tb.cells(); M = 14
    from bayannor_kontho.ui import toolbar as TBm
    M = getattr(TBm, "M", 14)
    base = tb.grab(); save("toolbar", on_desk(base, pad=10))
    order = ["handle", "lang", "mode", "tr", "mic", "hist", "gear", "toggle"]
    save("toolbar_numbered", on_desk(mark(base, [(i + 1, cells[n].center().x() + M, cells[n].top() + M - 2 if False else M + 2) for i, n in enumerate(order)]), pad=10))

    def zoom(n, name, f=2.6):
        r = cells[n].translated(M, M).adjusted(-4, -4, 4, 4); cp = base.copy(r).scaledToWidth(int(r.width() * f), Qt.TransformationMode.SmoothTransformation); save(name, on_desk(cp, pad=14))
    for n in order: zoom(n, "cell_" + n)
    tb.state = "rec"; tb.levels = [0.2, 0.5, 0.9, 0.6, 0.8, 0.4, 0.7, 0.3, 0.15]; tb.update(); pump(); rec = tb.grab(); r = cells["mic"].translated(M, M).adjusted(-4, -4, 4, 4)
    save("cell_mic_rec", on_desk(rec.copy(r).scaledToWidth(int(r.width() * 2.6), Qt.TransformationMode.SmoothTransformation), pad=14)); tb.state = "idle"; tb.update()
    tb.state = "rec"; tb.levels = [0.2, 0.5, 0.9, 0.6, 0.8, 0.4, 0.7, 0.3, 0.15]; tb.update(); pump(); save("toolbar_rec", on_desk(tb.grab(), pad=10)); tb.state = "idle"; tb.update()
    cfgc = dict(cfg, collapsed=True); tc = Toolbar(cfgc); tc.show(); pump(); pill = tc.grab(); save("toolbar_collapsed", on_desk(pill, pad=10)); tc.close()
    SW_, SH_ = 760, 400; scr = QPixmap(SW_, SH_); scr.fill(QColor("#2b3a33")); q = QPainter(scr); q.setRenderHint(QPainter.RenderHint.Antialiasing); q.fillRect(0, SH_ - 26, SW_, 26, QColor("#1b2520"))
    q.setPen(QColor("#9fb3a7")); q.setFont(QFont("Noto Sans", 11)); q.drawText(QRect(0, SH_ - 26, SW_, 26), Qt.AlignmentFlag.AlignCenter, "taskbar"); q.setBrush(QColor("#f6f9f6")); q.setPen(Qt.PenStyle.NoPen); q.drawRoundedRect(150, 70, 470, 250, 8, 8)
    q.drawPixmap((SW_ - base.width()) // 2, 4, base); q.drawPixmap(-8, SH_ // 2 - pill.height() // 2 - 13, pill); q.end()
    save("screen_layout", mark(scr, [(1, 92, 32), (2, 100, SH_ // 2 - 1)], 16))
    for nm, cls, arg in (("lang_popup", LangPopup, (cfg.get("lang", "uni"), tb.k)), ("translate_popup", TranslatePopup, (cfg, tb.k))):
        try:
            pp = cls(*arg); pp.show(); pump(); save(nm, on_desk(pp.grab(), pad=10)); pp.close()
        except Exception as e: print("skip", nm, e)
    tb.close()
    # tray menu
    from bayannor_kontho.ui import icons, style
    I = lambda n: icons.icon(n, "#14251a", 18); T = i18n.t; m = QMenu(); m.setStyleSheet(style.controls(13))
    m.addAction(I("panel-left-close"), T("Show toolbar")); m.addAction(I("book-open"), T("How to use Bayannor Kontho")); m.addAction(I("languages"), T("Translator pad")); m.addAction(I("history"), T("History")); m.addAction(I("settings"), T("Settings"))
    m.addAction(I("refresh-cw"), T("Check for updates")); m.addSeparator(); m.addAction(I("power"), T("Quit")); m.ensurePolished(); m.resize(m.sizeHint()); save("tray_menu", on_desk(m.grab(), pad=14))
    # translate card + chip
    from bayannor_kontho.ui.translate_ui import TranslateCard, TranslateChip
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

if __name__ == "__main__":
    for lang in ("en", "bn"): make(lang, os.path.join(ROOT, "assets", "guide", lang)); print("done", lang)
