import json, os, threading
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices, QPixmap
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox, QSlider, QScrollArea, QProgressBar,
                             QFrame, QStackedWidget, QButtonGroup, QDialog, QTextEdit)
from .theme import app_icon, logo_pixmap, asset
from .. import VERSION, BRAND
from ..keyboard import nice
from ..audio import input_devices, test_mic, pick, refresh as refresh_audio
from ..translate import nllb_path

CSS = """QWidget{font-family:'Segoe UI','Nirmala UI',sans-serif;font-size:13px;color:#123d1e;background:#f4f7ec}
QPushButton{background:#d9eec3;border:2px solid #123d1e;padding:6px 14px;font-weight:bold}QPushButton:hover{background:#c5e3a8}QPushButton:disabled{color:#8aa08a;border-color:#8aa08a;background:#eef2e4}
QComboBox{background:#fff;border:1px solid #123d1e;padding:4px 8px;min-height:20px}QComboBox QAbstractItemView{background:#fff;selection-background-color:#123d1e;selection-color:#fff}
QProgressBar{border:1px solid #123d1e;background:#fff;text-align:center;height:14px}QProgressBar::chunk{background:#123d1e}
QCheckBox{spacing:8px;background:transparent}QLabel{background:transparent}QScrollArea{border:none}
QSlider::groove:horizontal{height:6px;background:#c8d3b6}QSlider::handle:horizontal{background:#123d1e;width:16px;margin:-6px 0}QSlider::sub-page:horizontal{background:#123d1e}
QTextEdit{background:#fff;border:1px solid #123d1e}
QPushButton#cta{background:#d6202f;color:#fff;border:2px solid #7a0a1c;font-size:14px}QPushButton#cta:hover{background:#b9172a}"""
SIDE = ("QFrame#side{background:#123d1e}QFrame#side QLabel{color:#f3e8cb;background:transparent}"
        "QPushButton#nav{background:transparent;color:#e6efd9;border:none;text-align:left;padding:11px 16px;font-size:14px;font-weight:normal}"
        "QPushButton#nav:hover{background:#1d5230}QPushButton#nav:checked{background:#d9eec3;color:#123d1e;font-weight:bold}")
LICENCES = """জুলাই 36 uses these open-source components:
 • OpenAI Whisper models (MIT) and faster-whisper (MIT)
 • CTranslate2 (MIT), SentencePiece (Apache-2.0), Tokenizers (Apache-2.0), NumPy (BSD-3), sounddevice (MIT), pyperclip (BSD)
 • PyQt6 (GPL v3 / Riverbank commercial licence)
 • Offline translation pack: NLLB-200 by Meta (CC-BY-NC 4.0, non-commercial)
 • The Bangla speech model is a community fine-tune of Whisper; see its Hugging Face page for its licence.
Please review these licences before any commercial distribution."""

def load_about():
    d = {"company": "Possify 360", "copyright": "© 2026 Possify 360. All rights reserved.", "links": []}
    for base in (asset("about.json"),):
        try:
            with open(base, encoding="utf-8") as f: d.update(json.load(f))
        except Exception: pass
    return d

def card(title=None, sub=None):
    f = QFrame(); f.setStyleSheet("QFrame#card{background:#ffffff;border:1px solid #c8d3b6}"); f.setObjectName("card"); v = QVBoxLayout(f); v.setContentsMargins(16, 14, 16, 14); v.setSpacing(9)
    if title:
        t = QLabel(title); t.setStyleSheet("font-size:14px;font-weight:bold;background:transparent"); v.addWidget(t)
    if sub:
        l = QLabel(sub); l.setWordWrap(True); l.setStyleSheet("color:#4a6650;background:transparent"); v.addWidget(l)
    return f, v

def row(label, w, hint=None):
    box = QWidget(); box.setStyleSheet("background:transparent"); h = QHBoxLayout(box); h.setContentsMargins(0, 0, 0, 0)
    l = QLabel(label); l.setMinimumWidth(180); h.addWidget(l); h.addWidget(w, 1); return box

def page(title, sub, *cards):
    sc = QScrollArea(); sc.setWidgetResizable(True); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(26, 22, 26, 22); v.setSpacing(14)
    t = QLabel(title); t.setStyleSheet("font-size:22px;font-weight:bold"); v.addWidget(t)
    if sub: l = QLabel(sub); l.setWordWrap(True); l.setStyleSheet("color:#4a6650;font-size:13px"); v.addWidget(l)
    for c in cards: v.addWidget(c)
    v.addStretch(1); sc.setWidget(w); return sc

class SettingsWindow(QWidget):
    changed = pyqtSignal(); mic_result = pyqtSignal(str); pack_progress = pyqtSignal(int, str)
    def __init__(s, cfg, app):
        super().__init__(); s.cfg, s.app = cfg, app; s.setWindowTitle("জুলাই 36 — Settings"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(900, 640); s.setMinimumSize(780, 520)
        root = QHBoxLayout(s); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        # ----- sidebar -----
        side = QFrame(); side.setObjectName("side"); side.setFixedWidth(210); side.setStyleSheet(SIDE); sv = QVBoxLayout(side); sv.setContentsMargins(0, 0, 0, 0); sv.setSpacing(0)
        top = QWidget(); top.setStyleSheet("background:transparent"); th = QHBoxLayout(top); th.setContentsMargins(16, 18, 12, 14); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]
        lg.setPixmap(pm.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); th.addWidget(lg)
        nm = QLabel("<b style='font-size:18px'>জুলাই 36</b><br><span style='font-size:11px'>Settings</span>"); th.addWidget(nm, 1); sv.addWidget(top)
        s.stack = QStackedWidget(); s.grp = QButtonGroup(s); s.grp.setExclusive(True)
        pages = [("General · সাধারণ", s._general()), ("Hotkeys · হটকি", s._hotkeys()), ("Microphone · মাইক", s._mic()), ("Voice models · মডেল", s._models()),
                 ("Translation · অনুবাদ", s._translation()), ("Unicode typing · টাইপিং", s._typing()), ("About · পরিচিতি", s._about())]
        for i, (name, pg) in enumerate(pages):
            b = QPushButton(name); b.setObjectName("nav"); b.setCheckable(True); b.setCursor(Qt.CursorShape.PointingHandCursor); s.grp.addButton(b, i); sv.addWidget(b); s.stack.addWidget(pg)
        s.grp.idClicked.connect(s._go); sv.addStretch(1)
        site = load_about().get("website_url") or "https://possify360.com/"
        ft = QLabel(f"v{VERSION} · <a href='{site}' style='color:#d9eec3'>Possify 360</a>"); ft.setTextFormat(Qt.TextFormat.RichText); ft.setOpenExternalLinks(True)
        ft.setStyleSheet("color:#9fb99f;font-size:11px;padding:12px 16px;background:transparent"); sv.addWidget(ft)
        root.addWidget(side); root.addWidget(s.stack, 1); s.grp.button(0).setChecked(True)
        s.mic_result.connect(s._mic_done); s.pack_progress.connect(s._pack_prog)
        s.t = QTimer(s); s.t.timeout.connect(s._status); s.t.start(1000); s._status()
    def _go(s, i):
        s.stack.setCurrentIndex(i)
        if i == 2: s._fill_mics()
    def _set(s, k, val): s.cfg[k] = val; s.changed.emit()

    # ----- pages -----
    def _general(s):
        c, v = card("Language & behaviour"); s.lg = QComboBox(); s.lg.addItem("Unicode (বাংলা)", "uni"); s.lg.addItem("English", "en"); s.lg.setCurrentIndex(s.lg.findData(s.cfg["lang"]))
        s.lg.activated.connect(lambda: s.app.set_lang(s.lg.currentData())); v.addWidget(row("Typing & voice language", s.lg))
        s.au = QCheckBox("Start জুলাই 36 when Windows starts"); s.au.setChecked(s.cfg.get("autostart", False)); s.au.toggled.connect(s._auto); v.addWidget(s.au)
        s.ap = QCheckBox("Add punctuation and a capital letter automatically"); s.ap.setChecked(s.cfg.get("auto_punct", True)); s.ap.toggled.connect(lambda x: s._set("auto_punct", x)); v.addWidget(s.ap)
        s.sp = QCheckBox("Show the start-up splash screen"); s.sp.setChecked(s.cfg.get("splash", True)); s.sp.toggled.connect(lambda x: s._set("splash", x)); v.addWidget(s.sp)
        c2, v2 = card("Toolbar", "Drag the toolbar from anywhere to move it. Click the logo to hide it, click the arrow to show it again.")
        s.sz = QSlider(Qt.Orientation.Horizontal); s.sz.setRange(50, 150); s.sz.setValue(s.cfg.get("ui_scale", 78)); s.szl = QLabel(f"{s.sz.value()} %"); s.szl.setFixedWidth(50)
        s.sz.valueChanged.connect(lambda x: s.szl.setText(f"{x} %")); s.sz.sliderReleased.connect(lambda: s._set("ui_scale", s.sz.value()))
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(s.sz, 1); h.addWidget(s.szl); v2.addWidget(row("Size", w))
        rp = QPushButton("Reset toolbar position"); rp.clicked.connect(lambda: s.app.reset_pos()); v2.addWidget(rp)
        c3, v3 = card("Updates", f"You have version {VERSION}. জুলাই 36 looks for a new version on GitHub (at most every 6 hours) and always asks before installing.")
        s.ua = QCheckBox("Check for updates automatically"); s.ua.setChecked(s.cfg.get("auto_update", True)); s.ua.toggled.connect(lambda x: s._set("auto_update", x)); v3.addWidget(s.ua)
        ub = QPushButton("Check for updates now"); ub.clicked.connect(lambda: s.app.check_updates(True)); v3.addWidget(ub)
        return page("General", "The basics.", c, c2, c3)
    def _hotkeys(s):
        c, v = card("Keyboard shortcuts", "Click a button, then press the keys you want (for example Alt, F8 or Ctrl+Shift+L). Esc cancels."); s.hk = {}
        for key, label in (("ptt", "Push-to-talk (hold, speak, release)"), ("hk_lang", "Switch language"), ("hk_translate", "Translate selected text")):
            b = QPushButton(nice(s.cfg[key])); b.setMinimumHeight(34); b.clicked.connect(lambda _, k=key: s._capture(k)); s.hk[key] = b; v.addWidget(row(label, b))
        return page("Hotkeys", "Everything can be changed.", c)
    def _mic(s):
        c, v = card("Input device", "Automatic = a connected headset or Bluetooth headphones are used at once; when you remove them জুলাই 36 goes back to the Windows default microphone.")
        s.mic = QComboBox(); s.mic.activated.connect(lambda: s._set("mic", s.mic.currentData())); v.addWidget(row("Microphone", s.mic)); s._fill_mics()
        s.ph = QCheckBox("Prefer a headset / headphones microphone when one is connected"); s.ph.setChecked(s.cfg.get("prefer_headset", True)); s.ph.toggled.connect(lambda x: s._set("prefer_headset", x)); v.addWidget(s.ph)
        c2, v2 = card("Test"); s.mt = QPushButton("Test microphone (speak for 2 seconds)"); s.mt.clicked.connect(s._test); s.lvl = QProgressBar(); s.lvl.setRange(0, 100); s.lvl.setTextVisible(False)
        s.mres = QLabel(""); s.mres.setWordWrap(True); [v2.addWidget(x) for x in (s.mt, s.lvl, s.mres)]
        c3, v3 = card("Permissions & status"); s.st = QLabel(); s.st.setWordWrap(True); s.st.setTextFormat(Qt.TextFormat.RichText); v3.addWidget(s.st)
        ob = QPushButton("Open Windows microphone privacy settings"); ob.clicked.connect(s.app.open_mic_settings); v3.addWidget(ob)
        return page("Microphone", "Choose how জুলাই 36 listens.", c, c2, c3)
    def _fill_mics(s):
        refresh_audio(); s.mic.clear(); s.mic.addItem("Automatic (headset if connected, else Windows default)", "")
        for _, n in input_devices(): s.mic.addItem(n, n)
        s.mic.setCurrentIndex(max(0, s.mic.findData(s.cfg.get("mic", ""))))
    def _models(s):
        c, v = card("Voice models", "Models download in the background. Until one is ready you can already type Unicode Bangla and translate selected text; voice starts the moment the download finishes.")
        s.au_dl = QCheckBox("Download the model of the selected language automatically"); s.au_dl.setChecked(s.cfg.get("auto_download", True)); s.au_dl.toggled.connect(lambda x: s._set("auto_download", x)); v.addWidget(s.au_dl)
        s.mrow = {}
        for key, label in (("bn", "Bangla (~1.5 GB)"), ("small", "English small (~0.5 GB, faster)"), ("medium", "English medium (~1.5 GB, more accurate)")):
            lab, btn = QLabel(), QPushButton("Download"); btn.clicked.connect(lambda _, k=key: s.app.ensure_model(k, manual=True)); s.mrow[key] = (lab, btn)
            w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(lab, 1); h.addWidget(btn); v.addWidget(row(label, w))
        c2, v2 = card("Options"); s.ms = QComboBox(); s.ms.addItem("Small (faster)", "small"); s.ms.addItem("Medium (more accurate)", "medium"); s.ms.setCurrentIndex(s.ms.findData(s.cfg.get("model_en", "small")))
        s.ms.activated.connect(lambda: (s._set("model_en", s.ms.currentData()), s.app.on_model_choice())); v2.addWidget(row("English model to use", s.ms))
        s.dv = QComboBox(); [s.dv.addItem(t, k) for t, k in (("Automatic (GPU if available)", "auto"), ("CPU only", "cpu"), ("GPU (CUDA)", "cuda"))]; s.dv.setCurrentIndex(s.dv.findData(s.cfg.get("device", "auto")))
        s.dv.activated.connect(lambda: s._set("device", s.dv.currentData())); v2.addWidget(row("Run on (after restart)", s.dv))
        return page("Voice models", "Speech recognition runs on this computer.", c, c2)
    def _translation(s):
        c, v = card("Translation engine"); s.on = QCheckBox("Use online translation when the internet works"); s.on.setChecked(s.cfg.get("tr_online", True)); s.on.toggled.connect(lambda x: s._set("tr_online", x)); v.addWidget(s.on)
        s.pk = QLabel(); s.pb = QPushButton("Download offline pack (~2.5 GB, non-commercial licence)"); s.pb.clicked.connect(s._pack); s.bar = QProgressBar(); s.bar.setVisible(False)
        [v.addWidget(x) for x in (s.pk, s.pb, s.bar)]; s._pk()
        return page("Translation", "Online first; the offline pack works without internet. Pick the languages with the Translate button on the toolbar.", c)
    def _typing(s):
        c, v = card("Unicode Bangla keyboard", "Type with your physical keyboard; Bangla appears in every app.")
        s.ko = QComboBox(); s.ko.addItem("Bijoy-style: type ি ে ৈ BEFORE the consonant", "visual"); s.ko.addItem("Unicode order: type ি ে ৈ AFTER the consonant", "unicode"); s.ko.setCurrentIndex(s.ko.findData(s.cfg.get("kar_order", "visual")))
        s.ko.activated.connect(lambda: s._set("kar_order", s.ko.currentData())); v.addWidget(row("Kar typing order", s.ko))
        cb = QPushButton("Show the Bangla keyboard chart (what each key types)"); cb.clicked.connect(s.app.open_chart); eb = QPushButton("Edit key layout file (advanced: change single keys)"); eb.clicked.connect(s.app.edit_layout)
        v.addWidget(cb); v.addWidget(eb)
        return page("Unicode typing", "Kar signs, hasanta (্), conjuncts and reph all work in both orders.", c)
    def _about(s):
        a = load_about(); dev = a.get("developer", {}) or {}; cards = []
        c, v = card(); top = QWidget(); h = QHBoxLayout(top); h.setContentsMargins(0, 0, 0, 0); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]
        lg.setPixmap(pm.scaled(92, 92, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); h.addWidget(lg)
        t = QLabel(f"<span style='font-size:26px;font-weight:bold'>{BRAND}</span><br>Offline voice typing &amp; Unicode Bangla keyboard<br><span style='color:#4a6650'>Version {VERSION} · by {a.get('company', '')}</span>")
        t.setTextFormat(Qt.TextFormat.RichText); h.addWidget(t, 1); v.addWidget(top); cards.append(c)
        def link_row(items, parent_layout):
            w = QWidget(); hh = QHBoxLayout(w); hh.setContentsMargins(0, 0, 0, 0)
            for n, u in items:
                if n and u: b = QPushButton(n); b.setCursor(Qt.CursorShape.PointingHandCursor); b.clicked.connect(lambda _, url=u: QDesktopServices.openUrl(QUrl(url))); hh.addWidget(b)
            hh.addStretch(1); parent_layout.addWidget(w)
        cc, vv = card(f"About {a.get('company', '')}")
        if a.get("about"): l = QLabel(a["about"]); l.setWordWrap(True); vv.addWidget(l)
        link_row([("🌐  Website", a.get("website_url")), ("Instagram", a.get("instagram_url")), ("Facebook", a.get("facebook_url"))], vv)
        if a.get("order_url"):
            ob = QPushButton("🛒  " + (a.get("order_text") or "Order a custom website")); ob.setObjectName("cta"); ob.setCursor(Qt.CursorShape.PointingHandCursor); ob.setMinimumHeight(40)
            ob.clicked.connect(lambda _, url=a["order_url"]: QDesktopServices.openUrl(QUrl(url))); vv.addWidget(ob)
        cards.append(cc)
        cd, vd = card("About the developer")
        who = " · ".join(x for x in (dev.get("name"), dev.get("title")) if x)
        if who: l = QLabel(f"<b>{who}</b>"); l.setTextFormat(Qt.TextFormat.RichText); vd.addWidget(l)
        if dev.get("bio"): l = QLabel(dev["bio"]); l.setWordWrap(True); vd.addWidget(l)
        link_row([("👤  Developer portfolio", dev.get("portfolio_url"))], vd); cards.append(cd)
        more = [(l.get("title", ""), l.get("url", "")) for l in a.get("links", [])]
        cl, vl = card("Legal"); cp = QLabel(a.get("copyright", "")); cp.setWordWrap(True); vl.addWidget(cp); link_row(more, vl)
        lb = QPushButton("Open-source licences"); lb.clicked.connect(s._licences); vl.addWidget(lb); cards.append(cl)
        return page("About", None, *cards)
    def _licences(s):
        d = QDialog(s); d.setWindowTitle("Open-source licences"); d.resize(560, 360); d.setStyleSheet(CSS); v = QVBoxLayout(d); t = QTextEdit(); t.setReadOnly(True); t.setPlainText(LICENCES); v.addWidget(t)

    # ----- actions -----
    def _capture(s, key): s.cap_key = key; s.hk[key].setText("Press keys…"); s.app.begin_capture(key)
    def captured(s, key, chord):
        if chord and chord != "esc": s.cfg[key] = chord; s.changed.emit()
        s.hk[key].setText(nice(s.cfg[key]))
    def _test(s):
        s.mt.setEnabled(False); s.mres.setText("Speak now…"); s.lvl.setValue(0); dev = pick(s.cfg.get("mic", ""), s.cfg.get("prefer_headset", True))
        def run():
            try: s.mic_result.emit("%.4f" % test_mic(dev))
            except Exception as e: s.mic_result.emit("ERR " + str(e)[:120])
        threading.Thread(target=run, daemon=True).start()
    def _mic_done(s, r):
        s.mt.setEnabled(True)
        if r.startswith("ERR"): s.mres.setText("❌ Could not open the microphone: " + r[4:] + "\nCheck Windows ▸ Privacy ▸ Microphone."); return
        pk = float(r); s.lvl.setValue(int(min(1.0, pk * 4) * 100))
        if pk < 0.005: s.mres.setText(f"❌ Level {pk:.4f}: this microphone is SILENT. Fix it in Windows ▸ Sound ▸ Input (right device, volume 100, not muted, driver installed), or choose another device above.")
        elif pk < 0.03: s.mres.setText(f"⚠ Level {pk:.3f}: very quiet. Raise the microphone volume in Windows or speak closer.")
        else: s.mres.setText(f"✅ Level {pk:.2f}: the microphone works.")
    def _auto(s, on):
        try: s.app.set_autostart(on)
        except Exception as e: s.mres.setText("Could not change autostart: " + str(e)); return
        s._set("autostart", on)
    def _pk(s):
        ok = nllb_path() is not None; s.pk.setText("Offline translation pack: " + ("✅ installed" if ok else "not installed (online translation only)")); s.pb.setEnabled(not ok)
    def _pack(s): s.pb.setEnabled(False); s.bar.setVisible(True); s.bar.setValue(0); s.app.download_pack(s.pack_progress)
    def _pack_prog(s, pct, msg):
        s.bar.setValue(max(0, pct))
        if pct >= 100 or pct < 0: s.bar.setVisible(False); s._pk(); s.pk.setText(s.pk.text() + ("" if pct >= 100 else "   ❌ " + msg))
    def _status(s):
        for k, (lab, btn) in s.mrow.items():
            txt, can = s.app.model_status(k); lab.setText(txt); btn.setEnabled(can)
        s.lg.setCurrentIndex(max(0, s.lg.findData(s.cfg["lang"]))); h = s.app.hook
        s.st.setText(f"Keyboard hook: {'✅ running' if h.ok else '❌ ' + (h.err or 'not running')}<br>Window access: {'✅ normal' if not s.app.elevated_issue() else '⚠ the focused app runs as administrator — start জুলাই 36 as administrator to type into it'}")
    def closeEvent(s, e): s.app.save(); e.accept()

class PermissionDialog(QWidget):
    done = pyqtSignal(); tested = pyqtSignal(float)
    def __init__(s, app):
        super().__init__(); s.app = app; s.setWindowTitle("জুলাই 36 — Allow microphone"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(460, 300)
        v = QVBoxLayout(s); t = QLabel("<h2>Welcome to জুলাই 36</h2>জুলাই 36 needs your <b>microphone</b> to type what you say, and a <b>keyboard hook</b> to type Unicode Bangla in any app. Nothing is sent anywhere: speech recognition runs on this computer."); t.setWordWrap(True); t.setTextFormat(Qt.TextFormat.RichText); v.addWidget(t)
        s.res = QLabel(""); s.res.setWordWrap(True); b = QPushButton("Test microphone (speak for 2 seconds)"); b.clicked.connect(s._test); o = QPushButton("Open Windows microphone settings"); o.clicked.connect(app.open_mic_settings)
        c = QPushButton("Continue"); c.clicked.connect(lambda: (s.close(), s.done.emit())); [v.addWidget(w) for w in (b, s.res, o)]; v.addStretch(1); v.addWidget(c)
        s._b = b; s.tested.connect(s._show)
    def _test(s):
        s._b.setEnabled(False); s.res.setText("Speak now…"); dev = pick(s.app.cfg.get("mic", ""), s.app.cfg.get("prefer_headset", True))
        def run():
            try: r = test_mic(dev)
            except Exception: r = -1.0
            s.tested.emit(r)
        threading.Thread(target=run, daemon=True).start()
    def _show(s, r):
        s._b.setEnabled(True)
        s.res.setText("❌ Could not open the microphone. Allow it in Windows settings." if r < 0 else ("❌ Silent. Check Windows ▸ Sound ▸ Input." if r < 0.005 else "✅ Microphone works."))
