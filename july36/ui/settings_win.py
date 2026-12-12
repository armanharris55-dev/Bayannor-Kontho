import json, os, threading
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QUrl, QSize
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox, QSlider, QScrollArea, QProgressBar,
                             QFrame, QStackedWidget, QButtonGroup, QDialog, QTextEdit)
from .theme import app_icon, logo_pixmap, asset
from . import icons
from .. import VERSION, BRAND
from ..i18n import t
from ..keyboard import nice
from ..audio import input_devices, test_mic, pick, refresh as refresh_audio
from ..translate import nllb_path

CSS = """QWidget{font-family:'Segoe UI','Nirmala UI',sans-serif;font-size:13px;color:#123d1e;background:#f5f8f0}
QPushButton{background:#ffffff;border:1px solid #c9d6bc;border-radius:7px;padding:7px 14px;font-weight:600}QPushButton:hover{background:#edf3e4;border-color:#9db98f}QPushButton:pressed{background:#dbe8cc}
QPushButton:disabled{color:#9aa99a;border-color:#dde5d3;background:#f1f5ea}
QComboBox{background:#fff;border:1px solid #c9d6bc;border-radius:7px;padding:5px 10px;min-height:22px}QComboBox:hover{border-color:#9db98f}QComboBox::drop-down{border:none;width:22px}
QComboBox QAbstractItemView{background:#fff;border:1px solid #c9d6bc;selection-background-color:#0f5132;selection-color:#fff;outline:0}
QProgressBar{border:none;background:#e3ebd9;border-radius:4px;height:8px;text-align:center}QProgressBar::chunk{background:#0f5132;border-radius:4px}
QCheckBox{spacing:9px;background:transparent}QLabel{background:transparent}QScrollArea{border:none}
QSlider::groove:horizontal{height:5px;background:#d5e0c8;border-radius:2px}QSlider::handle:horizontal{background:#0f5132;width:16px;height:16px;margin:-6px 0;border-radius:8px}QSlider::sub-page:horizontal{background:#0f5132;border-radius:2px}
QScrollBar:vertical{width:10px;background:transparent}QScrollBar::handle:vertical{background:#c3d0b6;border-radius:4px;min-height:30px}QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}
QTextEdit{background:#fff;border:1px solid #c9d6bc;border-radius:7px}
QPushButton#cta{background:#d6202f;color:#fff;border:1px solid #a8121f;font-size:14px}QPushButton#cta:hover{background:#bb1826}
QPushButton#primary{background:#0f5132;color:#fff;border:1px solid #0b3d26}QPushButton#primary:hover{background:#136a40}"""
SIDE = ("QFrame#side{background:#0f3d2a}QFrame#side QLabel{color:#e8f1df;background:transparent}"
        "QPushButton#nav{background:transparent;color:#d8e6cf;border:none;border-radius:8px;text-align:left;padding:10px 14px;font-size:13.5px;font-weight:500}"
        "QPushButton#nav:hover{background:#17503a}QPushButton#nav:checked{background:#e3f0d6;color:#0f3d2a;font-weight:700}")

def dot(color, text): return f"<span style='color:{color}'>&#9679;</span>&nbsp;{text}"
GOOD, BAD, WARN, MUTE = "#1b8a3e", "#c4172a", "#c98a05", "#8a998a"

def licences(): return t("LICENCES_TEXT")
LICENCES_EN = """This app uses these open-source components:
 - OpenAI Whisper models (MIT) and faster-whisper (MIT)
 - CTranslate2 (MIT), SentencePiece (Apache-2.0), Tokenizers (Apache-2.0), NumPy (BSD-3), sounddevice (MIT), pyperclip (BSD)
 - PyQt6 (GPL v3 / Riverbank commercial licence)
 - Offline translation pack: NLLB-200 by Meta (CC-BY-NC 4.0, non-commercial)
 - The Bangla speech model is a community fine-tune of Whisper; see its Hugging Face page for its licence.
Please review these licences before any commercial distribution."""

def load_about():
    d = {"company": "Possify 360", "copyright": "© 2026 Possify 360. All rights reserved.", "links": []}
    try:
        with open(asset("about.json"), encoding="utf-8") as f: d.update(json.load(f))
    except Exception: pass
    return d

def ibtn(text, icon=None, color="#123d1e", object_name=None, size=17):
    b = QPushButton(text)
    if icon: b.setIcon(icons.qicon(icon, color, size)); b.setIconSize(QSize(size, size))
    if object_name: b.setObjectName(object_name)
    b.setCursor(Qt.CursorShape.PointingHandCursor); return b

def card(title=None, sub=None):
    f = QFrame(); f.setObjectName("card"); f.setStyleSheet("QFrame#card{background:#ffffff;border:1px solid #dbe5d0;border-radius:12px}"); v = QVBoxLayout(f); v.setContentsMargins(18, 16, 18, 16); v.setSpacing(10)
    if title: l = QLabel(title); l.setStyleSheet("font-size:14.5px;font-weight:700;background:transparent;border:none"); v.addWidget(l)
    if sub: l = QLabel(sub); l.setWordWrap(True); l.setStyleSheet("color:#5f7262;background:transparent;border:none"); v.addWidget(l)
    return f, v

def row(label, w):
    box = QWidget(); box.setStyleSheet("background:transparent"); h = QHBoxLayout(box); h.setContentsMargins(0, 0, 0, 0); l = QLabel(label); l.setMinimumWidth(190); h.addWidget(l); h.addWidget(w, 1); return box

def page(title, sub, *cards):
    sc = QScrollArea(); sc.setWidgetResizable(True); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(14)
    l = QLabel(title); l.setStyleSheet("font-size:23px;font-weight:700"); v.addWidget(l)
    if sub: l = QLabel(sub); l.setWordWrap(True); l.setStyleSheet("color:#5f7262;font-size:13px"); v.addWidget(l)
    for c in cards: v.addWidget(c)
    v.addStretch(1); sc.setWidget(w); return sc

class SettingsWindow(QWidget):
    changed = pyqtSignal(); mic_result = pyqtSignal(str); pack_progress = pyqtSignal(int, str)
    def __init__(s, cfg, app, start_page=0):
        super().__init__(); s.cfg, s.app = cfg, app; s.setWindowTitle(f"{BRAND} — {t('Settings')}"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(920, 650); s.setMinimumSize(800, 540)
        root = QHBoxLayout(s); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        side = QFrame(); side.setObjectName("side"); side.setFixedWidth(220); side.setStyleSheet(SIDE); sv = QVBoxLayout(side); sv.setContentsMargins(10, 0, 10, 0); sv.setSpacing(2)
        top = QWidget(); top.setStyleSheet("background:transparent"); th = QHBoxLayout(top); th.setContentsMargins(8, 20, 6, 16); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]
        lg.setPixmap(pm.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); th.addWidget(lg)
        nm = QLabel(f"<b style='font-size:17px'>{BRAND}</b><br><span style='font-size:11px;color:#a9c4a6'>{t('Settings')}</span>"); th.addWidget(nm, 1); sv.addWidget(top)
        s.stack = QStackedWidget(); s.grp = QButtonGroup(s); s.grp.setExclusive(True)
        pages = [(t("General"), "sliders", s._general()), (t("Hotkeys"), "keyboard", s._hotkeys()), (t("Microphone"), "mic", s._mic()), (t("Voice models"), "wave", s._models()),
                 (t("Translation"), "globe", s._translation()), (t("Unicode typing"), "type", s._typing()), (t("About"), "info", s._about())]
        for i, (name, ic, pg) in enumerate(pages):
            b = QPushButton("  " + name); b.setObjectName("nav"); b.setCheckable(True); b.setIcon(icons.nav_icon(ic)); b.setIconSize(QSize(18, 18)); b.setCursor(Qt.CursorShape.PointingHandCursor)
            s.grp.addButton(b, i); sv.addWidget(b); s.stack.addWidget(pg)
        s.grp.idClicked.connect(s._go); sv.addStretch(1)
        site = load_about().get("website_url") or "https://possify360.com/"
        ft = QLabel(f"v{VERSION}  ·  <a href='{site}' style='color:#cfe5c8;text-decoration:none'>Possify 360</a>"); ft.setTextFormat(Qt.TextFormat.RichText); ft.setOpenExternalLinks(True)
        ft.setStyleSheet("color:#a9c4a6;font-size:11.5px;padding:14px 10px;background:transparent"); sv.addWidget(ft)
        root.addWidget(side); root.addWidget(s.stack, 1); s.mic_result.connect(s._mic_done); s.pack_progress.connect(s._pack_prog)
        s.go(start_page); s.t = QTimer(s); s.t.timeout.connect(s._status); s.t.start(1000); s._status()
    def go(s, i): s.grp.button(i).setChecked(True); s._go(i)
    def _go(s, i):
        s.stack.setCurrentIndex(i)
        if i == 2: s._fill_mics()
    def _set(s, k, val): s.cfg[k] = val; s.changed.emit()
    def page_index(s): return s.stack.currentIndex()

    # ----- pages -----
    def _general(s):
        c, v = card(t("Language & behaviour")); s.lg = QComboBox(); s.lg.addItem(t("Unicode (Bangla)"), "uni"); s.lg.addItem(t("English"), "en"); s.lg.setCurrentIndex(s.lg.findData(s.cfg["lang"]))
        s.lg.activated.connect(lambda: s.app.set_lang(s.lg.currentData())); v.addWidget(row(t("Typing & voice language"), s.lg))
        s.ul = QComboBox(); s.ul.addItem("English", "en"); s.ul.addItem("বাংলা", "bn"); s.ul.setCurrentIndex(s.ul.findData(s.cfg.get("ui_lang", "en"))); s.ul.activated.connect(lambda: s.app.set_ui_lang(s.ul.currentData())); v.addWidget(row(t("Interface language"), s.ul))
        s.au = QCheckBox(t("Start with Windows")); s.au.setChecked(s.cfg.get("autostart", False)); s.au.toggled.connect(s._auto); v.addWidget(s.au)
        s.ap = QCheckBox(t("Add punctuation and a capital letter automatically")); s.ap.setChecked(s.cfg.get("auto_punct", True)); s.ap.toggled.connect(lambda x: s._set("auto_punct", x)); v.addWidget(s.ap)
        s.sp = QCheckBox(t("Show the start-up screen")); s.sp.setChecked(s.cfg.get("splash", True)); s.sp.toggled.connect(lambda x: s._set("splash", x)); v.addWidget(s.sp)
        c2, v2 = card(t("Toolbar"), t("Drag it from anywhere. Right-click it for Hide and Auto-hide. When hidden, double-click it to bring it back."))
        s.sz = QSlider(Qt.Orientation.Horizontal); s.sz.setRange(50, 150); s.sz.setValue(s.cfg.get("ui_scale", 78)); s.szl = QLabel(f"{s.sz.value()} %"); s.szl.setFixedWidth(50)
        s.sz.valueChanged.connect(lambda x: s.szl.setText(f"{x} %")); s.sz.sliderReleased.connect(lambda: s._set("ui_scale", s.sz.value()))
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(s.sz, 1); h.addWidget(s.szl); v2.addWidget(row(t("Size"), w))
        s.ah = QComboBox()
        for secs, txt in ((0, t("Never")), (3, t("3 seconds")), (4, t("4 seconds")), (5, t("5 seconds")), (10, t("10 seconds"))): s.ah.addItem(txt, secs)
        s.ah.setCurrentIndex(max(0, s.ah.findData(s.cfg.get("autohide", 0)))); s.ah.activated.connect(lambda: s._set("autohide", s.ah.currentData())); v2.addWidget(row(t("Auto-hide after"), s.ah))
        rp = ibtn(t("Reset toolbar position"), "refresh"); rp.clicked.connect(lambda: s.app.reset_pos()); v2.addWidget(rp)
        c3, v3 = card(t("Updates")); s.cu = QCheckBox(t("Check for updates automatically")); s.cu.setChecked(s.cfg.get("auto_update", True)); s.cu.toggled.connect(lambda x: s._set("auto_update", x)); v3.addWidget(s.cu)
        ub = ibtn(t("Check for updates now"), "download"); ub.clicked.connect(lambda: s.app.check_updates(manual=True)); v3.addWidget(ub)
        return page(t("General"), t("The basics."), c, c2, c3)
    def _hotkeys(s):
        c, v = card(t("Keyboard shortcuts"), t("Click a button, then press the keys you want (for example Alt, F8 or Ctrl+Shift+L). Esc cancels.")); s.hk = {}
        for key, label in (("ptt", t("Push-to-talk (hold, speak, release)")), ("hk_lang", t("Switch language")), ("hk_translate", t("Translate selected text"))):
            b = ibtn(nice(s.cfg[key]), "keyboard"); b.setMinimumHeight(36); b.clicked.connect(lambda _, k=key: s._capture(k)); s.hk[key] = b; v.addWidget(row(label, b))
        return page(t("Hotkeys"), t("Everything can be changed."), c)
    def _mic(s):
        c, v = card(t("Input device"), t("Automatic = a connected headset or Bluetooth headphones are used at once; when you remove them the app goes back to the Windows default microphone."))
        s.mic = QComboBox(); s.mic.activated.connect(lambda: s._set("mic", s.mic.currentData())); v.addWidget(row(t("Microphone"), s.mic)); s._fill_mics()
        s.ph = QCheckBox(t("Prefer a headset / headphones microphone when one is connected")); s.ph.setChecked(s.cfg.get("prefer_headset", True)); s.ph.toggled.connect(lambda x: s._set("prefer_headset", x)); v.addWidget(s.ph)
        c2, v2 = card(t("Test")); s.mt = ibtn(t("Test microphone (speak for 2 seconds)"), "mic"); s.mt.clicked.connect(s._test); s.lvl = QProgressBar(); s.lvl.setRange(0, 100); s.lvl.setTextVisible(False)
        s.mres = QLabel(""); s.mres.setWordWrap(True); s.mres.setTextFormat(Qt.TextFormat.RichText); [v2.addWidget(x) for x in (s.mt, s.lvl, s.mres)]
        c3, v3 = card(t("Permissions & status")); s.st = QLabel(); s.st.setWordWrap(True); s.st.setTextFormat(Qt.TextFormat.RichText); v3.addWidget(s.st)
        ob = ibtn(t("Open Windows microphone privacy settings"), "link"); ob.clicked.connect(s.app.open_mic_settings); v3.addWidget(ob)
        return page(t("Microphone"), t("Choose how the app listens."), c, c2, c3)
    def _fill_mics(s):
        refresh_audio(); s.mic.clear(); s.mic.addItem(t("Automatic (headset if connected, else Windows default)"), "")
        for _, n in input_devices(): s.mic.addItem(n, n)
        s.mic.setCurrentIndex(max(0, s.mic.findData(s.cfg.get("mic", ""))))
    def _models(s):
        c, v = card(t("Voice models"), t("Models download in the background. Until one is ready you can already type Unicode Bangla and translate selected text; voice starts the moment the download finishes."))
        s.au_dl = QCheckBox(t("Download the model of the selected language automatically")); s.au_dl.setChecked(s.cfg.get("auto_download", True)); s.au_dl.toggled.connect(lambda x: s._set("auto_download", x)); v.addWidget(s.au_dl)
        s.mrow = {}
        for key, label in (("bn", t("Bangla (~1.5 GB)")), ("small", t("English small (~0.5 GB, faster)")), ("medium", t("English medium (~1.5 GB, more accurate)"))):
            lab, btn = QLabel(), ibtn(t("Download"), "download"); lab.setTextFormat(Qt.TextFormat.RichText); btn.clicked.connect(lambda _, k=key: s.app.ensure_model(k, manual=True)); s.mrow[key] = (lab, btn)
            w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(lab, 1); h.addWidget(btn); v.addWidget(row(label, w))
        c2, v2 = card(t("Options")); s.ms = QComboBox(); s.ms.addItem(t("Small (faster)"), "small"); s.ms.addItem(t("Medium (more accurate)"), "medium"); s.ms.setCurrentIndex(s.ms.findData(s.cfg.get("model_en", "small")))
        s.ms.activated.connect(lambda: (s._set("model_en", s.ms.currentData()), s.app.on_model_choice())); v2.addWidget(row(t("English model to use"), s.ms))
        s.dv = QComboBox(); [s.dv.addItem(tt, k) for tt, k in ((t("Automatic (GPU if available)"), "auto"), (t("CPU only"), "cpu"), (t("GPU (CUDA)"), "cuda"))]; s.dv.setCurrentIndex(s.dv.findData(s.cfg.get("device", "auto")))
        s.dv.activated.connect(lambda: s._set("device", s.dv.currentData())); v2.addWidget(row(t("Run on (after restart)"), s.dv))
        return page(t("Voice models"), t("Speech recognition runs on this computer."), c, c2)
    def _translation(s):
        c, v = card(t("Translation engine")); s.on = QCheckBox(t("Use online translation when the internet works")); s.on.setChecked(s.cfg.get("tr_online", True)); s.on.toggled.connect(lambda x: s._set("tr_online", x)); v.addWidget(s.on)
        s.pk = QLabel(); s.pk.setTextFormat(Qt.TextFormat.RichText); s.pb = ibtn(t("Download offline pack (~2.5 GB, non-commercial licence)"), "download"); s.pb.clicked.connect(s._pack); s.bar = QProgressBar(); s.bar.setVisible(False)
        [v.addWidget(x) for x in (s.pk, s.pb, s.bar)]; s._pk()
        return page(t("Translation"), t("Online first; the offline pack works without internet. Pick the languages with the Translate button on the toolbar."), c)
    def _typing(s):
        c, v = card(t("Unicode Bangla keyboard"), t("Type with your physical keyboard; Bangla appears in every app."))
        s.ko = QComboBox(); s.ko.addItem(t("Bijoy-style: type ি ে ৈ BEFORE the consonant"), "visual"); s.ko.addItem(t("Unicode order: type ি ে ৈ AFTER the consonant"), "unicode"); s.ko.setCurrentIndex(s.ko.findData(s.cfg.get("kar_order", "visual")))
        s.ko.activated.connect(lambda: s._set("kar_order", s.ko.currentData())); v.addWidget(row(t("Kar typing order"), s.ko))
        cb = ibtn(t("Show the Bangla keyboard chart (what each key types)"), "keyboard"); cb.clicked.connect(s.app.open_chart); eb = ibtn(t("Edit key layout file (advanced: change single keys)"), "type"); eb.clicked.connect(s.app.edit_layout)
        v.addWidget(cb); v.addWidget(eb)
        return page(t("Unicode typing"), t("Kar signs, hasanta (্), conjuncts and reph all work in both orders."), c)
    def _about(s):
        a = load_about(); dev = a.get("developer", {}) or {}; cards = []
        c, v = card(); top = QWidget(); top.setStyleSheet("background:transparent"); h = QHBoxLayout(top); h.setContentsMargins(0, 0, 0, 0); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]
        lg.setPixmap(pm.scaled(88, 88, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); h.addWidget(lg)
        tl = QLabel(f"<span style='font-size:26px;font-weight:700'>{BRAND}</span><br>{t('Offline voice typing & Unicode Bangla keyboard')}<br><span style='color:#5f7262'>{t('Version')} {VERSION} · {t('by')} {a.get('company', '')}</span>")
        tl.setTextFormat(Qt.TextFormat.RichText); h.addWidget(tl, 1); v.addWidget(top); cards.append(c)
        def link_row(items, lay):
            w = QWidget(); w.setStyleSheet("background:transparent"); hh = QHBoxLayout(w); hh.setContentsMargins(0, 0, 0, 0)
            for n, ic, u in items:
                if n and u: b = ibtn(n, ic); b.clicked.connect(lambda _, url=u: QDesktopServices.openUrl(QUrl(url))); hh.addWidget(b)
            hh.addStretch(1); lay.addWidget(w)
        cc, vv = card(f"{t('About')} {a.get('company', '')}")
        if a.get("about"): l = QLabel(a["about"]); l.setWordWrap(True); vv.addWidget(l)
        link_row([(t("Website"), "globe", a.get("website_url")), ("Instagram", "instagram", a.get("instagram_url")), ("Facebook", "facebook", a.get("facebook_url"))], vv)
        if a.get("order_url"):
            ob = ibtn(a.get("order_text") or t("Order a custom website"), "cart", "#ffffff", "cta", 18); ob.setMinimumHeight(42); ob.clicked.connect(lambda _, url=a["order_url"]: QDesktopServices.openUrl(QUrl(url))); vv.addWidget(ob)
        cards.append(cc)
        cd, vd = card(t("About the developer")); who = " · ".join(x for x in (dev.get("name"), dev.get("title")) if x)
        if who: l = QLabel(f"<b>{who}</b>"); l.setTextFormat(Qt.TextFormat.RichText); vd.addWidget(l)
        if dev.get("bio"): l = QLabel(dev["bio"]); l.setWordWrap(True); vd.addWidget(l)
        link_row([(t("Developer portfolio"), "user", dev.get("portfolio_url"))], vd); cards.append(cd)
        cl, vl = card(t("Legal")); cp = QLabel(a.get("copyright", "")); cp.setWordWrap(True); vl.addWidget(cp)
        link_row([(l.get("title", ""), "link", l.get("url", "")) for l in a.get("links", [])], vl)
        lb = ibtn(t("Open-source licences"), "shield"); lb.clicked.connect(s._licences); vl.addWidget(lb); cards.append(cl)
        return page(t("About"), None, *cards)
    def _licences(s):
        d = QDialog(s); d.setWindowTitle(t("Open-source licences")); d.resize(580, 380); d.setStyleSheet(CSS); v = QVBoxLayout(d); tx = QTextEdit(); tx.setReadOnly(True); tx.setPlainText(t("LICENCES_TEXT")); v.addWidget(tx); d.exec()

    # ----- actions -----
    def _capture(s, key): s.cap_key = key; s.hk[key].setText(t("Press keys…")); s.app.begin_capture(key)
    def captured(s, key, chord):
        if chord and chord != "esc": s.cfg[key] = chord; s.changed.emit()
        s.hk[key].setText(nice(s.cfg[key]))
    def _test(s):
        s.mt.setEnabled(False); s.mres.setText(t("Speak now…")); s.lvl.setValue(0); dev = pick(s.cfg.get("mic", ""), s.cfg.get("prefer_headset", True))
        def run():
            try: s.mic_result.emit("%.4f" % test_mic(dev))
            except Exception as e: s.mic_result.emit("ERR " + str(e)[:120])
        threading.Thread(target=run, daemon=True).start()
    def _mic_done(s, r):
        s.mt.setEnabled(True)
        if r.startswith("ERR"): s.mres.setText(dot(BAD, t("Could not open the microphone:") + " " + r[4:] + "<br>" + t("Check Windows > Privacy > Microphone."))); return
        pk = float(r); s.lvl.setValue(int(min(1.0, pk * 4) * 100))
        if pk < 0.005: s.mres.setText(dot(BAD, t("This microphone is SILENT. Fix it in Windows > Sound > Input (right device, volume 100, not muted, driver installed), or choose another device above.")))
        elif pk < 0.03: s.mres.setText(dot(WARN, t("Very quiet. Raise the microphone volume in Windows or speak closer.")))
        else: s.mres.setText(dot(GOOD, t("The microphone works.")))
    def _auto(s, on):
        try: s.app.set_autostart(on)
        except Exception as e: s.mres.setText(dot(BAD, str(e))); return
        s._set("autostart", on)
    def _pk(s):
        ok = nllb_path() is not None; s.pk.setText(t("Offline translation pack:") + " " + (dot(GOOD, t("installed")) if ok else dot(MUTE, t("not installed (online translation only)")))); s.pb.setEnabled(not ok)
    def _pack(s): s.pb.setEnabled(False); s.bar.setVisible(True); s.bar.setValue(0); s.app.download_pack(s.pack_progress)
    def _pack_prog(s, pct, msg):
        s.bar.setValue(max(0, pct))
        if pct >= 100 or pct < 0: s.bar.setVisible(False); s._pk(); s.pk.setText(s.pk.text() + ("" if pct >= 100 else "   " + dot(BAD, msg)))
    def _status(s):
        for k, (lab, btn) in s.mrow.items():
            txt, can, kind = s.app.model_status(k); lab.setText(dot({"ok": GOOD, "busy": "#1f6fd1", "err": BAD, "off": MUTE}[kind], txt)); btn.setEnabled(can)
        s.lg.setCurrentIndex(max(0, s.lg.findData(s.cfg["lang"]))); h = s.app.hook
        s.st.setText(dot(GOOD, t("Keyboard hook: running")) if h.ok else dot(BAD, t("Keyboard hook:") + " " + (h.err or t("not running"))))
        s.st.setText(s.st.text() + "<br>" + (dot(WARN, t("The focused app runs as administrator: start this app as administrator to type into it.")) if s.app.elevated_issue() else dot(GOOD, t("Window access: normal"))))
    def closeEvent(s, e): s.app.save(); e.accept()

class PermissionDialog(QWidget):
    done = pyqtSignal(); tested = pyqtSignal(float)
    def __init__(s, app):
        super().__init__(); s.app = app; s.setWindowTitle(f"{BRAND} — {t('Allow microphone')}"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(480, 320)
        v = QVBoxLayout(s); v.setContentsMargins(24, 22, 24, 22); v.setSpacing(12); tl = QLabel(f"<h2>{t('Welcome to')} {BRAND}</h2>{t('PERM_TEXT')}"); tl.setWordWrap(True); tl.setTextFormat(Qt.TextFormat.RichText); v.addWidget(tl)
        s.res = QLabel(""); s.res.setWordWrap(True); s.res.setTextFormat(Qt.TextFormat.RichText); b = ibtn(t("Test microphone (speak for 2 seconds)"), "mic"); b.clicked.connect(s._test); o = ibtn(t("Open Windows microphone privacy settings"), "link"); o.clicked.connect(app.open_mic_settings)
        c = ibtn(t("Continue"), "check", "#ffffff", "primary"); c.clicked.connect(lambda: (s.close(), s.done.emit())); [v.addWidget(w) for w in (b, s.res, o)]; v.addStretch(1); v.addWidget(c)
        s._b = b; s.tested.connect(s._show)
    def _test(s):
        s._b.setEnabled(False); s.res.setText(t("Speak now…")); dev = pick(s.app.cfg.get("mic", ""), s.app.cfg.get("prefer_headset", True))
        def run():
            try: r = test_mic(dev)
            except Exception: r = -1.0
            s.tested.emit(r)
        threading.Thread(target=run, daemon=True).start()
    def _show(s, r):
        s._b.setEnabled(True)
        s.res.setText(dot(BAD, t("Could not open the microphone. Allow it in Windows settings.")) if r < 0 else (dot(BAD, t("Silent. Check Windows > Sound > Input.")) if r < 0.005 else dot(GOOD, t("The microphone works."))))
