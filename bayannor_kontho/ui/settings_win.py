import json, os, threading
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QUrl, QSize
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox, QSlider, QScrollArea, QProgressBar,
                             QFrame, QGridLayout, QStackedWidget, QButtonGroup, QDialog, QTextEdit, QLineEdit)
from .theme import app_icon, logo_pixmap, asset, wordmark_html, brand_fam, brand_name, font, shadow, ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX, INK_HEX, MUTED_HEX, LINE_HEX, RED_HEX
from . import icons, style
from .widgets import Switch
from .. import VERSION, BRAND, i18n, features, cloud, admin
from ..i18n import t as tr
from ..keyboard import nice
from ..audio import input_devices, test_mic, pick, refresh as refresh_audio
from ..translate import nllb_path

OK, BAD, WARN = "#0b7a35", "#d6202f", "#b86e00"
TINTS = (("#0b7a35", "#e3f4ea", "#f2faf5"), ("#2563eb", "#e4edfd", "#f3f7ff"), ("#7c3aed", "#eee6fd", "#f8f4ff"), ("#d97706", "#fdefd9", "#fffaf1"))      # one colour per About tile
CSS = style.controls(13) + f"""
QWidget#root{{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #f4f8f5,stop:1 #e9f1ec)}}
QFrame#side{{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffffff,stop:1 #f1f7f3);border-right:1px solid {LINE_HEX}}}
QPushButton#nav{{background:transparent;border:none;border-radius:10px;text-align:left;padding:10px 14px;font-size:13.5px;color:#33463a}}
QPushButton#nav:hover{{background:#eaf3ed}}
QPushButton#nav:checked{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #d7eddf,stop:1 #eef7f1);color:{ACCENT_D_HEX};font-weight:700;border-left:4px solid {ACCENT_HEX}}}
QLabel#grp{{color:#8a9a8f;font-size:10.5px;font-weight:700;letter-spacing:1.5px;padding:12px 14px 4px}}
QFrame#card{{background:#ffffff;border:1px solid #d5e0d8;border-top:3px solid {ACCENT_HEX};border-radius:16px}}
QFrame#tile{{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #e2f3e8,stop:1 #c9e8d6);border:none;border-radius:11px}}
QFrame#feat{{background:#ffffff;border:1px solid {LINE_HEX};border-radius:16px}}
QFrame#feat:hover{{background:#f4faf6;border:1px solid {ACCENT_HEX}}}
QLabel#big{{font-size:18px}} QLabel#h1{{font-size:28px;font-weight:800;color:#0b3a1f}} QLabel#sub{{color:{MUTED_HEX}}} QLabel#h2{{font-size:15px;font-weight:700}}
"""
LICENCES = f"""{BRAND} uses these open-source components:
 - OpenAI Whisper models (MIT) and faster-whisper (MIT)
 - CTranslate2 (MIT), SentencePiece (Apache-2.0), Tokenizers (Apache-2.0), NumPy (BSD-3), sounddevice (MIT), pyperclip (BSD)
 - PyQt6 (GPL v3 / Riverbank commercial licence)
 - Lucide icons (ISC licence)
 - Offline translation pack: NLLB-200 by Meta (CC-BY-NC 4.0, non-commercial)
 - The Bangla speech model is a community fine-tune of Whisper; see its Hugging Face page for its licence.
Please review these licences before any commercial distribution."""

def st(kind, text):
    """Status line with a small coloured icon (no emoji)."""
    name, col = {"ok": ("circle-check", OK), "bad": ("circle-x", BAD), "warn": ("triangle-alert", WARN), "info": ("info", MUTED_HEX)}[kind]
    return f"{icons.tag(name, col, 16)}&nbsp; {tr(text)}"

def load_about():
    d = {"company": "Possify 360", "copyright": "© 2026 Possify 360. All rights reserved.", "links": []}
    try:
        with open(asset("about.json"), encoding="utf-8") as f: d.update(json.load(f))
    except Exception: pass
    return d

def card(title=None, sub=None, icon=None):
    f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f); v.setContentsMargins(22, 18, 22, 16); v.setSpacing(8)
    if title:
        h = QHBoxLayout(); h.setSpacing(12)
        if icon:
            tl = QFrame(); tl.setObjectName("tile"); tl.setFixedSize(36, 36); tv = QVBoxLayout(tl); tv.setContentsMargins(0, 0, 0, 0); il = QLabel(); il.setPixmap(icons.pixmap(icon, ACCENT_D_HEX, 20, 2.0)); il.setAlignment(Qt.AlignmentFlag.AlignCenter); tv.addWidget(il); h.addWidget(tl, 0, Qt.AlignmentFlag.AlignTop)
        col = QVBoxLayout(); col.setSpacing(2); t = QLabel(title); t.setObjectName("h2"); col.addWidget(t)
        if sub: l = QLabel(sub); l.setWordWrap(True); l.setObjectName("sub"); col.addWidget(l)
        h.addLayout(col, 1); v.addLayout(h); v.addSpacing(4)
    elif sub:
        l = QLabel(sub); l.setWordWrap(True); l.setObjectName("sub"); v.addWidget(l)
    return f, v

def row(label, w):
    box = QWidget(); h = QHBoxLayout(box); h.setContentsMargins(0, 0, 0, 0); l = QLabel(label); l.setMinimumWidth(210); h.addWidget(l); h.addWidget(w, 1); return box

def btn(text, icon=None, name=None, color=INK_HEX):
    b = QPushButton(text); b.setCursor(Qt.CursorShape.PointingHandCursor)
    if icon: b.setIcon(icons.icon(icon, color, 18)); b.setIconSize(QSize(18, 18))
    if name: b.setObjectName(name)
    return b

def page(title, sub, *cards):
    sc = QScrollArea(); sc.setWidgetResizable(True); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    w = QWidget(); w.setObjectName("page"); w.setStyleSheet("QWidget#page{background:transparent}"); v = QVBoxLayout(w); v.setContentsMargins(34, 28, 34, 28); v.setSpacing(16)
    t = QLabel(title); t.setObjectName("h1"); v.addWidget(t)
    if sub: l = QLabel(sub); l.setWordWrap(True); l.setObjectName("sub"); v.addWidget(l)
    for c in cards: v.addWidget(c)
    v.addStretch(1); sc.setWidget(w); return sc

def merge(a, b, title):
    """Put every card of page b under page a (one button in the side bar instead of two) and give the joined page its new title."""
    la, lb = a.widget().layout(), b.widget().layout()
    ws = [lb.itemAt(i).widget() for i in range(lb.count())]
    for w in ws:
        if w is not None and w.objectName() != "h1": lb.removeWidget(w); la.insertWidget(la.count() - 1, w)
    la.itemAt(0).widget().setText(title); b.deleteLater(); return a

def secs(values, cur, never=False):
    """Drop-down of seconds (a spin box looks poor in this flat style). 0 = Never."""
    c = QComboBox(); vals = ([0] if never else []) + list(values)
    if cur not in vals: vals.append(cur); vals.sort()
    for v in vals: c.addItem("Never" if v == 0 else f"{v} seconds", v)
    c.setCurrentIndex(c.findData(cur)); c.setMaximumWidth(220); return c

class FlowRow(QWidget):
    """Buttons that wrap onto a second line when the window is narrow."""
    def __init__(s, host):
        s.host = host; s.lay = QGridLayout(host); s.lay.setContentsMargins(0, 0, 0, 0); s.lay.setSpacing(8); s.n = 0
    def add(s, w): s.lay.addWidget(w, s.n // 4, s.n % 4); s.n += 1; s.lay.setColumnStretch(3, 1)

class Hero(QFrame):
    """About page header: deep-green board with soft colour glows, the logo, the wordmark, chips, and a small living orb with a ring of voice bars."""
    def __init__(s, about):
        import time as _t
        super().__init__(); s.setObjectName("hero"); s.setFixedHeight(236); s.logo = logo_pixmap() or app_icon()[1]; s.about = about
        from PyQt6.QtCore import QTimer; s.t0 = _t.time(); s.tm = QTimer(s); s.tm.timeout.connect(s.update)
    def showEvent(s, e): s.tm.start(50); super().showEvent(e)                                         # it only moves while you look at it
    def hideEvent(s, e): s.tm.stop(); super().hideEvent(e)
    def paintEvent(s, e):
        import math, time as _t
        from PyQt6.QtGui import QPainter, QLinearGradient, QRadialGradient, QColor, QPainterPath, QFontMetricsF, QPen
        from PyQt6.QtCore import QRectF, QPointF
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform); W, H = s.width(), s.height(); t = _t.time() - s.t0
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, W, H), 20, 20); p.setClipPath(path)
        g = QLinearGradient(0, 0, W, H); g.setColorAt(0, QColor("#04281a")); g.setColorAt(0.55, QColor("#0b5f37")); g.setColorAt(1, QColor("#16905a")); p.fillRect(s.rect(), g)
        p.setPen(Qt.PenStyle.NoPen)
        for fx, fy, r, (cr, cg, cb, ca) in ((.80, .15, 190, (0, 170, 255, 80)), (.97, .95, 210, (150, 80, 255, 70)), (.60, 1.0, 170, (255, 70, 170, 50)), (.05, .0, 160, (60, 230, 200, 40))):
            rg = QRadialGradient(W * fx, H * fy, r); rg.setColorAt(0, QColor(cr, cg, cb, ca)); rg.setColorAt(1, QColor(cr, cg, cb, 0)); p.setBrush(rg); p.drawEllipse(QPointF(W * fx, H * fy), r, r)
        cx, cy, R = W - 118, H / 2 - 2, 50.0                                                       # the little orb, like the one that listens to you
        for i in range(60):
            a = i / 60 * math.tau - math.pi / 2; lv = 0.35 + 0.65 * abs(math.sin(t * 2.0 + i * 0.5) * math.cos(t * 0.9 + i * 0.17)); r0 = R + 10; r1 = r0 + 4 + lv * 16
            col = QColor.fromHsvF((i / 60 + t * 0.05) % 1.0, 0.5, 1.0, 0.8); p.setPen(QPen(col, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); p.drawLine(QPointF(cx + math.cos(a) * r0, cy + math.sin(a) * r0), QPointF(cx + math.cos(a) * r1, cy + math.sin(a) * r1))
        clip = QPainterPath(); clip.addEllipse(QPointF(cx, cy), R, R); p.save(); p.setClipPath(clip); p.fillRect(QRectF(cx - R, cy - R, 2 * R, 2 * R), QColor(10, 12, 32, 245)); p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        for col, ph, fr in ((QColor(0, 170, 255), 0.0, 1.0), (QColor(150, 80, 255), 2.1, 1.3), (QColor(255, 70, 170), 4.2, 0.8), (QColor(60, 230, 200), 5.5, 1.1)):
            a = t * fr + ph; bx = cx + math.cos(a) * R * 0.5; by = cy + math.sin(a * 1.3) * R * 0.5; c0 = QColor(col); c0.setAlpha(215); c1 = QColor(col); c1.setAlpha(0)
            rg = QRadialGradient(bx, by, R * 0.9); rg.setColorAt(0, c0); rg.setColorAt(1, c1); p.setBrush(rg); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(bx, by), R * 0.9, R * 0.9)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver); p.restore(); p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(255, 255, 255, 140), 1.5)); p.drawEllipse(QPointF(cx, cy), R, R)
        lg = 96; lx, ly = 32, 30; p.setBrush(QColor(255, 255, 255, 30)); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(QRectF(lx - 6, ly - 6, lg + 12, lg + 12), 28, 28); p.drawPixmap(QRectF(lx, ly, lg, lg), s.logo, QRectF(s.logo.rect()))
        name, bn = brand_name(); a_, b_ = name.rsplit(" ", 1); f = font(brand_fam(bn), 44); fm = QFontMetricsF(f); p.setFont(f); x = lx + lg + 26; base = ly + 52
        p.setPen(QColor("#fff6e0")); p.drawText(QPointF(x, base), a_); p.setPen(QColor("#f2b632")); p.drawText(QPointF(x + fm.horizontalAdvance(a_ + " "), base), b_)
        p.setPen(QColor(255, 246, 224, 225)); p.setFont(font(SANS_, 14)); p.drawText(QRectF(x, base + 12, max(120.0, W - x - 250), 26), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, tr("Speak in any tongue. Watch it type."))
        cx2 = 32; cy2 = H - 56
        for txt in (f"{tr('Version')} {i18n.digits(VERSION)}", tr("Bangla and English"), tr("Works offline"), tr("Free")):
            f2 = font(SANS_, 12, True); p.setFont(f2); w = QFontMetricsF(f2).horizontalAdvance(txt) + 26; p.setBrush(QColor(255, 255, 255, 38)); p.setPen(QPen(QColor(255, 255, 255, 55), 1)); p.drawRoundedRect(QRectF(cx2, cy2, w, 30), 15, 15)
            p.setPen(QColor("#fff6e0")); p.drawText(QRectF(cx2, cy2, w, 30), Qt.AlignmentFlag.AlignCenter, txt); cx2 += w + 8
SANS_ = ["Segoe UI Variable Text", "Segoe UI", "Nirmala UI", "Noto Sans", "DejaVu Sans"]

class SettingsWindow(QWidget):
    changed = pyqtSignal(); mic_result = pyqtSignal(str); pack_progress = pyqtSignal(int, str); gem_result = pyqtSignal(str)
    def __init__(s, cfg, app):
        super().__init__(); s.setObjectName("root"); s.cfg, s.app = cfg, app; s.setWindowTitle(f"{BRAND} - {tr('Settings')}"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(980, 740); s.setMinimumSize(820, 600)
        root = QHBoxLayout(s); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        side = QFrame(); side.setObjectName("side"); side.setFixedWidth(244); sv = QVBoxLayout(side); sv.setContentsMargins(12, 0, 12, 0); sv.setSpacing(2)
        top = QWidget(); th = QHBoxLayout(top); th.setContentsMargins(8, 22, 6, 14); th.setSpacing(11); lg = QLabel(); pm = logo_pixmap() or app_icon()[1]
        lg.setPixmap(pm.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); lg.setFixedSize(46, 46); th.addWidget(lg)
        nm = QLabel(wordmark_html(19, stacked=True) + f"<br><span style='color:{MUTED_HEX};font-size:12px'>{tr('Settings')}</span>"); nm.setTextFormat(Qt.TextFormat.RichText); nm.setProperty("nolocalize", True); nm.setWordWrap(False); s.nm = nm; th.addWidget(nm, 1); top.setFixedHeight(112); sv.addWidget(top)
        s.stack = QStackedWidget(); s.grp = QButtonGroup(s); s.grp.setExclusive(True)
        gen_, hk_, mic_, mod_, gem_ = s._general(), s._hotkeys(), s._mic(), s._models(), s._gemini(); trn_, typ_ = s._translation(), s._typing()
        s._keep = (mod_,)                                                              # a page that is not shown must not be deleted: other code still updates its labels
        vc = s._commands() if features.on("voice_commands") else s._soon("Voice commands", "wand-sparkles")                     # "Coming soon" until the admin publishes it
        pages = [("General", "sliders-horizontal", gen_), ("Hotkeys and Typing", "keyboard", merge(hk_, typ_, "Hotkeys and Typing")), ("Microphone", "mic", mic_), ("Voice models", "audio-lines", mod_ if features.on("voice_mode") else s._soon("Voice models", "audio-lines")),
                 ("Gemini API and Translate", "sparkles", merge(gem_, trn_, "Gemini API and Translate")), ("Voice commands", "wand-sparkles", vc), ("Updates", "refresh-cw", s._updates()), ("About", "info", s._about())]
        groups = {0: "PREFERENCES", 2: "VOICE AND TYPING", 6: "APP"}
        for i, (name, ic, pg) in enumerate(pages):
            if i in groups: gl = QLabel(tr(groups[i])); gl.setObjectName("grp"); sv.addWidget(gl)
            b = QPushButton(name); b.setObjectName("nav"); b.setCheckable(True); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setIcon(icons.icon(ic, "#4b6154", 20, ACCENT_D_HEX)); b.setIconSize(QSize(20, 20))
            s.grp.addButton(b, i); sv.addWidget(b); s.stack.addWidget(pg)
        s.grp.idClicked.connect(s._go); sv.addStretch(1)
        lg_box = QFrame(); lg_box.setObjectName("langbox"); lg_box.setStyleSheet(f"QFrame#langbox{{background:#ffffff;border:1px solid {LINE_HEX};border-radius:14px}}"); lv = QVBoxLayout(lg_box); lv.setContentsMargins(12, 10, 12, 12); lv.setSpacing(8)
        ll = QLabel(tr("App language")); ll.setStyleSheet(f"color:{MUTED_HEX};font-size:12px;font-weight:700;border:none"); lv.addWidget(ll); lr = QHBoxLayout(); lr.setSpacing(6)
        for code, name in (("en", "English"), ("bn", "বাংলা")):
            lb = QPushButton(name); lb.setProperty("nolocalize", True); lb.setCursor(Qt.CursorShape.PointingHandCursor); on = (s.cfg.get("ui_lang") or i18n.lang) == code
            lb.setStyleSheet(f"QPushButton{{border-radius:10px;padding:7px 4px;font-weight:700;border:1px solid {LINE_HEX};background:{ACCENT_HEX if on else '#f6f9f6'};color:{'#ffffff' if on else INK_HEX}}}QPushButton:hover{{background:{ACCENT_HEX if on else ACCENT_L_HEX}}}")
            lb.clicked.connect(lambda _, c=code: s.app.set_ui_lang(c)); lr.addWidget(lb, 1)
        lv.addLayout(lr); sv.addWidget(lg_box); sv.addSpacing(8)
        ab = load_about(); dev = (ab.get("developer") or {}).get("name", ""); site = ab.get("website_url") or "https://possify360.com/"
        ft = QLabel(f"<b style='color:#14251a'>{BRAND}</b> &nbsp;v{VERSION}<br>Powered by <a href='{site}' style='color:{ACCENT_HEX};text-decoration:none'>{ab.get('company', 'Possify 360')}</a>" + (f"<br>Developed by {dev}" if dev else ""))
        ft.setTextFormat(Qt.TextFormat.RichText); ft.setOpenExternalLinks(True); ft.setStyleSheet(f"color:{MUTED_HEX};font-size:12px;padding:10px 8px 4px"); sv.addWidget(ft)
        so = QWidget(); sh = QHBoxLayout(so); sh.setContentsMargins(6, 0, 6, 12); sh.setSpacing(6)
        for ic, key, tip in (("facebook", "facebook_url", "Facebook"), ("instagram", "instagram_url", "Instagram"), ("globe", "website_url", "Website")):
            u = ab.get(key)
            if not u: continue
            b2 = QPushButton(); b2.setIcon(icons.icon(ic, "#4b6154", 18, ACCENT_D_HEX)); b2.setIconSize(QSize(18, 18)); b2.setFixedSize(34, 34); b2.setToolTip(tip); b2.setCursor(Qt.CursorShape.PointingHandCursor)
            b2.setStyleSheet(f"QPushButton{{background:#ffffff;border:1px solid {LINE_HEX};border-radius:17px}} QPushButton:hover{{background:{ACCENT_L_HEX}}}"); b2.clicked.connect(lambda _, url=u: QDesktopServices.openUrl(QUrl(url))); sh.addWidget(b2)
        sh.addStretch(1); sv.addWidget(so)
        root.addWidget(side); root.addWidget(s.stack, 1); s.grp.button(0).setChecked(True)
        s.mic_result.connect(s._mic_done); s.pack_progress.connect(s._pack_prog); s.gem_result.connect(s._gdone); i18n.localize(s)
        s.t = QTimer(s); s.t.timeout.connect(s._status); s.t.start(1000); s._status()
    def _go(s, i):
        s.stack.setCurrentIndex(i)
        if i == 2: s._fill_mics()
    def _set(s, k, val): s.cfg[k] = val; s.changed.emit()

    # ----- pages -----
    def _general(s):
        from .. import gemini
        ck, vk = card("Gemini API and key", "Pick Cloud or Offline and paste your free Gemini key. All the details are on the page Gemini API and Translate.", "sparkles")
        s.mdb = []; vk.addWidget(row("Voice typing and translation", s._mode_buttons()))
        s.gk2 = QLineEdit(s.cfg.get("gemini_key", "")); s.gk2.setEchoMode(QLineEdit.EchoMode.Password); s.gk2.setPlaceholderText("Paste your key here (it starts with AIza)"); s.gk2.setClearButtonEnabled(True); s.gk2.editingFinished.connect(lambda: s._gk_sync(s.gk2))
        eye2 = btn("", "eye-off"); eye2.setCheckable(True); eye2.setToolTip("Show or hide the key"); eye2.setFixedWidth(42); eye2.toggled.connect(lambda on: s.gk2.setEchoMode(QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
        gf2 = btn("Get free key", "external-link", "primary", "#ffffff"); gf2.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(gemini.KEY_URL)))
        kw = QWidget(); kh = QHBoxLayout(kw); kh.setContentsMargins(0, 0, 0, 0); kh.setSpacing(8); kh.addWidget(s.gk2, 1); kh.addWidget(eye2); kh.addWidget(gf2); vk.addWidget(kw)
        tb2 = btn("Test the key", "circle-check"); tb2.clicked.connect(lambda: s._gtest(s.gk2)); s.gs2 = QLabel(""); s.gs2.setWordWrap(True); s.gs2.setTextFormat(Qt.TextFormat.RichText)
        r2 = QWidget(); rh2 = QHBoxLayout(r2); rh2.setContentsMargins(0, 0, 0, 0); rh2.addWidget(tb2); rh2.addWidget(s.gs2, 1); vk.addWidget(r2)
        cd, vd = card("Downloads", "The voice models and the offline translation pack download in the background. Details are on the pages Voice models and Gemini API and Translate.", "download")
        s.mrow2 = {}
        for key, label in (("bn", "Bangla voice model (about 1.5 GB)"), ("small", "English voice model (about 0.5 GB)")):
            lab, b = QLabel(), btn("Download", "download"); lab.setTextFormat(Qt.TextFormat.RichText); b.clicked.connect(lambda _, k=key: s.app.ensure_model(k, manual=True, load=(k == s.app.cur_key()))); s.mrow2[key] = (lab, b)
            ww = QWidget(); hh = QHBoxLayout(ww); hh.setContentsMargins(0, 0, 0, 0); hh.addWidget(lab, 1); hh.addWidget(b); vd.addWidget(row(label, ww))
        s.pk2 = QLabel(); s.pk2.setWordWrap(True); s.pk2.setTextFormat(Qt.TextFormat.RichText); s.pb2 = btn("Download the offline translation pack (about 2.5 GB)", "download"); s.pb2.clicked.connect(s._pack); s.bar2 = QProgressBar(); s.bar2.setVisible(False)
        [vd.addWidget(x) for x in (s.pk2, s.pb2, s.bar2)]; vd.setAlignment(s.pb2, Qt.AlignmentFlag.AlignLeft)
        c, v = card("App", icon="sliders-horizontal")
        if cloud.server_url(s.cfg) and not admin.IS_ADMIN_BUILD:
            s.us = Switch("Share anonymous usage numbers", "Helps count how many people use the app. Only a random number, the app version and whether it is running are sent. Never your text, voice, keys or files."); s.us.setChecked(cloud.sharing(s.cfg)); s.us.toggled.connect(lambda x: (s._set("usage_share", x), cloud.set_sharing(x))); v.addWidget(s.us)
        s.au = Switch(f"Start {BRAND} when Windows starts", "Ready in the tray every time you turn the PC on."); s.au.setChecked(s.cfg.get("autostart", True)); s.au.toggled.connect(s._auto); v.addWidget(s.au)
        s.ap = Switch("Add punctuation and capital letters automatically", "Voice typing adds full stops, commas and capitals for you."); s.ap.setChecked(s.cfg.get("auto_punct", True)); s.ap.toggled.connect(lambda x: s._set("auto_punct", x)); v.addWidget(s.ap)
        s.sn = Switch("Play a soft sound when recording starts and ends", "Also plays the chime when an update arrives."); s.sn.setChecked(s.cfg.get("sounds", True)); s.sn.toggled.connect(lambda x: s._set("sounds", x)); v.addWidget(s.sn)
        s.ob = Switch("Show the voice animation", "A glowing Siri-style orb appears at the bottom of the screen while you speak."); s.ob.setChecked(s.cfg.get("orb", True)); s.ob.toggled.connect(lambda x: s._set("orb", x)); v.addWidget(s.ob)
        s.vs = Switch("Speak to me like Siri", "Says \"Yes, go ahead\" when you press the key and \"Thank you\" when you let go. The voice is made once with your Gemini key, then it works offline."); s.vs.setChecked(s.cfg.get("voice_say", True)); s.vs.toggled.connect(lambda x: s._set("voice_say", x)); v.addWidget(s.vs)
        s.sp = Switch("Show the start-up screen", "The loading card with the logo when Bayannor Kontho opens."); s.sp.setChecked(s.cfg.get("splash", True)); s.sp.toggled.connect(lambda x: s._set("splash", x)); v.addWidget(s.sp)
        c2, v2 = card("Toolbar", "Drag it from anywhere to move it. Drag its left or right end inwards to shrink it to icons only. Right-click it for more options. Switch language from the toolbar's Language button.", "panel-left-close")
        s.sz = QSlider(Qt.Orientation.Horizontal); s.sz.setRange(50, 150); s.sz.setValue(s.cfg.get("ui_scale", 90)); s.szl = QLabel(f"{s.sz.value()} %"); s.szl.setFixedWidth(50)
        s.sz.valueChanged.connect(lambda x: s.szl.setText(f"{x} %")); s.sz.sliderReleased.connect(lambda: s._set("ui_scale", s.sz.value()))
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(s.sz, 1); h.addWidget(s.szl); v2.addWidget(row("Size", w))
        def dim(key, lo, hi, label):                                           # separate width and height, with the real pixel size shown
            sl = QSlider(Qt.Orientation.Horizontal); sl.setRange(lo, hi); sl.setValue(int(s.cfg.get(key, 100))); lb = QLabel(); lb.setFixedWidth(120); lb.setObjectName("sub")
            def txt(x): k = s.cfg.get("ui_scale", 90) / 100; lb.setText(f"{x} %  ({int((527 if key == 'tb_w' else 54) * x / 100 * (k / 0.9 if key == 'tb_w' else k))} px)")
            sl.valueChanged.connect(txt); sl.sliderReleased.connect(lambda: s._set(key, sl.value())); txt(sl.value())
            ww = QWidget(); hh = QHBoxLayout(ww); hh.setContentsMargins(0, 0, 0, 0); hh.addWidget(sl, 1); hh.addWidget(lb); v2.addWidget(row(label, ww)); return sl
        s.tw = dim("tb_w", 60, 140, "Toolbar width"); s.th = dim("tb_h", 70, 140, "Toolbar height")
        nw = QLabel("Narrower or lower makes the toolbar shorter; the words inside shrink to fit. Wider or taller gives them more room."); nw.setWordWrap(True); nw.setObjectName("sub"); v2.addWidget(nw)
        rp = btn("Reset toolbar position", "rotate-ccw"); rp.clicked.connect(lambda: s.app.reset_pos()); v2.addWidget(rp, 0, Qt.AlignmentFlag.AlignLeft)
        return page("General", "Everything important in one place.", ck, cd, c2, c)
    def _updates(s):
        c, v = card("Updates", icon="refresh-cw")
        s.ui1 = QLabel(); s.ui1.setTextFormat(Qt.TextFormat.RichText); s.ui1.setObjectName("big"); v.addWidget(s.ui1)
        s.ui2 = QLabel(); s.ui2.setTextFormat(Qt.TextFormat.RichText); s.ui2.setObjectName("sub"); v.addWidget(s.ui2)
        ub = btn("Check for updates now", "refresh-cw", "primary", "#ffffff"); ub.setMinimumHeight(40); ub.clicked.connect(lambda: s.app.check_updates(True)); v.addWidget(ub, 0, Qt.AlignmentFlag.AlignLeft)
        au = Switch("Look for new versions automatically", "A pop-up with a sound appears the moment a new version is out."); au.setChecked(s.cfg.get("auto_update", True)); au.toggled.connect(lambda x: s._set("auto_update", x)); v.addWidget(au)
        n = QLabel("A new version is installed before the app starts, so everyone always has the latest fixes."); n.setWordWrap(True); n.setObjectName("sub"); v.addWidget(n)
        c2, v2 = card("What changed", icon="history")
        try:
            with open(asset("changelog.json"), encoding="utf-8") as f: rel = json.load(f).get("releases", [])
        except Exception: rel = []
        for r in rel:
            items = "".join(f"<li>{x}</li>" for x in r.get("changes", []))
            l = QLabel(f"<b style='font-size:14px'>Version {r.get('version', '')}</b> <span style='color:{MUTED_HEX}'>&nbsp;{r.get('date', '')}</span><ul style='margin-top:3px;margin-bottom:6px'>{items}</ul>"); l.setTextFormat(Qt.TextFormat.RichText); l.setWordWrap(True); v2.addWidget(l)
        return page("Updates", None, c, c2)
    def _upd_text(s):
        import time as _t
        fmt = lambda ts: _t.strftime("%d %b %Y, %I:%M %p", _t.localtime(float(ts))) if ts else tr("never")
        s.ui1.setText(f"{tr('Installed version')}: <b>{VERSION}</b>"); s.ui2.setText(f"{tr('Installed on')}: {fmt(s.cfg.get('installed_on'))}<br>{tr('Last checked')}: {fmt(s.cfg.get('last_update_check'))}")
    def _hotkeys(s):
        c, v = card("Keyboard shortcuts", "No keys are set at first. Click a button, press the keys you want (for example Alt, F8 or Ctrl+Shift+L), then click Save. Esc cancels.", "keyboard"); s.hk = {}; s.hk_new = {}
        for key, label in (("ptt", "Push-to-talk (hold, speak, release)"), ("hk_lang", "Switch language"), ("hk_translate", "Translate selected text")) + ((("hk_command", "Voice commands: every press is a command / back to typing"),) if features.on("voice_commands") else ()):
            b = QPushButton(); b.setMinimumHeight(36); b.clicked.connect(lambda _, k=key: s._capture(k)); s.hk[key] = b
            x = QPushButton(); x.setIcon(icons.icon("x", "#14251a", 14)); x.setIconSize(QSize(14, 14)); x.setFixedSize(36, 36); x.setToolTip(tr("Clear")); x.clicked.connect(lambda _, k=key: s._hk_clear(k))
            w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(6); h.addWidget(b, 1); h.addWidget(x); v.addWidget(row(label, w))
        s.hk_save = btn("Save hotkeys", "circle-check", "primary", "#ffffff"); s.hk_save.setMinimumHeight(38); s.hk_save.clicked.connect(s._hk_save); s.hk_msg = QLabel(""); s.hk_msg.setWordWrap(True); s.hk_msg.setTextFormat(Qt.TextFormat.RichText)
        tn = QLabel("Translate selected text: select some text, then press this key. In a message box or any text field the text is replaced by its translation. On a web page or any other text you can only read, the Translate button appears above the small side tab; click it."); tn.setWordWrap(True); tn.setObjectName("sub"); v.addWidget(tn)
        r = QWidget(); rh = QHBoxLayout(r); rh.setContentsMargins(0, 0, 0, 0); rh.setSpacing(12); rh.addWidget(s.hk_save); rh.addWidget(s.hk_msg, 1); v.addWidget(r); s._hk_show()
        return page("Hotkeys", "Nothing is set for you. You choose your own keys.", c)
    def _hk_val(s, k): return s.hk_new[k] if k in s.hk_new else s.cfg.get(k, "")
    def _hk_show(s):
        for k, b in s.hk.items():
            val = s._hk_val(k); b.setText((nice(val) if val else tr("Not set")) + (("     (" + tr("not saved yet") + ")") if k in s.hk_new else ""))
        s.hk_save.setEnabled(bool(s.hk_new))
    def _hk_clear(s, k):
        if s.cfg.get(k, ""): s.hk_new[k] = ""
        else: s.hk_new.pop(k, None)
        s.hk_msg.setText(""); s._hk_show()
    def _hk_save(s):
        final = {k: s._hk_val(k) for k in s.hk}; used = [v for v in final.values() if v]
        if len(used) != len(set(used)): s.hk_msg.setText(st("bad", "Two actions use the same keys. Change one of them.")); return
        for k, val in s.hk_new.items(): s.cfg[k] = val
        s.hk_new.clear(); s.changed.emit(); s._hk_show(); s.hk_msg.setText(st("ok", "Saved. Your hotkeys work now."))
    def _soon(s, title, icon):
        c, v = card(title, "Coming soon", icon)
        t = QLabel("This part is still being built. It will appear here as soon as it is ready."); t.setWordWrap(True); t.setObjectName("sub"); v.addWidget(t)
        b = QLabel("● " + tr("Build under construction")); b.setStyleSheet(f"color:{WARN};font-weight:700"); v.addWidget(b)
        return page(title, None, c)
    def _commands(s):
        c, v = card("Voice commands", "Say what you want done: open or close an app, minimise or snap a window, screen off, lock, volume. Works in Bangla and English, offline, and uses no extra memory.", "wand-sparkles")
        s.cm_on = Switch("Turn voice commands on", "Off until you switch it on. Then hold the push-to-talk key and say your name first, for example: কণ্ঠ, এক্সেল খোলো."); s.cm_on.setChecked(s.cfg.get("cmd_enable", False)); s.cm_on.toggled.connect(s._cm_toggle); v.addWidget(s.cm_on)
        s.cm_always = Switch("Every voice press is a command (no name needed)", tr("Voice typing is paused while this is on.") + " " + tr("Quick switch:") + " " + nice(s.cfg.get("hk_command", ""))); s.cm_always.setChecked(s.cfg.get("cmd_always", False)); s.cm_always.toggled.connect(lambda x: s._set("cmd_always", x)); v.addWidget(s.cm_always)
        s.cm_name = QLineEdit(s.cfg.get("cmd_name", "")); s.cm_name.setPlaceholderText("কণ্ঠ"); s.cm_name.setProperty("nolocalize", True); s.cm_name.editingFinished.connect(lambda: s._set("cmd_name", s.cm_name.text().strip())); v.addWidget(row("Your name for it (you can write several, separated by commas)", s.cm_name)); s.cm_always.setEnabled(s.cm_on.isChecked()); s.cm_name.setEnabled(s.cm_on.isChecked())
        c2, v2 = card("What you can say", icon="book-open")
        ex = QLabel("<b>Apps</b><br>open Excel &nbsp;·&nbsp; এক্সেল খোলো &nbsp;·&nbsp; close Chrome &nbsp;·&nbsp; ক্রোম বন্ধ করো &nbsp;·&nbsp; open camera &nbsp;·&nbsp; ক্যামেরা চালু করো<br><br>"
                    "<b>Windows</b><br>minimize browser &nbsp;·&nbsp; ব্রাউজার মিনিমাইজ করো &nbsp;·&nbsp; maximize &nbsp;·&nbsp; close this window &nbsp;·&nbsp; browser left &nbsp;·&nbsp; ব্রাউজার ডান পাশে &nbsp;·&nbsp; split screen<br><br>"
                    "<b>Search, then open</b><br>search excel, then: open 1 &nbsp;·&nbsp; open it<br><br>"
                    "<b>PC</b><br>screen off &nbsp;·&nbsp; স্ক্রিন বন্ধ করো &nbsp;·&nbsp; lock &nbsp;·&nbsp; volume up / down / mute &nbsp;·&nbsp; ভলিউম বাড়াও &nbsp;·&nbsp; play / pause &nbsp;·&nbsp; next song &nbsp;·&nbsp; show desktop &nbsp;·&nbsp; screenshot<br><br>"
                    "<b>Power (asks first: say yes or no)</b><br>shut down the PC &nbsp;·&nbsp; পিসি বন্ধ করো &nbsp;·&nbsp; restart &nbsp;·&nbsp; রিস্টার্ট &nbsp;·&nbsp; sleep &nbsp;·&nbsp; স্লিপ &nbsp;·&nbsp; sign out")
        ex.setTextFormat(Qt.TextFormat.RichText); ex.setWordWrap(True); v2.addWidget(ex)
        sf = QLabel("Closing asks the app politely, so it can still ask you to save your work. Shut down and restart always ask you first and wait 10 seconds, so you can say no."); sf.setWordWrap(True); sf.setObjectName("sub"); v2.addWidget(sf)
        c3, v3 = card("My own apps", "Add any program, file or web address under a name you say (Bangla or English).", "folder-open")
        eb = btn("Edit my apps list", "external-link"); eb.clicked.connect(lambda: s.app.edit_apps()); v3.addWidget(eb, 0, Qt.AlignmentFlag.AlignLeft)
        return page("Voice commands", "Control the computer with your voice.", c, c2, c3)
    def _cm_toggle(s, on): s._set("cmd_enable", on); s.cm_always.setEnabled(on); s.cm_name.setEnabled(on)
    def sync_cmd(s):
        for w, k in ((s.cm_on, "cmd_enable"), (s.cm_always, "cmd_always")): w.blockSignals(True); w.setChecked(bool(s.cfg.get(k))); w.blockSignals(False); w.update()
    def _mic(s):
        c, v = card("Input device", f"Automatic = a connected headset or Bluetooth headphones are used at once; when you remove them {BRAND} goes back to the Windows default microphone.", "mic")
        s.mic = QComboBox(); s.mic.activated.connect(lambda: s._set("mic", s.mic.currentData())); v.addWidget(row("Microphone", s.mic)); s._fill_mics()
        s.ph = Switch("Prefer a headset or headphone microphone when one is connected"); s.ph.setChecked(s.cfg.get("prefer_headset", True)); s.ph.toggled.connect(lambda x: s._set("prefer_headset", x)); v.addWidget(s.ph)
        c2, v2 = card("Test", icon="audio-lines"); s.mt = btn("Test microphone (speak for 2 seconds)", "mic", "primary", "#ffffff"); s.mt.clicked.connect(s._test); s.lvl = QProgressBar(); s.lvl.setRange(0, 100); s.lvl.setTextVisible(False)
        s.mres = QLabel(""); s.mres.setWordWrap(True); s.mres.setTextFormat(Qt.TextFormat.RichText); [v2.addWidget(x) for x in (s.mt, s.lvl, s.mres)]
        c3, v3 = card("Permissions and status", icon="shield-check"); s.st = QLabel(); s.st.setWordWrap(True); s.st.setTextFormat(Qt.TextFormat.RichText); v3.addWidget(s.st)
        ob = btn("Open Windows microphone privacy settings", "external-link"); ob.clicked.connect(s.app.open_mic_settings); v3.addWidget(ob, 0, Qt.AlignmentFlag.AlignLeft)
        return page("Microphone", f"Choose how {BRAND} listens.", c, c2, c3)
    def _fill_mics(s):
        refresh_audio(); s.mic.clear(); s.mic.addItem("Automatic (headset if connected, else Windows default)", "")
        for _, n in input_devices(): s.mic.addItem(n, n)
        s.mic.setCurrentIndex(max(0, s.mic.findData(s.cfg.get("mic", ""))))
    def _models(s):
        c, v = card("Voice models", "Models download in the background. Until one is ready you can already type Unicode Bangla and translate selected text; voice starts the moment the download finishes.", "audio-lines")
        s.au_dl = Switch("Download models automatically", "The voice model of your language and the 2.5 GB translation pack download by themselves in the background, once."); s.au_dl.setChecked(s.cfg.get("auto_download", True)); s.au_dl.toggled.connect(lambda x: s._set("auto_download", x)); v.addWidget(s.au_dl)
        s.mrow = {}
        for key, label in (("bn", "Bangla (about 1.5 GB)"), ("small", "English (about 0.5 GB)")):
            lab, b = QLabel(), btn("Download", "download"); lab.setTextFormat(Qt.TextFormat.RichText); b.clicked.connect(lambda _, k=key: s.app.ensure_model(k, manual=True, load=(k == s.app.cur_key()))); s.mrow[key] = (lab, b)
            w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(lab, 1); h.addWidget(b); v.addWidget(row(label, w))
        return page("Voice models", "Speech recognition runs on this computer.", c)
    def _gemini(s):
        from .. import gemini
        cm, vm = card("Mode", "Cloud = Gemini API (best spelling, ? and । chosen by the meaning of what you say). Offline = everything stays on this computer and no internet is used, so it is very fast. You can also click the Mode button on the toolbar.", "cpu")
        vm.addWidget(row("Voice typing and translation", s._mode_buttons()))
        c, v = card("Gemini API key", "Used in Cloud mode: add a free Google Gemini key. In Offline mode the key is not used.", "sparkles")
        s.gk = QLineEdit(s.cfg.get("gemini_key", "")); s.gk.setEchoMode(QLineEdit.EchoMode.Password); s.gk.setPlaceholderText("Paste your key here (it starts with AIza)"); s.gk.setClearButtonEnabled(True)
        s.gk.editingFinished.connect(lambda: s._gk_sync(s.gk))
        eye = btn("", "eye-off"); eye.setCheckable(True); eye.setToolTip("Show or hide the key"); eye.setFixedWidth(42); eye.toggled.connect(lambda on: s.gk.setEchoMode(QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
        gf = btn("Get free key", "external-link", "primary", "#ffffff"); gf.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(gemini.KEY_URL)))
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(8); h.addWidget(s.gk, 1); h.addWidget(eye); h.addWidget(gf); v.addWidget(w)
        tb = btn("Test the key", "circle-check"); tb.clicked.connect(lambda: s._gtest(s.gk)); s.gs = QLabel(""); s.gs.setWordWrap(True); s.gs.setTextFormat(Qt.TextFormat.RichText)
        r = QWidget(); rh = QHBoxLayout(r); rh.setContentsMargins(0, 0, 0, 0); rh.addWidget(tb); rh.addWidget(s.gs, 1); v.addWidget(r)
        c2, v2 = card("How to get the free key", icon="info")
        for t in ("1.  Click Get free key. Google AI Studio opens in your browser.", "2.  Sign in with a Google account and click Create API key.", "3.  Copy the key, paste it above, then click Test the key."):
            l = QLabel(t); l.setObjectName("sub"); v2.addWidget(l)
        cv = s._help_video()
        c3, v3 = card("Good to know", icon="shield-check")
        for t in ("The free key has daily limits. When it runs out, Bayannor Kontho switches back to the offline model by itself.",
                  "With Gemini on, your voice recording or text is sent to Google to be processed. On the free tier Google may use it to improve its products, so do not use it for private material. Turn Gemini off to stay fully offline.",
                  "The key stays on this computer in your settings file. Every person should use their own free key."):
            l = QLabel(t); l.setWordWrap(True); l.setObjectName("sub"); v3.addWidget(l)
        return page("Gemini AI", "Choose Cloud or Offline mode.", *([cm, c, c2] + ([cv] if cv else []) + [c3]))
    def _help_video(s):
        """Card with the how-to-get-the-key video, shown INSIDE the app (YouTube link in assets/help.json -> "gemini_video"). Empty link = no card."""
        import re
        try:
            with open(asset("help.json"), encoding="utf-8") as f: url = (json.load(f).get("gemini_video") or "").strip()
        except Exception: url = ""
        if not url: return None
        m = re.search(r"(?:youtu\.be/|v=|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})", url); vid = m.group(1) if m else None
        c, v = card("Video: how to get the free key", "Watch it here, step by step.", "audio-lines")
        holder = QVBoxLayout(); v.addLayout(holder)
        play = btn("▶   Play the video", None, "primary", "#ffffff"); play.setMinimumHeight(54); holder.addWidget(play)
        def go():
            if not vid: QDesktopServices.openUrl(QUrl(url)); return
            QDesktopServices.openUrl(QUrl(url))        # lean build: no embedded Chromium (it cost ~100 MB and a GPU process); the video opens in the normal browser
        play.clicked.connect(go); return c
    def _mode_buttons(s):
        """Cloud / Offline as two buttons (no drop-down). Every copy of the switch is kept in step by sync_mode()."""
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(8); btns = {}
        for code, label in (("cloud", "Cloud (Gemini API)"), ("offline", "Offline (this computer only)")):
            b = QPushButton(label); b.setCheckable(True); b.setMinimumHeight(38); b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"QPushButton{{border:1px solid {LINE_HEX};border-radius:10px;background:#ffffff;font-weight:600}}QPushButton:checked{{background:{ACCENT_L_HEX};border-color:{ACCENT_HEX};color:{ACCENT_D_HEX}}}")
            b.clicked.connect(lambda _, c=code: (s.app.set_mode(c), s.sync_mode())); h.addWidget(b, 1); btns[code] = b
        s.mdb.append(btns); s._mode_one(btns); return w
    def _mode_one(s, btns):
        cur = s.cfg.get("mode", "offline")
        for c, b in btns.items(): b.setChecked(c == cur)
    def sync_mode(s):
        for btns in getattr(s, "mdb", []): s._mode_one(btns)
    def _gk_sync(s, w):
        key = w.text().strip(); s._set("gemini_key", key); o = s.gk2 if w is s.gk else s.gk
        if o.text().strip() != key: o.setText(key)
    def _gtest(s, src=None):
        from .. import gemini
        w = src or s.gk; key = w.text().strip(); s._gk_sync(w)
        for l in (s.gs, s.gs2): l.setText(st("info", "Testing…"))
        def run():
            try: gemini.test(key, s.cfg.get("gemini_model", "")); s.gem_result.emit("ok")
            except Exception as e: s.gem_result.emit(str(e)[:160] or "failed")
        threading.Thread(target=run, daemon=True).start()
    def _gdone(s, r):
        t = st("ok", "The key works. Gemini is ready.") if r == "ok" else st("bad", r)
        for l in (s.gs, s.gs2): l.setText(t)
    def _translation(s):
        c, v = card("Translation engine", icon="languages"); s.on = Switch("Use online translation when the internet works"); s.on.setChecked(s.cfg.get("tr_online", True)); s.on.toggled.connect(lambda x: s._set("tr_online", x)); v.addWidget(s.on)
        s.pk = QLabel(); s.pk.setWordWrap(True); s.pk.setTextFormat(Qt.TextFormat.RichText); s.pb = btn("Download the offline pack now (about 2.5 GB, non-commercial licence)", "download"); s.pb.clicked.connect(s._pack); s.bar = QProgressBar(); s.bar.setVisible(False)
        [v.addWidget(x) for x in (s.pk, s.pb, s.bar)]; v.setAlignment(s.pb, Qt.AlignmentFlag.AlignLeft); s._pk()
        c0, v0 = card("Selected text", "Select text anywhere: a Translate button appears above the small side tab of the screen. Click it.", "pointer")
        def cdim(key, lo, hi, label, auto_txt=None):                                  # size of the translation card; it can also be resized by dragging its corner
            sl = QSlider(Qt.Orientation.Horizontal); sl.setRange(lo, hi); sl.setValue(int(s.cfg.get(key, 0)) or lo); lb = QLabel(); lb.setFixedWidth(110); lb.setObjectName("sub")
            sl.valueChanged.connect(lambda x: lb.setText(f"{x} px" if not (auto_txt and x <= lo) else auto_txt)); sl.sliderReleased.connect(lambda: s._set(key, 0 if (auto_txt and sl.value() <= lo) else sl.value())); lb.setText(f"{sl.value()} px" if not (auto_txt and sl.value() <= lo) else auto_txt)
            ww = QWidget(); hh = QHBoxLayout(ww); hh.setContentsMargins(0, 0, 0, 0); hh.addWidget(sl, 1); hh.addWidget(lb); v0.addWidget(row(label, ww))
        cdim("card_w", 320, 900, "Translation card width"); cdim("card_h", 120, 700, "Translation card height", "Automatic")
        nc = QLabel("The card can be moved by dragging it, and resized with the little grip in its bottom-right corner. The words wrap to its width."); nc.setWordWrap(True); nc.setObjectName("sub"); v0.addWidget(nc)
        sp = btn("Open the Translator pad", "languages"); sp.clicked.connect(lambda: s.app.open_study()); v0.addWidget(sp, 0, Qt.AlignmentFlag.AlignLeft)
        return page("Translation", "Online first; the offline pack works without internet. Pick the languages with the Translate button on the toolbar.", c0, c)
    def _typing(s):
        from .chart_win import KeyboardView, bijoy_html, banglish_html
        from ..keyboard.layout import effective
        from PyQt6.QtWidgets import QTextBrowser
        c, v = card("Keyboard", "Type the consonant first, then the kar, just as Unicode stores it. Switch between English, Unicode and Banglish from the toolbar's Language button.", "type")
        from ..keyboard.languages import UNI_LANGS
        s.ul = QComboBox()
        for code, en, nat, _k in UNI_LANGS: s.ul.addItem(en if code == "bn" else f"{en}  ·  {nat}", code)
        s.ul.setCurrentIndex(max(0, s.ul.findData(s.cfg.get("uni_lang", "bn")))); s.ul.activated.connect(lambda: s._set("uni_lang", s.ul.currentData())); v.addWidget(row("Unicode typing language", s.ul))
        ul_note = QLabel(tr("Bangla is built in. Any other language uses its Windows keyboard layout, which this app switches on for you while the toolbar language is Unicode.")); ul_note.setWordWrap(True); ul_note.setObjectName("sub"); v.addWidget(ul_note)
        s.kv = KeyboardView(s.cfg); s.kvc, kvv = card("Keyboard map", "Every key and what it types. Big letter = the key, red = with Shift, grey = with Right Alt (AltGr)."); kvv.addWidget(s.kv)
        s.gd = QTextBrowser(); s.gd.setFrameShape(QFrame.Shape.NoFrame); s.gd.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); s.gd.setStyleSheet("background:transparent"); s.gd.setOpenExternalLinks(True)
        s.gdc, gv = card("Full key list"); gv.addWidget(s.gd)
        s.kl = btn("Show the full key list", "file-text"); s.kl.setCheckable(True); s.kl.toggled.connect(lambda on: (s.gdc.setVisible(on), s.kl.setText(tr("Hide the full key list") if on else tr("Show the full key list")), s._fit_guide())); v.addWidget(s.kl, 0, Qt.AlignmentFlag.AlignLeft); s.gdc.setVisible(False)
        c2, v2 = card("Good to know", icon="info")
        for t in ("Shift types the second letter on a key (F = া, Shift+F = অ). Right Alt (AltGr) adds independent vowels: AltGr+D = ই, AltGr+S = উ, AltGr+C = এ.",
                  "A kar typed where no consonant comes before it becomes the whole vowel: ি at the start of a word is ই, ে is এ. Shift+F then F gives আ.",
                  "Conjuncts: consonant, then ্ (the G key), then consonant. Reph: Shift+A (র্) before the consonant. Ra-phala: Z. Ya-phala: Shift+Z.",
                  "Banglish: small o is silent inside a word and ো at the end (bhalo = ভালো). Capital O = ো, capital T D N S R = ট ড ণ শ ড়. _ is an invisible break (bo_i = বই). Space or a click ends the word."):
            l = QLabel("•  " + t); l.setWordWrap(True); l.setStyleSheet("padding:3px 0"); v2.addWidget(l)
        eb = btn("Edit the key layout file (advanced: change single keys)", "file-text"); eb.clicked.connect(s.app.edit_layout); v2.addWidget(eb, 0, Qt.AlignmentFlag.AlignLeft)
        s._guide_fns = (bijoy_html, banglish_html, effective); s._guide()
        return page("Typing", "How Bangla typing works.", c, s.kvc, c2, s.gdc)
    def _guide(s):
        """Show the key picture and the full list for the chosen layout (right inside this page)."""
        import os
        from ..settings import DATA
        bj, bl, eff = s._guide_fns; name = s.cfg.get("layout", "bijoy"); ban = name == "banglish"
        s.kvc.setVisible(not ban); s.kv.cfg = s.cfg; s.kv.reload()
        s.gd.setHtml(bl() if ban else bj(name, eff(os.path.join(DATA, "layout.json"), name))); s._fit_guide()
    def _fit_guide(s):
        w = max(300, s.gd.viewport().width() or 640); s.gd.document().setTextWidth(w); s.gd.setFixedHeight(int(s.gd.document().size().height()) + 14)
    def resizeEvent(s, e): super().resizeEvent(e); hasattr(s, "gd") and QTimer.singleShot(0, s._fit_guide)
    def _about(s):
        a = load_about(); dev = a.get("developer", {}) or {}; cards = []
        cards.append(Hero(a))
        grid = QWidget(); gl = QGridLayout(grid); gl.setContentsMargins(0, 0, 0, 0); gl.setSpacing(16); gl.setColumnStretch(0, 1); gl.setColumnStretch(1, 1)
        feats = (("mic", "Voice typing", "Hold Alt, speak, release. Text appears at your cursor in any app, in Bangla or English."),
                 ("keyboard", "Unicode and Banglish", "Type Bangla on the keyboard, or type ami and get আমি. Real Unicode, works everywhere."),
                 ("languages", "Translate", "Translate your voice or selected text between Bangla, English and more."),
                 ("shield-check", "Private by choice", "Offline mode keeps your voice on this computer. Cloud mode sends only the short clip you speak to Google Gemini, with your own key."))
        for i, (ic, ttl, txt) in enumerate(feats):
            f = QFrame(); f.setObjectName("feat"); fv = QVBoxLayout(f); fv.setContentsMargins(22, 20, 22, 20); fv.setSpacing(10); f.setMinimumHeight(150)
            tl = QFrame(); tl.setObjectName("tile"); tl.setFixedSize(44, 44); tl.setStyleSheet(f"QFrame#tile{{background:{TINTS[i % 4][1]};border:none;border-radius:13px}}"); f.setStyleSheet(f"QFrame#feat{{background:#ffffff;border:1px solid {LINE_HEX};border-top:3px solid {TINTS[i % 4][0]};border-radius:16px}}QFrame#feat:hover{{background:{TINTS[i % 4][2]};border:1px solid {TINTS[i % 4][0]};border-top:3px solid {TINTS[i % 4][0]}}}"); tv = QVBoxLayout(tl); tv.setContentsMargins(0, 0, 0, 0); il = QLabel(); il.setPixmap(icons.pixmap(ic, TINTS[i % 4][0], 22, 2.0)); il.setAlignment(Qt.AlignmentFlag.AlignCenter); tv.addWidget(il); fv.addWidget(tl)
            h = QLabel(tr(ttl)); h.setObjectName("h2"); fv.addWidget(h); d = QLabel(tr(txt)); d.setWordWrap(True); d.setObjectName("sub"); fv.addWidget(d); fv.addStretch(1); gl.addWidget(f, i // 2, i % 2)
        cards.append(grid)
        def link_row(items, lay):
            w = QWidget(); fl = FlowRow(w)
            for n, u, ic in items:
                if n and u: b = btn(tr(n), ic); b.clicked.connect(lambda _, url=u: QDesktopServices.openUrl(QUrl(url))); fl.add(b)
            lay.addWidget(w)
        cc, vv = card(a.get("company", "Possify 360"), "About Possify", "briefcase")
        if a.get("about"): l = QLabel(a["about"]); l.setWordWrap(True); vv.addWidget(l)
        socials = [("Website", a.get("website_url"), "globe"), ("Facebook", a.get("facebook_url"), "facebook"), ("Instagram", a.get("instagram_url"), "instagram"), ("YouTube", a.get("youtube_url"), "youtube"),
                   ("LinkedIn", a.get("linkedin_url"), "linkedin"), ("X / Twitter", a.get("twitter_url"), "twitter"), ("WhatsApp", a.get("whatsapp_url"), "message-circle"), ("GitHub", a.get("github_url"), "github")]
        sl = QLabel(tr("Find us online")); sl.setObjectName("sub"); vv.addWidget(sl); link_row(socials, vv)
        if a.get("order_url"):
            ob = btn(a.get("order_text") or "Order a custom website", "shopping-cart", "danger", "#ffffff"); ob.setMinimumHeight(44); ob.clicked.connect(lambda _, url=a["order_url"]: QDesktopServices.openUrl(QUrl(url))); vv.addWidget(ob)
        cards.append(cc)
        cd, vd = card(tr("Developer"), None, "user"); row_ = QHBoxLayout(); row_.setSpacing(16); av = QLabel((dev.get("name") or "A")[:1].upper()); av.setFixedSize(60, 60); av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #0b7a35,stop:1 #34b970);color:#fff;border-radius:30px;font-size:26px;font-weight:800"); row_.addWidget(av)
        who = QLabel(f"<span style='font-size:17px;font-weight:700'>{dev.get('name', '')}</span><br><span style='color:{MUTED_HEX}'>{tr(dev.get('title', ''))}</span>"); who.setTextFormat(Qt.TextFormat.RichText); row_.addWidget(who, 1); vd.addLayout(row_)
        if dev.get("bio"): l = QLabel(tr(dev["bio"])); l.setWordWrap(True); vd.addWidget(l)
        link_row([("Portfolio", dev.get("portfolio_url"), "briefcase"), ("Email", ("mailto:" + dev["email"]) if dev.get("email") else "", "mail"), ("Facebook", dev.get("facebook_url"), "facebook"), ("LinkedIn", dev.get("linkedin_url"), "linkedin"), ("GitHub", dev.get("github_url"), "github")], vd); cards.append(cd)
        return page("About", None, *cards)
    def _licences(s):
        d = QDialog(s); d.setWindowTitle("Open-source licences"); d.resize(600, 380); d.setStyleSheet(CSS); v = QVBoxLayout(d); t = QTextEdit(); t.setReadOnly(True); t.setPlainText(LICENCES); v.addWidget(t); d.show()

    # ----- actions -----
    def _capture(s, key): s.cap_key = key; s.hk[key].setText(tr("Press the keys…")); s.app.begin_capture(key)
    def captured(s, key, chord):
        if chord and chord != "esc": s.hk_new[key] = chord; s.hk_msg.setText("")
        s._hk_show()
    def _test(s):
        s.mt.setEnabled(False); s.mres.setText(st("info", "Speak now…")); s.lvl.setValue(0); dev = pick(s.cfg.get("mic", ""), s.cfg.get("prefer_headset", True))
        def run():
            try: s.mic_result.emit("%.4f" % test_mic(dev))
            except Exception as e: s.mic_result.emit("ERR " + str(e)[:120])
        threading.Thread(target=run, daemon=True).start()
    def _mic_done(s, r):
        s.mt.setEnabled(True)
        if r.startswith("ERR"): s.mres.setText(st("bad", "Could not open the microphone: " + r[4:] + "<br>Check Windows Settings, Privacy, Microphone.")); return
        pk = float(r); s.lvl.setValue(int(min(1.0, pk * 4) * 100))
        if pk < 0.005: s.mres.setText(st("bad", f"Level {pk:.4f}: this microphone is silent. Fix it in Windows Sound settings (right device, volume 100, not muted), or choose another device above."))
        elif pk < 0.03: s.mres.setText(st("warn", f"Level {pk:.3f}: very quiet. Raise the microphone volume in Windows or speak closer."))
        else: s.mres.setText(st("ok", f"Level {pk:.2f}: the microphone works."))
    def _auto(s, on):
        try: s.app.set_autostart(on)
        except Exception as e: s.mres.setText(st("bad", "Could not change autostart: " + str(e))); return
        s._set("autostart", on)
    def _pk(s):
        kind, txt, pct, can = s.app.pack_status()
        for pk, pb, bar in ((s.pk, s.pb, s.bar), (s.pk2, s.pb2, s.bar2)):
            pk.setText(st(kind, txt)); pb.setVisible(can); pb.setEnabled(can); bar.setVisible(pct is not None)
            if pct is not None: bar.setValue(pct)
    def _pack(s): s.app.download_pack(); s._pk()
    def _pack_prog(s, pct, msg):
        for bar in (s.bar, s.bar2): bar.setValue(max(0, pct))
        if pct >= 100 or pct < 0:
            for bar in (s.bar, s.bar2): bar.setVisible(False)
            s._pk()
            if pct < 0:
                for pk in (s.pk, s.pk2): pk.setText(st("bad", "Download failed: " + msg))
    def _status(s):
        """Runs every second. It must never raise: in PyQt6 one error inside a timer closes the whole app."""
        try: s._status_inner()
        except Exception:
            try:
                from ..settings import log; import traceback; log("settings status: " + traceback.format_exc())
            except Exception: pass
    def _status_inner(s):
        for rows in (getattr(s, "mrow", {}), getattr(s, "mrow2", {})):
            for k, (lab, b) in rows.items():
                try: kind, txt, can = s.app.model_status(k); lab.setText(st(kind, txt)); b.setEnabled(can)
                except RuntimeError: pass                                                     # that page is not shown (Coming soon): nothing to update
        s._upd_text(); s._pk(); h = s.app.hook
        s.st.setText(st("ok", "Keyboard hook running") if h.ok else st("bad", "Keyboard hook: " + (h.err or "not running")))
        s.st.setText(s.st.text() + "<br>" + (st("warn", f"The focused app runs as administrator. Start {BRAND} as administrator to type into it.") if s.app.elevated_issue() else st("ok", "Window access normal")))
    def closeEvent(s, e): s.app.save(); e.accept(); QTimer.singleShot(800, __import__("bayannor_kontho.mem", fromlist=["trim"]).trim)

class PermissionDialog(QWidget):
    done = pyqtSignal(); tested = pyqtSignal(float)
    def __init__(s, app):
        super().__init__(); s.app = app; s.setObjectName("root"); s.setWindowTitle(f"{BRAND} - Allow the microphone"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(520, 400)
        v = QVBoxLayout(s); v.setContentsMargins(26, 22, 26, 22); v.setSpacing(12)
        lr = QHBoxLayout(); lr.setSpacing(8); ll = QLabel("Choose your language / ভাষা বেছে নিন"); ll.setProperty("nolocalize", True); lr.addWidget(ll); lr.addStretch(1)
        for code, name in (("en", "English"), ("bn", "বাংলা")):
            lb = btn(name, None, "primary" if i18n.lang == code else None, "#ffffff"); lb.setProperty("nolocalize", True); lb.clicked.connect(lambda _, c=code: app.set_ui_lang(c)); lr.addWidget(lb)
        v.addLayout(lr)
        if i18n.is_bn(): msg = f"<span style='font-size:22px;font-weight:700'>{BRAND}-এ স্বাগতম</span><br><br>আপনি যা বলেন তা লিখতে {BRAND}-এর <b>মাইক্রোফোন</b> লাগে, আর যেকোনো অ্যাপে ইউনিকোড বাংলা টাইপ করতে একটি <b>কিবোর্ড হুক</b> লাগে। কোথাও কিছু পাঠানো হয় না: ভয়েস চেনা এই কম্পিউটারেই হয়।"
        else: msg = f"<span style='font-size:22px;font-weight:700'>Welcome to {BRAND}</span><br><br>{BRAND} needs your <b>microphone</b> to type what you say, and a <b>keyboard hook</b> to type Unicode Bangla in any app. Nothing is sent anywhere: speech recognition runs on this computer."
        t = QLabel(msg); t.setWordWrap(True); t.setTextFormat(Qt.TextFormat.RichText); v.addWidget(t)
        s.res = QLabel(""); s.res.setWordWrap(True); s.res.setTextFormat(Qt.TextFormat.RichText); b = btn("Test microphone (speak for 2 seconds)", "mic"); b.clicked.connect(s._test); o = btn("Open Windows microphone settings", "external-link"); o.clicked.connect(app.open_mic_settings)
        c = btn("Continue", None, "primary"); c.clicked.connect(lambda: (s.close(), s.done.emit())); v.addWidget(b); v.addWidget(s.res); v.addWidget(o); v.addStretch(1); v.addWidget(c)
        s._b = b; s.tested.connect(s._show); i18n.localize(s)
    def _test(s):
        s._b.setEnabled(False); s.res.setText(st("info", "Speak now…")); dev = pick(s.app.cfg.get("mic", ""), s.app.cfg.get("prefer_headset", True))
        def run():
            try: r = test_mic(dev)
            except Exception: r = -1.0
            s.tested.emit(r)
        threading.Thread(target=run, daemon=True).start()
    def _show(s, r):
        s._b.setEnabled(True)
        s.res.setText(st("bad", "Could not open the microphone. Allow it in Windows settings.") if r < 0 else (st("bad", "Silent. Check Windows Sound settings.") if r < 0.005 else st("ok", "The microphone works.")))
