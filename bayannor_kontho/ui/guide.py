"""'How to use Bayannor Kontho': one window, every feature, a picture for each step. Pictures: assets/guide/<en|bn>/*.png (made by tools/make_guide_images.py)."""
import os
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame, QPushButton
from .theme import app_icon, asset, wordmark_html, ACCENT_HEX, INK_HEX, MUTED_HEX, LINE_HEX
from .. import i18n, BRAND

# (picture, {"en": (title, [lines]), "bn": (title, [lines])})
STEPS = [
 ("toolbar_numbered", {
  "en": ("1. The toolbar: all the parts", ["The small bar on your screen is Bayannor Kontho. Each number on the picture is one part; the next steps explain them one by one.",
     "1 Handle · 2 Language · 3 Mode · 4 Translate · 5 Microphone · 6 History · 7 Settings · 8 Arrow (collapse)."]),
  "bn": ("১. টুলবার: সব অংশ", ["স্ক্রিনের ছোট বারটাই Bayannor Kontho। ছবির প্রতিটা নম্বর একেকটা অংশ; পরের ধাপগুলোয় একে একে বোঝানো আছে।",
     "১ হ্যান্ডেল · ২ ভাষা · ৩ মোড · ৪ অনুবাদ · ৫ মাইক · ৬ ইতিহাস · ৭ সেটিংস · ৮ তীর (ছোট করা)।"])}),
 ("screen_layout", {
  "en": ("2. Where the toolbar lives", ["On the RIGHT edge of the screen there is a small square tab that is always there. When the toolbar is hidden it shows the logo and an arrow; after 4 seconds only the arrow stays.",
     "Click the arrow: the full bar opens at the TOP CENTER of the screen. The tab stays in the same place and now shows an X. Click the X and the bar hides again, so you never have to move the mouse far.",
     "After a few seconds of not using it, the bar hides by itself (you can turn this off in Settings). When you open Settings it hides too, so it never covers the Settings window. Drag the tab up or down to move it along the edge."]),
  "bn": ("২. টুলবার কোথায় থাকে", ["স্ক্রিনের ডান কিনারায় একটা ছোট চার কোণা ট্যাব সবসময় থাকে। টুলবার লুকানো থাকলে ওখানে লোগো ও তীর দেখা যায়, ৪ সেকেন্ড পর শুধু তীর থাকে।",
     "তীরে ক্লিক করলে পুরো বার স্ক্রিনের ওপরের মাঝখানে খোলে। ট্যাব একই জায়গায় থাকে আর তখন ✕ দেখায়। ✕ চাপলে বার আবার লুকায়, তাই মাউস দূরে নিতে হয় না।",
     "কিছুক্ষণ ব্যবহার না করলে বার নিজে লুকায় (সেটিংসে বন্ধ করা যায়)। সেটিংস খুললেও লুকায়, তাই সেটিংস উইন্ডো ঢাকে না। ট্যাবটা উপর-নিচে টেনে কিনারা বরাবর সরানো যায়।"])}),
 ("tray_menu", {
  "en": ("3. Taskbar and tray", ["Bayannor Kontho also lives in the system tray, at the right end of the Windows taskbar. If you do not see it, click the small ^ arrow there.",
     "Right-click the logo: Show toolbar, How to use, Translator pad, History, Settings, Check for updates, Quit. Closing a window does not stop the app; choose Quit to close it completely.",
     "Tip: drag the logo out of the ^ arrow onto the taskbar to keep it always visible. Bayannor Kontho starts with Windows by itself."]),
  "bn": ("৩. টাস্কবার ও ট্রে", ["Bayannor Kontho সিস্টেম ট্রেতেও থাকে, অর্থাৎ Windows টাস্কবারের ডান প্রান্তে। না দেখলে ওখানকার ছোট ^ তীরে ক্লিক করুন।",
     "লোগোতে রাইট-ক্লিক করুন: টুলবার দেখান, ব্যবহারবিধি, ট্রান্সলেটর প্যাড, ইতিহাস, সেটিংস, আপডেট দেখুন, বন্ধ করুন। উইন্ডো বন্ধ করলে অ্যাপ বন্ধ হয় না; পুরোপুরি বন্ধ করতে 'বন্ধ করুন' চাপুন।",
     "টিপ: লোগোটা ^ থেকে টেনে টাস্কবারে রাখলে সবসময় দেখা যায়। Windows চালু হলে Bayannor Kontho নিজেই চালু হয়।"])}),
 (("cell_handle",), {
  "en": ("Part 1 · Handle", ["Press and hold the dotted handle and drag to move the bar anywhere while it is open. The next time you open it, it comes back to the top center."]),
  "bn": ("অংশ ১ · হ্যান্ডেল", ["বার খোলা থাকলে ফোঁটা ফোঁটা হ্যান্ডেল চেপে ধরে টেনে যেখানে খুশি সরান। পরেরবার খুললে আবার ওপরের মাঝখানে আসবে।"])}),
 (("cell_lang", "lang_popup"), {
  "en": ("Part 2 · Language", ["Click it (or press Ctrl+Shift+L) and choose what you type in: English, Unicode (Bangla keyboard) or Banglish (type ami, get আমি). The cell shows the current one.",
     "On the keyboard, type the consonant first and then the kar. A kar alone at the start of a word is the whole vowel (D = ই). Elsewhere press the hasanta key (G) and then the kar key, or hold Right Alt: AltGr + D = ই."]),
  "bn": ("অংশ ২ · ভাষা", ["ক্লিক করুন (বা Ctrl+Shift+L চাপুন) এবং বাছুন কোন ভাষায় লিখবেন: ইংরেজি, ইউনিকোড (বাংলা কিবোর্ড) বা ব্যাংলিশ (ami লিখলে আমি)। ঘরে এখনকার ভাষা দেখায়।",
     "কিবোর্ডে আগে ব্যঞ্জন, তারপর কার টাইপ করুন। শব্দের শুরুতে একা কার মানেই পূর্ণ স্বরবর্ণ (D = ই)। অন্য জায়গায় হসন্ত কী (G) চেপে তারপর কার কী চাপুন, বা Right Alt ধরে AltGr + D = ই।"])}),
 (("cell_mode",), {
  "en": ("Part 3 · Mode: Online or Offline", ["Click to switch. Offline works with no internet and no key. Online uses Google Gemini and is faster and more accurate (it needs a free Gemini key from Settings, Gemini AI)."]),
  "bn": ("অংশ ৩ · মোড: অনলাইন না অফলাইন", ["ক্লিক করে বদলান। অফলাইনে ইন্টারনেট বা কী লাগে না। অনলাইনে Google Gemini চলে, আরও দ্রুত ও নির্ভুল (সেটিংস > Gemini AI থেকে ফ্রি Gemini কী লাগে)।"])}),
 (("cell_tr", "translate_popup"), {
  "en": ("Part 4 · Translate", ["Click it and choose the language pair, for example Bangla → English (BN → EN). The arrow button swaps the two.",
     "Now hold the talk key and speak Bangla: the English translation is typed for you. Turn translation off in the same popup to go back to plain voice typing."]),
  "bn": ("অংশ ৪ · অনুবাদ", ["ক্লিক করে ভাষার জোড়া বাছুন, যেমন বাংলা → ইংরেজি (BN → EN)। মাঝের তীর বাটনে দুই ভাষা উল্টে যায়।",
     "এবার কথা-বলার কী চেপে ধরে বাংলায় বলুন: ইংরেজি অনুবাদ নিজে লেখা হবে। শুধু ভয়েস টাইপ চাইলে একই পপআপে অনুবাদ বন্ধ করুন।"])}),
 (("cell_mic", "cell_mic_rec"), {
  "en": ("Part 5 · Microphone: voice typing", ["Click where you want text. HOLD the talk key (written in this cell, for example Alt or Ctrl+Space) and speak; the cell turns red and shows moving bars while it listens. Let go and the words are typed.",
     "Works in any program: Word, browser, WhatsApp, Facebook, email. The first time, the voice model downloads by itself in the background."]),
  "bn": ("অংশ ৫ · মাইক: ভয়েস টাইপিং", ["যেখানে লিখতে চান সেখানে ক্লিক করুন। এই ঘরে লেখা কথা-বলার কী (যেমন Alt বা Ctrl+Space) চেপে ধরে কথা বলুন; শোনার সময় ঘরটা লাল হয়ে নড়াচড়া করা দাগ দেখায়। ছেড়ে দিলেই লেখা বসে যায়।",
     "সব প্রোগ্রামে কাজ করে: Word, ব্রাউজার, WhatsApp, Facebook, ইমেইল। প্রথমবার ভয়েস মডেল নিজে ব্যাকগ্রাউন্ডে নামে।"])}),
 (("cell_hist",), {
  "en": ("Part 6 · History", ["Opens everything you typed by voice and everything you translated, newest first. Click an item to copy or read it again."]),
  "bn": ("অংশ ৬ · ইতিহাস", ["ভয়েসে যা লিখেছেন ও যা অনুবাদ করেছেন সব খোলে, নতুনটা আগে। কোনোটায় ক্লিক করে আবার কপি বা পড়তে পারবেন।"])}),
 (("cell_gear", "cell_toggle"), {
  "en": ("Parts 7 and 8 · Settings and the arrow", ["The gear opens Settings (the bar tucks away to the left while Settings is open). The arrow (>) closes the bar down to the logo on the left edge."]),
  "bn": ("অংশ ৭ ও ৮ · সেটিংস ও তীর", ["গিয়ার সেটিংস খোলে (সেটিংস খোলা থাকলে বার বাঁ দিকে লুকিয়ে থাকে)। তীর (>) চাপলে বার ছোট হয়ে বাঁ কিনারার লোগো হয়ে যায়।"])}),
 ("select_translate", {
  "en": ("Translate selected text", ["Select any text with the mouse or the touch pad (drag over it, or double-click a word) and let go. A green Translate button appears right there. Click it.",
     "It works on web pages, PDFs, documents and chats. Shortcut: select text and press Ctrl+Shift+T. In Settings, Translation you can change this to automatic or turn it off."]),
  "bn": ("সিলেক্ট করা লেখা অনুবাদ", ["মাউস বা ল্যাপটপ প্যাড দিয়ে যেকোনো লেখা সিলেক্ট করুন (ওপর দিয়ে টানুন, বা একটা শব্দে ডাবল-ক্লিক) এবং ছেড়ে দিন। ঠিক ওখানেই সবুজ 'অনুবাদ' বাটন আসবে। সেটায় ক্লিক করুন।",
     "ওয়েবপেজ, PDF, ডকুমেন্ট ও চ্যাটে কাজ করে। শর্টকাট: লেখা সিলেক্ট করে Ctrl+Shift+T চাপুন। সেটিংস > অনুবাদ থেকে অটো করা বা বন্ধ করা যায়।"])}),
 ("card", {
  "en": ("The translation card", ["The result opens in a card. Drag it anywhere by its empty area. Pull the little corner at the bottom right to make it wider or taller; it remembers the size and the words wrap to fit.",
     "Buttons: Translator (continue in the Translator pad), History, Copy, and Replace text (when the selected text is in a box you can edit)."]),
  "bn": ("অনুবাদ কার্ড", ["ফলাফল একটা কার্ডে আসে। ফাঁকা জায়গা ধরে টেনে যেখানে খুশি সরান। ডান-নিচের ছোট কোণা টেনে চওড়া বা লম্বা করুন; মাপ মনে থাকে আর লেখা মাপ অনুযায়ী সাজে।",
     "বাটন: ট্রান্সলেটর (প্যাডে চালিয়ে যান), ইতিহাস, কপি, এবং লেখা বদলান (যে বক্সে লেখা যায় সেখানে)।"])}),
 ("card_history", {
  "en": ("History on the card", ["Click History on the card. Every translation of selected text is saved there; click one to read it again."]),
  "bn": ("কার্ডের ইতিহাস", ["কার্ডে 'ইতিহাস' চাপুন। সিলেক্ট করা লেখার সব অনুবাদ সেখানে জমা থাকে; যেটায় ক্লিক করবেন সেটা আবার পড়তে পারবেন।"])}),
 (None, {
  "en": ("If something does not work", ["Nothing is typed in one program: that program runs as administrator. Start Bayannor Kontho as administrator too (right-click, Run as administrator).",
     "No voice: Settings, Microphone, pick the right microphone and press Test.", "Toolbar gone: right-click the tray logo, Show toolbar."]),
  "bn": ("কিছু কাজ না করলে", ["কোনো প্রোগ্রামে লেখা বসছে না: ওই প্রোগ্রাম অ্যাডমিন হিসেবে চলছে। Bayannor Kontho-ও অ্যাডমিন হিসেবে চালান (রাইট-ক্লিক > Run as administrator)।",
     "ভয়েস নেই: সেটিংস > মাইক্রোফোনে সঠিক মাইক বেছে টেস্ট চাপুন।", "টুলবার হারিয়ে গেলে: ট্রে লোগোতে রাইট-ক্লিক > টুলবার দেখান।"])}),
]

class GuideWindow(QWidget):
    def __init__(s):
        super().__init__(); s.setWindowTitle(f"{BRAND} - " + i18n.t("How to use Bayannor Kontho")); s.setWindowIcon(app_icon()[0]); s.resize(860, 720); s.setMinimumSize(560, 480)
        s.setStyleSheet(f"QWidget#g{{background:#f6f9f6}} QLabel#t{{font-size:19px;font-weight:700;color:{INK_HEX}}} QLabel#p{{font-size:14px;color:#26382d}} QFrame#c{{background:#fff;border:1px solid {LINE_HEX};border-radius:16px}}")
        s.setObjectName("g"); lang = "bn" if i18n.is_bn() else "en"
        root = QVBoxLayout(s); root.setContentsMargins(0, 0, 0, 0); sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.Shape.NoFrame); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); root.addWidget(sc)
        w = QWidget(); w.setObjectName("g"); v = QVBoxLayout(w); v.setContentsMargins(30, 26, 30, 30); v.setSpacing(18)
        h = QLabel(i18n.t("How to use Bayannor Kontho")); h.setStyleSheet(f"font-size:28px;font-weight:800;color:{ACCENT_HEX}"); v.addWidget(h)
        sub = QLabel({"en": "Everything in one place, part by part. Scroll down.", "bn": "সবকিছু এক জায়গায়, অংশ অংশ করে। নিচে স্ক্রল করুন।"}[lang]); sub.setObjectName("p"); v.addWidget(sub)
        for pic, tx in STEPS:
            title, lines = tx[lang]; c = QFrame(); c.setObjectName("c"); cv = QVBoxLayout(c); cv.setContentsMargins(22, 18, 22, 20); cv.setSpacing(10)
            t = QLabel(title); t.setObjectName("t"); t.setWordWrap(True); cv.addWidget(t)
            for pic1 in ((pic,) if isinstance(pic, str) else (pic or ())):
                f = os.path.join(asset("guide"), lang, pic1 + ".png")
                if not os.path.isfile(f): f = os.path.join(asset("guide"), "en", pic1 + ".png")
                pm = QPixmap(f)
                if not pm.isNull():
                    il = QLabel(); il.setPixmap(pm.scaledToWidth(min(pm.width(), 760), Qt.TransformationMode.SmoothTransformation)); il.setAlignment(Qt.AlignmentFlag.AlignLeft); cv.addWidget(il)
            for ln in lines:
                l = QLabel(ln); l.setObjectName("p"); l.setWordWrap(True); cv.addWidget(l)
            v.addWidget(c)
        sc.setWidget(w)
