"""'How to use July 36': one window, every feature, a picture for each step. Pictures: assets/guide/<en|bn>/*.png (made by tools/make_guide_images.py)."""
import os
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame, QPushButton
from .theme import app_icon, asset, wordmark_html, ACCENT_HEX, INK_HEX, MUTED_HEX, LINE_HEX
from .. import i18n, BRAND

# (picture, {"en": (title, [lines]), "bn": (title, [lines])})
STEPS = [
 ("toolbar_numbered", {
  "en": ("1. The toolbar: what each part does", ["The small bar on your screen is July 36. Numbers on the picture:",
     "1 – Handle: drag it to move the bar.   2 – Language: Unicode Bangla, Bijoy, English…   3 – Mode: Online (Gemini) or Offline.",
     "4 – Translate: pick the pair, for example BN → EN.   5 – Microphone: hold the Alt key and talk.",
     "6 – History of everything you typed or translated.   7 – Settings.   8 – Arrow: collapse the bar to the logo."]),
  "bn": ("১. টুলবার: কোন অংশ কী করে", ["স্ক্রিনের ছোট বারটাই July 36। ছবির নম্বর অনুযায়ী:",
     "১ – হ্যান্ডেল: ধরে টেনে বার সরান।   ২ – ভাষা: ইউনিকোড বাংলা, বিজয়, ইংরেজি…   ৩ – মোড: অনলাইন (Gemini) বা অফলাইন।",
     "৪ – অনুবাদ: ভাষার জোড়া বাছুন, যেমন BN → EN।   ৫ – মাইক: Alt চেপে ধরে কথা বলুন।",
     "৬ – যা লিখেছেন/অনুবাদ করেছেন তার ইতিহাস।   ৭ – সেটিংস।   ৮ – তীর: বার ছোট করে শুধু লোগো রাখুন।"])}),
 ("tray_menu", {
  "en": ("2. Taskbar and tray: open, close, quit", ["July 36 lives in the system tray, at the right end of the Windows taskbar. If you do not see it, click the small ^ arrow there.",
     "Right-click the July 36 logo: Show toolbar, How to use, Translator pad, History, Settings, Check for updates, Quit.",
     "Closing a window does not stop the app. Choose Quit here to close it completely. Tip: drag the logo out of the ^ arrow onto the taskbar to keep it always visible.",
     "July 36 starts with Windows by itself (you can turn that off in Settings, General)."]),
  "bn": ("২. টাস্কবার ও ট্রে: খোলা, বন্ধ, কুইট", ["July 36 থাকে সিস্টেম ট্রেতে, অর্থাৎ Windows টাস্কবারের ডান প্রান্তে। না দেখলে ওখানকার ছোট ^ তীরে ক্লিক করুন।",
     "July 36 লোগোতে রাইট-ক্লিক করুন: টুলবার দেখান, ব্যবহারবিধি, ট্রান্সলেটর প্যাড, ইতিহাস, সেটিংস, আপডেট দেখুন, বন্ধ করুন।",
     "উইন্ডো বন্ধ করলে অ্যাপ বন্ধ হয় না। পুরোপুরি বন্ধ করতে এখান থেকে 'বন্ধ করুন' চাপুন। টিপ: লোগোটা ^ থেকে টেনে টাস্কবারে রাখলে সবসময় দেখা যায়।",
     "Windows চালু হলে July 36 নিজেই চালু হয় (সেটিংস > সাধারণ থেকে বন্ধ করা যায়)।"])}),
 ("toolbar_rec", {
  "en": ("3. Voice typing", ["Click where you want text, then HOLD the Alt key (left) and speak. Let go and the words are typed.",
     "The bar shows moving bars while it listens. First start: a voice model downloads by itself in the background; nothing for you to do.",
     "Works in any program: Word, browser, WhatsApp, Facebook, email."]),
  "bn": ("৩. ভয়েস টাইপিং", ["যেখানে লিখতে চান সেখানে ক্লিক করে বাম Alt চেপে ধরে কথা বলুন। ছেড়ে দিলেই লেখা বসে যাবে।",
     "শোনার সময় বারে নড়াচড়া করা দাগ দেখায়। প্রথমবার ভয়েস মডেল নিজে থেকেই ব্যাকগ্রাউন্ডে নামে; আপনাকে কিছু করতে হবে না।",
     "সব প্রোগ্রামে কাজ করে: Word, ব্রাউজার, WhatsApp, Facebook, ইমেইল।"])}),
 ("lang_popup", {
  "en": ("4. Switching the typing language", ["Click the Language cell (or press Ctrl+Shift+L) and choose: Unicode Bangla, Bijoy Bangla or English.",
     "Typing with the keyboard: Bijoy layout. For an independent vowel type the hasanta key (D) and then the kar key, for example D + i gives ই."]),
  "bn": ("৪. লেখার ভাষা বদলানো", ["ভাষার ঘরে ক্লিক করুন (বা Ctrl+Shift+L চাপুন) এবং বাছুন: ইউনিকোড বাংলা, বিজয় বাংলা বা ইংরেজি।",
     "কিবোর্ডে লেখা: বিজয় লেআউট। স্বাধীন স্বরবর্ণের জন্য হসন্ত কী (D) চেপে তারপর কার কী চাপুন, যেমন D + i = ই।"])}),
 ("select_translate", {
  "en": ("5. Translate selected text", ["Select any text with the mouse and let go of the button. A green Translate button appears next to it. Click it.",
     "You can change this in Settings, Translation: show the button, translate automatically, or turn it off.",
     "Shortcut: select text and press Ctrl+Shift+T."]),
  "bn": ("৫. সিলেক্ট করা লেখা অনুবাদ", ["মাউস দিয়ে যেকোনো লেখা সিলেক্ট করে মাউস ছাড়ুন। পাশে সবুজ 'অনুবাদ' বাটন আসবে। সেটায় ক্লিক করুন।",
     "সেটিংস > অনুবাদ থেকে বদলানো যায়: বাটন দেখান, নিজে নিজে অনুবাদ, বা বন্ধ।",
     "শর্টকাট: লেখা সিলেক্ট করে Ctrl+Shift+T চাপুন।"])}),
 ("card", {
  "en": ("6. The translation card", ["The result opens in a card. Drag it anywhere by its empty area. Pull the corner at the bottom right to make it wider or taller; it remembers the size.",
     "Buttons: Translator (open in the pad), History, Copy, and Replace text (when you selected text in a box you can edit)."]),
  "bn": ("৬. অনুবাদ কার্ড", ["ফলাফল একটা কার্ডে আসে। ফাঁকা জায়গা ধরে টেনে যেখানে খুশি সরান। ডান-নিচের কোণা টেনে চওড়া বা লম্বা করুন; মাপ মনে থাকে।",
     "বাটন: ট্রান্সলেটর (প্যাডে খুলুন), ইতিহাস, কপি, এবং লেখা বদলান (যে বক্সে লেখা যায় সেখানে)।"])}),
 ("card_history", {
  "en": ("7. History of translations", ["Click History on the card. Every translation of selected text is saved; click one to read it again.",
     "Everything (typing and translating) is also in the History window from the toolbar or tray."]),
  "bn": ("৭. অনুবাদের ইতিহাস", ["কার্ডে 'ইতিহাস' চাপুন। সিলেক্ট করা লেখার সব অনুবাদ জমা থাকে; যেটায় ক্লিক করবেন সেটা আবার পড়তে পারবেন।",
     "টুলবার বা ট্রে থেকে ইতিহাস উইন্ডোতে সবকিছু (টাইপ ও অনুবাদ) পাবেন।"])}),
 ("translate_popup", {
  "en": ("8. Voice translate and the language pair", ["Click the Translate cell and choose the pair (for example Bangla → English). Then hold Alt and speak Bangla: English is typed.",
     "Turn translation off in the same popup to go back to plain voice typing."]),
  "bn": ("৮. ভয়েস অনুবাদ ও ভাষার জোড়া", ["অনুবাদের ঘরে ক্লিক করে জোড়া বাছুন (যেমন বাংলা → ইংরেজি)। তারপর Alt চেপে বাংলায় বলুন: ইংরেজি লেখা বসবে।",
     "শুধু ভয়েস টাইপ চাইলে একই পপআপে অনুবাদ বন্ধ করুন।"])}),
 ("set_gemini", {
  "en": ("9. Online (Gemini) or Offline", ["Offline works with no internet and no key. Online uses Google Gemini: faster and more accurate. For Online, paste a free Gemini key in Settings, Gemini AI (a help video is on that page).",
     "Switch any time with the Mode cell on the toolbar."]),
  "bn": ("৯. অনলাইন (Gemini) না অফলাইন", ["অফলাইনে ইন্টারনেট বা কী লাগে না। অনলাইনে Google Gemini ব্যবহার হয়: আরও দ্রুত ও নির্ভুল। অনলাইনের জন্য সেটিংস > Gemini AI-তে ফ্রি Gemini কী বসান (ওই পাতায় সাহায্যের ভিডিও আছে)।",
     "টুলবারের মোড ঘর দিয়ে যখন খুশি বদলান।"])}),
 ("set_models", {
  "en": ("10. Models download by themselves", ["On the first start July 36 downloads the voice models and the offline translation pack (about 2.5 GB) in the background. Everything else works meanwhile.",
     "It is done only once. If the internet drops it continues where it stopped; once installed it never downloads again and never asks. See progress in Settings, Translation / Voice models."]),
  "bn": ("১০. মডেল নিজে নিজে নামে", ["প্রথমবার চালু করলে July 36 ব্যাকগ্রাউন্ডে ভয়েস মডেল ও অফলাইন অনুবাদ প্যাক (প্রায় ২.৫ জিবি) নামায়। এর মধ্যে বাকি সব কাজ চলে।",
     "এটা শুধু একবারই। ইন্টারনেট গেলে যেখানে থেমেছিল সেখান থেকে চলে; একবার নামলে আর কখনো নামে না, জিজ্ঞাসাও করে না। অগ্রগতি দেখুন সেটিংস > অনুবাদ / ভয়েস মডেলে।"])}),
 ("set_translation", {
  "en": ("11. Translation settings", ["Choose what happens when you select text, and set the card width and height. Download the offline pack here by hand if it stopped."]),
  "bn": ("১১. অনুবাদ সেটিংস", ["লেখা সিলেক্ট করলে কী হবে তা বাছুন, কার্ডের চওড়া ও উচ্চতা ঠিক করুন। প্যাক থেমে গেলে এখান থেকে হাতে নামান।"])}),
 ("set_general", {
  "en": ("12. Make the toolbar smaller or bigger", ["Settings, General, Toolbar: Size changes everything; Toolbar width and Toolbar height change one direction. The text always fits inside.",
     "The bar fades after a few seconds and docks to the screen edge as a logo with an arrow; click it to open the bar again."]),
  "bn": ("১২. টুলবার ছোট বা বড় করা", ["সেটিংস > সাধারণ > টুলবার: 'সাইজ' সব বদলায়; 'টুলবারের প্রস্থ' ও 'টুলবারের উচ্চতা' আলাদা দিকে বদলায়। লেখা সবসময় ভেতরে খাপ খায়।",
     "কয়েক সেকেন্ড পর বার ঝাপসা হয়ে স্ক্রিনের কিনারায় লোগো ও তীর হয়ে থাকে; ক্লিক করলে আবার খোলে।"])}),
 ("toolbar_collapsed", {
  "en": ("13. The collapsed bar", ["Only the logo and an arrow. Click the arrow to open the full bar."]),
  "bn": ("১৩. ছোট করা বার", ["শুধু লোগো ও তীর। তীরে ক্লিক করলে পুরো বার খোলে।"])}),
 ("set_hotkeys", {
  "en": ("14. Hotkeys", ["Talk key (default left Alt), switch language (Ctrl+Shift+L), translate selected text (Ctrl+Shift+T). Change them in Settings, Hotkeys."]),
  "bn": ("১৪. হটকি", ["কথা বলার কী (ডিফল্ট বাম Alt), ভাষা বদল (Ctrl+Shift+L), সিলেক্ট করা লেখা অনুবাদ (Ctrl+Shift+T)। সেটিংস > হটকি থেকে বদলান।"])}),
 ("update_toast", {
  "en": ("15. Updates", ["When a new version is out, this card appears. Click Update now; July 36 restarts by itself. Important updates are required."]),
  "bn": ("১৫. আপডেট", ["নতুন ভার্সন এলে এই কার্ড আসে। 'এখনই আপডেট' চাপুন; July 36 নিজেই আবার চালু হবে। জরুরি আপডেট বাধ্যতামূলক।"])}),
 (None, {
  "en": ("If something does not work", ["Nothing is typed in one program: that program runs as administrator. Start July 36 as administrator too (right-click, Run as administrator).",
     "No voice: Settings, Microphone, pick the right microphone and press Test.", "Toolbar gone: right-click the tray logo, Show toolbar."]),
  "bn": ("কিছু কাজ না করলে", ["কোনো প্রোগ্রামে লেখা বসছে না: ওই প্রোগ্রাম অ্যাডমিন হিসেবে চলছে। July 36-ও অ্যাডমিন হিসেবে চালান (রাইট-ক্লিক > Run as administrator)।",
     "ভয়েস নেই: সেটিংস > মাইক্রোফোনে সঠিক মাইক বেছে টেস্ট চাপুন।", "টুলবার হারিয়ে গেলে: ট্রে লোগোতে রাইট-ক্লিক > টুলবার দেখান।"])}),
]

class GuideWindow(QWidget):
    def __init__(s):
        super().__init__(); s.setWindowTitle(f"{BRAND} - " + i18n.t("How to use July 36")); s.setWindowIcon(app_icon()[0]); s.resize(860, 720); s.setMinimumSize(560, 480)
        s.setStyleSheet(f"QWidget#g{{background:#f6f9f6}} QLabel#t{{font-size:19px;font-weight:700;color:{INK_HEX}}} QLabel#p{{font-size:14px;color:#26382d}} QFrame#c{{background:#fff;border:1px solid {LINE_HEX};border-radius:16px}}")
        s.setObjectName("g"); lang = "bn" if i18n.is_bn() else "en"
        root = QVBoxLayout(s); root.setContentsMargins(0, 0, 0, 0); sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.Shape.NoFrame); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); root.addWidget(sc)
        w = QWidget(); w.setObjectName("g"); v = QVBoxLayout(w); v.setContentsMargins(30, 26, 30, 30); v.setSpacing(18)
        h = QLabel(i18n.t("How to use July 36")); h.setStyleSheet(f"font-size:28px;font-weight:800;color:{ACCENT_HEX}"); v.addWidget(h)
        sub = QLabel({"en": "Everything in one place, part by part. Scroll down.", "bn": "সবকিছু এক জায়গায়, অংশ অংশ করে। নিচে স্ক্রল করুন।"}[lang]); sub.setObjectName("p"); v.addWidget(sub)
        for pic, tx in STEPS:
            title, lines = tx[lang]; c = QFrame(); c.setObjectName("c"); cv = QVBoxLayout(c); cv.setContentsMargins(22, 18, 22, 20); cv.setSpacing(10)
            t = QLabel(title); t.setObjectName("t"); t.setWordWrap(True); cv.addWidget(t)
            if pic:
                f = os.path.join(asset("guide"), lang, pic + ".png") if os.path.isdir(asset("guide")) else ""
                if not os.path.isfile(f): f = os.path.join(asset("guide"), "en", pic + ".png")
                pm = QPixmap(f)
                if not pm.isNull():
                    il = QLabel(); il.setPixmap(pm.scaledToWidth(min(pm.width(), 760), Qt.TransformationMode.SmoothTransformation)); il.setAlignment(Qt.AlignmentFlag.AlignLeft); cv.addWidget(il)
            for ln in lines:
                l = QLabel(ln); l.setObjectName("p"); l.setWordWrap(True); cv.addWidget(l)
            v.addWidget(c)
        sc.setWidget(w)
