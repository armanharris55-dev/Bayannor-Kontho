import os
from PyQt6.QtCore import Qt, QRectF, QRect, QSize
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import QWidget, QTextBrowser, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from .. import i18n
from .theme import *
from ..keyboard.layout import ROWS, effective
from ..settings import DATA

class LayoutChart(QWidget):
    """Shows what every key types in Unicode Bangla mode (normal / Shift / Right Alt)."""
    def __init__(s, cfg=None):
        super().__init__(); s.cfg = cfg or {}; s.setWindowTitle("Bayannor Kontho - Keyboard chart"); s.setWindowIcon(app_icon()[0]); s.resize(1000, 470); s._load()
    def _load(s): s.lay = effective(os.path.join(DATA, "layout.json"), s.cfg.get("layout", "bijoy"))
    def _phon_paint(s):
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(s.rect(), QColor("#f6f9f7"))
        p.setPen(INK); p.setFont(font(SANS, 16, True)); p.drawText(QRectF(18, 10, 960, 28), Qt.AlignmentFlag.AlignVCenter, "Banglish: type English letters, Bangla appears")
        rows = [("ami", "আমি"), ("bangla", "বাংলা"), ("kothay", "কথায়"), ("kolom", "কলম"), ("bhalo", "ভালো"), ("kormo", "কর্ম"), ("prem", "প্রেম"), ("shikkha", "শিক্ষা")]
        for i, (a, b) in enumerate(rows):
            x = 18 + (i % 4) * 242; y = 50 + (i // 4) * 62; p.setBrush(WHITE); p.setPen(QPen(LINE, 1)); p.drawRoundedRect(QRectF(x, y, 230, 52), 8, 8)
            p.setPen(MUTED); p.setFont(font(MONO, 13)); p.drawText(QRectF(x + 12, y, 100, 52), Qt.AlignmentFlag.AlignVCenter, a)
            p.setPen(INK); p.setFont(font(SANS, 22, True)); p.drawText(QRectF(x + 100, y, 120, 52), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, b)
        p.setPen(INK); p.setFont(font(SANS, 13))
        p.drawText(QRectF(18, 190, 960, 260), Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            "Vowels: a আ/া   i ই/ি   ii or I ঈ/ী   u উ/ু   uu or U ঊ/ূ   e এ/ে   oi ঐ/ৈ   ou ঔ/ৌ   O ও/ো   rri ঋ/ৃ   A অ্যা\n"
            "Consonants: k ক  kh খ  g গ  gh ঘ  Ng ঙ  c চ  ch ছ  j জ  jh ঝ  NG ঞ  T ট  Th ঠ  D ড  Dh ঢ  N ণ  t ত  th থ  d দ  dh ধ  n ন  p প  ph/f ফ  b ব  bh/v ভ  m ম  z য  r র  l ল  sh/S শ  Sh ষ  s স  h হ  R ড়  Rh ঢ়  y য়  GG জ্ঞ  kkh ক্ষ\n"
            "Signs: ng ং   ^ ঁ   H ঃ   t`` ৎ   ,, ্ (hasanta)   . ।   $ ৳   digits become ০১২৩৪৫৬৭৮৯\n"
            "Small o inside a word is silent (kolom = কলম); at the end of a word after one consonant it is ো (bhalo = ভালো). Capital O always gives ো.\n"
            "Consonants joined by typing them together make a conjunct (kt = ক্ত, bondhu = বন্ধু). A word typed in CAPITALS is read as small letters (AMI = আমি). Space, Enter or a mouse click ends the word; Backspace edits it.")
    def showEvent(s, e): s._load(); super().showEvent(e)
    def paintEvent(s, e):
        if s.cfg.get("layout") == "banglish": return s._phon_paint()
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(s.rect(), QColor("#f6f9f7")); K = 66
        p.setPen(INK); p.setFont(font(SANS, 15, True)); p.drawText(QRectF(18, 10, 960, 26), Qt.AlignmentFlag.AlignVCenter, "Bangla typing: big letter = the key, red = with Shift, grey = with Right Alt (AltGr), small = the English key")
        for r, (chars, scs) in enumerate(ROWS):
            x0 = 18 + [0, 34, 52, 78][r]; y = 48 + r * (K + 8)
            for i, (ch, sc) in enumerate(zip(chars, scs)):
                rc = QRectF(x0 + i * (K + 6), y, K, K); p.setBrush(WHITE); p.setPen(QPen(LINE, 1)); p.drawRoundedRect(rc, 8, 8)
                n, sh, a3, a4 = s.lay.get(sc, ("", "", "", ""))
                p.setPen(QColor("#8a9a8e")); p.setFont(font(MONO, 11)); p.drawText(QRectF(rc.x() + 6, rc.y() + 3, 24, 16), Qt.AlignmentFlag.AlignLeft, ch.upper() if ch.isalpha() else ch)
                p.setPen(INK); p.setFont(font(SANS, 24, True)); p.drawText(QRectF(rc.x(), rc.y() + 14, K - 6, K - 20), Qt.AlignmentFlag.AlignCenter, n)
                p.setPen(RED); p.setFont(font(SANS, 15, True)); p.drawText(QRectF(rc.x(), rc.y() + 3, K - 7, 22), Qt.AlignmentFlag.AlignRight, sh)
                p.setPen(MUTED); p.setFont(font(SANS, 14)); p.drawText(QRectF(rc.x(), rc.y() + K - 23, K - 7, 20), Qt.AlignmentFlag.AlignRight, a3)
        p.setPen(INK); p.setFont(font(SANS, 13)); p.drawText(QRectF(18, 48 + 4 * (K + 8) + 4, 960, 70), Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            "Type the consonant first, then the kar. Conjunct = consonant + ্ (the G key) + consonant. Reph = the consonant first, then Shift+A (ম + Shift+A = র্ম). Right Alt + 1 2 3 5 6 0 = ৴ ৵ ৶ ৷ ৸ ৹. A kar at the start of a word becomes the whole vowel (ি = ই). "
            "Ctrl and Alt shortcuts are never touched. Want a key somewhere else? Settings, Typing, Edit the key layout file.")


# ------------------------------------------------------------------ guides (tables, Bangla or English)
def _t(w):
    from ..keyboard.phonetic import transliterate
    return transliterate(w)
def _bn(bn): return i18n.is_bn() if bn is None else bn
CSS = ("body{font-family:'Segoe UI','Nirmala UI',sans-serif;color:#14251a;background:#f6f9f7} h1{font-size:21px;margin:0 0 6px} h2{font-size:16px;color:#0b7a35;margin:22px 0 4px} "
       ".b{font-size:17px;font-weight:700} .k{font-family:Consolas,monospace;font-weight:700;background-color:#e7f4eb;color:#085f29} .m{color:#5d6f63;font-size:13px} .r{color:#c1272d;font-weight:700}")
def K(x): return f"<span class='k'>&nbsp;{x}&nbsp;</span>"
def tbl(heads, rows, widths=None):
    """A real table with borders, a green header row and striped rows."""
    h = "<table width='99%' border='1' cellspacing='0' cellpadding='7' style='border-color:#b9cbbf'><tr bgcolor='#0b7a35'>"
    for i, x in enumerate(heads): h += f"<th align='left'{f' width={chr(39)}{widths[i]}{chr(39)}' if widths else ''}><font color='#ffffff'>{x}</font></th>"
    h += "</tr>"
    for n, r in enumerate(rows): h += f"<tr bgcolor='{'#eef6f0' if n % 2 else '#ffffff'}'>" + "".join(f"<td valign='middle'>{c}</td>" for c in r) + "</tr>"
    return h + "</table>"
def sec(title, note=""): return f"<h2>{title}</h2>" + (f"<p class='m'>{note}</p>" if note else "")
def bullets(items): return "<ul class='m'>" + "".join(f"<li style='margin-bottom:4px'>{x}</li>" for x in items) + "</ul>"

# ---- Banglish data (Bangla note, English note)
VOWELS = [("a", "আ  ·  া", "aam", "kal"), ("i", "ই  ·  ি", "iccha", "din"), ("ii  /  ee  /  I", "ঈ  ·  ী", "Ishwor", "jiibon"), ("u", "উ  ·  ু", "upay", "mukh"),
          ("uu  /  U", "ঊ  ·  ূ", "Urmi", "mUl"), ("e", "এ  ·  ে", "ek", "kemon"), ("oi", "ঐ  ·  ৈ", "oi", "koi"), ("ou", "ঔ  ·  ৌ", "ou", "gour"),
          ("O", "ও  ·  ো", "Ostad", "tOmar"), ("o", "অ  ·  (কিছু না)", "onek", "kolom"), ("rri", "ঋ  ·  ৃ", "rriShi", "krriShi"), ("A", "অ্যা  ·  ্যা", "bAng", "kAT")]
CONS = [("k", "ক", "kaj"), ("kh", "খ", "khabar"), ("g", "গ", "goru"), ("gh", "ঘ", "ghor"), ("Ng", "ঙ", "biNgo"), ("c", "চ", "cha"), ("ch", "ছ", "chele"), ("j", "জ", "jol"), ("jh", "ঝ", "jhar"),
        ("NG", "ঞ", "miNGa"), ("T", "ট", "Taka"), ("Th", "ঠ", "Thik"), ("D", "ড", "Dim"), ("Dh", "ঢ", "Dhaka"), ("N", "ণ", "goNesh"), ("t", "ত", "tumi"), ("th", "থ", "kotha"),
        ("d", "দ", "dim"), ("dh", "ধ", "dhan"), ("n", "ন", "nam"), ("p", "প", "pani"), ("ph / f", "ফ", "phul"), ("b", "ব", "bari"), ("bh / v", "ভ", "bhat"), ("m", "ম", "ma"),
        ("z", "য", "zaoa"), ("r", "র", "ram"), ("l", "ল", "lal"), ("sh  /  S", "শ", "shobuj"), ("Sh", "ষ", "ShaT"), ("s", "স", "sob"), ("h", "হ", "hat"),
        ("R", "ড়", "baRi"), ("Rh", "ঢ়", "gaRho"), ("y", "য়", "kothay"), ("w", "ও / ্ব", "swadhin"), ("x", "ক্স", "bax"), ("q", "ক", "qaf")]
SIGNS = [("ng", "ং", "bangla"), ("^", "ঁ", "ca^d"), ("H", "ঃ", "duHkh"), ("t``", "ৎ", "bidyut``"), (",,", "্ (হসন্ত)", "k,,ta"), (".", "।", "ami.")]
CONJ = [("kk", "ক্ক"), ("kt", "ক্ত"), ("kkh", "ক্ষ"), ("kSh", "ক্ষ"), ("GG", "জ্ঞ"), ("ngk", "ঙ্ক"), ("ngg", "ঙ্গ"), ("nt", "ন্ত"), ("nd", "ন্দ"), ("ndh", "ন্ধ"), ("nn", "ন্ন"), ("mb", "ম্ব"), ("mp", "ম্প"), ("mm", "ম্ম"),
        ("st", "স্ত"), ("sth", "স্থ"), ("sk", "স্ক"), ("sp", "স্প"), ("shch", "শ্ছ"), ("tt", "ত্ত"), ("tr", "ত্র"), ("pr", "প্র"), ("kr", "ক্র"), ("gr", "গ্র"), ("bl", "ব্ল"), ("ky", "ক্য"), ("ty", "ত্য"), ("dy", "দ্য"), ("sw", "স্ব"), ("rm", "র্ম"), ("rth", "র্থ"), ("nch", "ঞ্ছ"), ("nj", "ঞ্জ"), ("lp", "ল্প")]
FIXES = [("বই", "bo_i", "_ একটি অদৃশ্য বিরতি: o আর i জুড়ে ৈ হওয়া আটকায়", "_ is an invisible break: it stops o + i joining into ৈ"),
         ("কই", "ko_i", "একই নিয়ম", "same"),
         ("দুঃখ (শেষে o)", "duHkho_", "o-র পরে বিরতি দিলে o নিঃশব্দ থাকে", "a break after o keeps it silent"),
         ("খ (শেষে ো ছাড়া)", "kho_", "বিরতির আগের o নিঃশব্দ", "o before a break is silent"),
         ("ক্ত (যুক্ত)", "kt", "পাশাপাশি ব্যঞ্জন নিজে নিজেই জোড়া লাগে", "consonants typed together join automatically"),
         ("ক্ + ত (জোড়া ছাড়া)", "k,,ta", ",, = হসন্ত, তারপর পরের অক্ষর", ",, = hasanta, then the next letter follows"),
         ("তোমার (মাঝখানে ো)", "tOmar", "বড় হাতের O সবসময় ো", "capital O is always ো"),
         ("ঠিক", "Thik", "বড় T = ট, Th = ঠ", "capital T = ট, Th = ঠ"),
         ("ঈশ্বর", "Ishwor", "I = ঈ, sh + w = শ্ব", "I = ঈ, sh + w = শ্ব"),
         ("ড়  ঢ়", "R  Rh", "ড় ঢ় এর সাথে হসন্ত বসে না: poRte = পড়তে", "ড় ঢ় never take a hasanta: poRte = পড়তে")]
WORDS = ["ami", "tumi", "se", "amra", "tara", "ke", "ki", "keno", "kothay", "kokhon", "kivabe", "ekhane", "okhane", "ache", "nei", "hobe", "korbo", "korechi", "jabo", "ashbo", "dekhbo", "bolbo", "lekha", "poRa", "kaj", "bari", "Taka", "dam", "ghonTa", "din", "raat", "shokal", "dupur", "bikel", "ajke", "kal", "ekTu", "onek", "kom", "beshi", "shuvo", "dhonnobad", "kShoma", "sagotom"]
EX = ["ami tumake bhalobashi", "amar sonar bangla", "kemon acho?", "ami bhalo achi", "tomar nam ki?", "Aj amar ma-er jonmodin", "kitab poRte bhalo lage", "dhonnobad", "shikkha sobar odhikar", "20 Taka, 3.5 Taka"]

def banglish_html(bn=None):
    bn = _bn(bn); L = (lambda b, e: b if bn else e); pair = lambda a, b: (a, b)
    ex = lambda w: f"{w} → <span class='b'>{_t(w)}</span>"
    h = [f"<style>{CSS}</style><h1>{L('বাংলিশ: ইংরেজি অক্ষরে লিখুন, বাংলা পান', 'Banglish: type English letters, Bangla appears')}</h1>",
         f"<p class='m'>{L('নিচের সব উদাহরণ ঠিক সেই ইঞ্জিন দিয়েই তৈরি, যা আপনার হয়ে লেখে, তাই ফলাফল নির্ভুল। ছোট আর বড় হাতের অক্ষর আলাদা কী: <b>T</b> = ট, কিন্তু <b>t</b> = ত।', 'Every example below is produced by the same engine that types for you, so the results are exact. Small and capital letters are different keys: <b>T</b> = ট but <b>t</b> = ত.')}</p>"]
    h.append(sec(L("১. স্বরবর্ণ", "1. Vowels")))
    h.append(tbl([L("লিখুন", "Type"), L("একা / শব্দের শুরুতে  ·  ব্যঞ্জনের পরে", "Alone / word start  ·  after a consonant"), L("উদাহরণ ১", "Example 1"), L("উদাহরণ ২", "Example 2")],
                 [[K(k), f"<span class='b'>{b}</span>", ex(e1), ex(e2)] for k, b, e1, e2 in VOWELS], ["16%", "28%", "28%", "28%"]))
    h.append(f"<p class='m'>{L('ছোট <b>o</b>: শব্দের মাঝে নিঃশব্দ (kolom → কলম), এক ব্যঞ্জনের পরে শেষে হলে ো (bhalo → ভালো), শুরুতে অ (onek → অনেক)। বড় <b>O</b> সবসময় ো / ও।', 'Small <b>o</b>: silent inside a word (kolom → কলম), ো at the end after one consonant (bhalo → ভালো), অ at the start (onek → অনেক). Capital <b>O</b> always gives ো / ও.')}</p>")
    h.append(sec(L("২. ব্যঞ্জনবর্ণ", "2. Consonants")))
    half = (len(CONS) + 1) // 2; rows = []
    for i in range(half):
        r = []
        for c in (CONS[i], CONS[i + half] if i + half < len(CONS) else None):
            r += ["", "", ""] if c is None else [K(c[0]), f"<span class='b'>{c[1]}</span>", ex(c[2])]
        rows.append(r)
    hd = [L("লিখুন", "Type"), L("বর্ণ", "Letter"), L("উদাহরণ", "Example")]
    h.append(tbl(hd + hd, rows, ["10%", "8%", "32%", "10%", "8%", "32%"]))
    h.append(sec(L("৩. চিহ্ন ও যতিচিহ্ন", "3. Signs and punctuation")))
    rows = [[K(k), f"<span class='b'>{b}</span>", ex(e)] for k, b, e in SIGNS] + [[K("$"), "<span class='b'>৳</span>", ""], [K("0 1 2 … 9"), "<span class='b'>০ ১ ২ … ৯</span>", ex("2026")]]
    h.append(tbl([L("লিখুন", "Type"), L("ফলাফল", "Result"), L("উদাহরণ", "Example")], rows, ["25%", "25%", "50%"]))
    h.append(sec(L("৪. যুক্তাক্ষর: অক্ষরগুলো পাশাপাশি লিখুন", "4. Conjuncts (juktakkhor): just type the letters together")))
    cells = [[K(a), f"<span class='b'>{_t(a)}</span>"] for a, _ in CONJ]; rows = []
    for i in range(0, len(cells), 4): rows.append(sum(cells[i:i + 4], []) + [""] * (8 - 2 * len(cells[i:i + 4])))
    h.append(tbl(([L("লিখুন", "Type"), L("ফল", "Result")]) * 4, rows))
    h.append(f"<p class='m'>{L('দুটো ব্যঞ্জন জোড়া লাগাতে না চাইলে মাঝে নিঃশব্দ o বসান, অথবা <b>,,</b> চাপুন। যেমন', 'To stop two consonants joining, put a silent o between them or press <b>,,</b>. For example')} {K('k,,ta')} → ক্তা</p>")
    h.append(sec(L("৫. পুরো বাক্য", "5. Whole sentences")))
    rows = []
    for e in EX:
        if " " not in e: rows.append([K(e), f"<span class='b'>{_t(e)}</span>"])
        else: rows.append([K(e), "<span class='b'>" + " ".join(_t(w.rstrip('?,.')) + w[len(w.rstrip('?,.')):].replace('.', '।') for w in e.split()) + "</span>"])
    h.append(tbl([L("লিখুন", "Type"), L("পাবেন", "You get")], rows, ["45%", "55%"]))
    h.append(sec(L("৬. ভুল এলে ঠিক করার উপায়", "6. Fixing a word that came out wrong")))
    h.append(tbl([L("যা চান", "You want"), L("যা লিখবেন", "Type"), L("কারণ", "Why")], [[f"<span class='b'>{w}</span>", f"{K(t_)} → <span class='b'>{_t(t_)}</span>", bw if bn else ew] for w, t_, bw, ew in FIXES], ["24%", "30%", "46%"]))
    h.append(sec(L("৭. দৈনন্দিন শব্দ", "7. Everyday words")))
    cells = [[K(w), f"<span class='b'>{_t(w)}</span>"] for w in WORDS]; rows = []
    for i in range(0, len(cells), 4): rows.append(sum(cells[i:i + 4], []) + [""] * (8 - 2 * len(cells[i:i + 4])))
    h.append(tbl(([L("লিখুন", "Type"), L("ফল", "Result")]) * 4, rows))
    h.append(sec(L("৮. জেনে রাখুন", "8. Good to know")))
    h.append(bullets([L("লেখার সময় অক্ষর বদলাতে থাকে (a → আ, am → আম, ami → আমি)। স্পেস, এন্টার, মাউস ক্লিক বা তীর কী চাপলে শব্দ শেষ হয়। <b>Backspace</b> শেষ ইংরেজি অক্ষর মোছে আর বাংলা নিজে বদলে যায়।", "The letters change while you type (a → আ, then am → আম, ami → আমি). Space, Enter, a mouse click or an arrow key ends the word; <b>Backspace</b> removes the last English letter and the Bangla updates."),
                      L("পুরো শব্দ বড় হাতের অক্ষরে (বা Caps Lock চালু) লিখলে ছোট হাতের ধরে নেয়: AMI → আমি। ট ড ণ ষ লাগলে মিশ্র হাতে লিখুন (aTa, Dhaka)।", "A word typed completely in CAPITALS (or with Caps Lock on) is read as small letters: AMI → আমি. Use mixed case (aTa, Dhaka) when you need ট ড ণ ষ."),
                      L("Ctrl, Alt আর Windows শর্টকাট কখনো ছোঁয়া হয় না। ইংরেজি মোড (টুলবার → ভাষা → English) স্বাভাবিকভাবে লেখে।", "Ctrl, Alt and Windows shortcuts are never touched. English mode (toolbar → Language → English) types normally."),
                      L("অফিসের কাজ: Word, Excel, Outlook, PowerPoint, ব্রাউজার, Notepad আর চ্যাট অ্যাপে লেখে। ইউনিকোড বাংলা ফন্ট বেছে নিন (Nirmala UI, Kalpurush, Noto Sans Bengali, Siyam Rupali)। Excel সূত্র, পাসওয়ার্ড আর ওয়েব ঠিকানায় আগে ইংরেজিতে যান।", "Office work: it types into Word, Excel, Outlook, PowerPoint, browsers, Notepad and chat apps. Choose a Unicode Bangla font (Nirmala UI, Kalpurush, Noto Sans Bengali, Siyam Rupali). In Excel formulas, passwords and web addresses switch to English first."),
                      L("কয়েকটি খুব চালু শব্দ আগে থেকে ঠিক করা আছে: tomar → তোমার, tomake → তোমাকে, bhalobashi → ভালোবাসি, thik → ঠিক, dhonnobad → ধন্যবাদ।", "A few very common words are fixed so they come out right: tomar → তোমার, tomake → তোমাকে, bhalobashi → ভালোবাসি, thik → ঠিক, dhonnobad → ধন্যবাদ.")]))
    return "".join(h)

# ------------------------------------------------------------------ Unicode keyboard guide
KEYNAME = {0x29: "`", 0x2B: "\\"}
def _kc(sc):
    for chars, scs in ROWS:
        if sc in scs: return chars[scs.index(sc)]
    return "?"
# what to press  ->  result  (bn note, en note); keys are the physical English keys, S+ = with Shift, A+ = with Right Alt (AltGr)
BJ_SEQ = [("H  F  S+Q  S+V  F", "বাংলা", "ব, া, ং (Shift+Q), ল (Shift+V), া", "ব, া, ং (Shift+Q), ল (Shift+V), া"),
          ("D  J", "কি", "ি, ে, ৈ আগে চাপুন, তারপর ব্যঞ্জন: পর্দায় কি-ই আসবে", "ি, ে, ৈ come first, then the consonant: the screen shows কি"),
          ("J  S+D", "কী", "ী (Shift+D) ব্যঞ্জনের পরে চাপুন", "ী (Shift+D) comes after the consonant"),
          ("J  S", "কু", "ু ব্যঞ্জনের পরে", "ু after the consonant"),
          ("J  S+S", "কূ", "ূ (Shift+S) ব্যঞ্জনের পরে", "ূ (Shift+S) after the consonant"),
          ("J  A", "কৃ", "ৃ ব্যঞ্জনের পরে", "ৃ after the consonant"),
          ("C  J", "কে", "ে আগে, তারপর ক", "ে first, then ক"),
          ("S+C  J", "কৈ", "ৈ (Shift+C) আগে, তারপর ক", "ৈ (Shift+C) first, then ক"),
          ("C  J  F", "কো", "ে আগে, ক, তারপর া: নিজে নিজে ো হয়ে যায়", "ে, ক, then া: they join into ো by themselves"),
          ("J  Z", "ক্র", "Z = ্র (র-ফলা)", "Z = ্র (ra-phala)"),
          ("J  S+Z", "ক্য", "Shift+Z = ্য (য-ফলা)", "Shift+Z = ্য (ya-phala)"),
          ("J  G  S+N", "ক্ষ", "ব্যঞ্জন + G (হসন্ত) + ব্যঞ্জন = যুক্তাক্ষর", "consonant + G (hasanta) + consonant"),
          ("J  M  S+A", "কর্ম", "ব্যঞ্জন লিখে Shift+A (রেফ): র্ সেটার সামনে বসে (Settings → Typing থেকে বন্ধ করা যায়)", "type the consonant, then Shift+A (reph): র্ goes in front of it (can be turned off in Settings, Typing)"),
          ("S+F  F", "আ", "Shift+F = অ, তারপর া জুড়ে আ", "Shift+F = অ, then া joins into আ"),
          ("A+F", "আ", "স্বতন্ত্র স্বর: A+D = ই, A+S = উ, A+C = এ, A+A = ঋ (A+ মানে ডান Alt)", "independent vowels: AltGr+D = ই, AltGr+S = উ, AltGr+C = এ, AltGr+A = ঋ"),
          ("D", "ই", "শব্দের শুরুতে একা কার পুরো স্বর হয়ে যায়", "a kar alone at the start of a word becomes the whole vowel"),
          ("X  J", "ওক", "X = ও", "X = ও"),
          ("J  S+W", "কয়", "Shift+W = য়", "Shift+W = য়"),
          ("C  S+W", "য়ে", "ফোঁটাওয়ালা য়, ড়, ঢ় এর সাথে ে-কার আগে দিলেও ফোঁটা অক্ষরের সাথেই থাকে", "the dot of য় ড় ঢ় stays with the letter even when ে is typed first")]
OFFICE = [("Word, Excel, PowerPoint, Outlook, ব্রাউজার, Notepad, WhatsApp, Facebook আর Windows-এর প্রায় সব অ্যাপে চলে। ফলাফল আসল ইউনিকোড।", "Works in Word, Excel, PowerPoint, Outlook, browsers, Notepad, WhatsApp, Facebook and every other Windows app. The result is real Unicode."),
          ("ইউনিকোড বাংলা ফন্ট বেছে নিন: Nirmala UI (Windows-এই আছে), Kalpurush, Noto Sans Bengali, Siyam Rupali। SutonnyMJ-এর মতো পুরোনো ফন্টে ইউনিকোড লেখা এলোমেলো দেখায়।", "Pick a Unicode Bangla font: Nirmala UI (comes with Windows), Kalpurush, Noto Sans Bengali, Siyam Rupali. Old fonts such as SutonnyMJ show garbage with Unicode text."),
          ("Excel: ঘরে লেখা স্বাভাবিকভাবে চলে। সূত্র, শিটের নাম আর হিসাবের সংখ্যায় ইংরেজি মোড ব্যবহার করুন। বাংলা অঙ্ক (১২৩) লেখা, সংখ্যা নয়।", "Excel: typing in a cell works normally. Use English mode for formulas, sheet names and numbers you want to calculate with; Bangla digits (১২৩) are text, not numbers."),
          ("পাসওয়ার্ড, ওয়েব ঠিকানা, ফাইলের নাম আর ইমেইলে আগে ইংরেজিতে যান (টুলবার → ভাষা → English, বা ভাষার হটকি)।", "Passwords, web addresses, file names and e-mail addresses: switch to English first (toolbar → Language → English, or the language hotkey)."),
          ("Ctrl, Alt আর Windows শর্টকাট (Ctrl+C, Ctrl+S, Alt+Tab, Win+D) কখনো ছোঁয়া হয় না। বাড়তি স্বরের জন্য AltGr ব্যবহার হয়।", "Ctrl, Alt and Windows shortcuts (Ctrl+C, Ctrl+S, Alt+Tab, Win+D) are never touched. AltGr is used for the extra vowels."),
          ("এক অ্যাপ থেকে আরেক অ্যাপে কপি-পেস্টে লেখা যেমন আছে তেমনই থাকে। একেবারে পুরোনো ANSI সফটওয়্যারে পাঠাতে হলে আগে ইউনিকোড থেকে ANSI কনভার্টারে বদলে নিন।", "Copy and paste between apps keeps the text as it is. To send Bangla to people using very old ANSI-only software, convert it with a Unicode-to-ANSI converter first."),
          ("ভুল হলে Backspace একটি অক্ষর মোছে। Backspace-এর পর অ্যাপ পরের কী-কে নতুন শব্দের শুরু ধরে।", "Mistake? Backspace removes one character. After Backspace the app treats the next key as the start of a new word.")]
KEY_NOTE = {"`": ("চন্দ্রবিন্দু", "Chandrabindu"), "-": ("AltGr সহ: ZWNJ (জোড়া ভাঙা)", "AltGr: ZWNJ (breaks a join)"), "=": ("AltGr সহ: ZWJ (জোড়া লাগানো)", "AltGr: ZWJ (forces a join)"),
            "q": ("Shift = অনুস্বার", "Shift = anusvara"), "w": ("Shift = য়", "Shift = য়"), "a": ("Shift = রেফ (র্)", "Shift = reph (র্)"), "f": ("Shift = অ", "Shift = অ"), "g": ("হসন্ত, Shift = দাঁড়ি (।)", "hasanta, Shift = danda (।)"),
            "z": ("র-ফলা, Shift = য-ফলা", "ra-phala, Shift = ya-phala"), "x": ("Shift = ঔ-কার", "Shift = au-kar"), "c": ("এ-কার, Shift = ঐ-কার", "e-kar, Shift = ai-kar"),
            "d": ("ই-কার, Shift = ঈ-কার", "i-kar, Shift = ii-kar"), "s": ("উ-কার, Shift = ঊ-কার", "u-kar, Shift = uu-kar"), "'": ("খণ্ড ত, Shift = বিসর্গ", "khanda ta, Shift = visarga"), "4": ("Shift বা AltGr = টাকার চিহ্ন", "Shift or AltGr = taka sign"),
            "p": ("ড়, Shift = ঢ়", "ড়, Shift = ঢ়"), "/": ("AltGr সহ: নুকতা (ফোঁটা)", "AltGr: nukta (dot)")}
def bijoy_html(lay_name="bijoy", lay=None, bn=None):
    bn = _bn(bn); L = (lambda b, e: b if bn else e); lay = lay or {}
    names = {"bijoy": L("স্ট্যান্ডার্ড বাংলা (ইউনিকোড)", "Standard Bangla (Unicode)"), "national": L("জাতীয় বাংলা লেআউট (BDS 1738)", "Bangla national layout (BDS 1738)")}
    h = [f"<style>{CSS}</style><h1>{L('কিবোর্ড গাইড', 'Keyboard guide')} – {names.get(lay_name, lay_name)}</h1>",
         f"<p class='m'>{L('প্রতিটি কী কী লেখে, তার পুরো তালিকা। উপরের সারিতে আপনার কিবোর্ডে ছাপা ইংরেজি কী। তালিকায় না থাকা কী স্বাভাবিকভাবে লেখে।', 'Every key and what it types. The first column is the key as printed on your keyboard. Keys that are not listed type normally.')} "
         f"{L('<b>Shift</b> = Shift চেপে, <b>AltGr</b> = ডান Alt চেপে।', '<b>Shift</b> = with Shift, <b>AltGr</b> = with the Right Alt key.')}</p>"]
    rows_name = [L("১. সংখ্যার সারি", "1. Number row"), L("২. উপরের সারি (Q W E R T Y …)", "2. Top row (Q W E R T Y …)"), L("৩. মাঝের সারি (A S D F G …)", "3. Home row (A S D F G …)"), L("৪. নিচের সারি (Z X C V B …)", "4. Bottom row (Z X C V B …)")]
    vis = lambda x: "<span class='m'>–</span>" if not x else (f"<span class='b'>{'ZWNJ' if x == chr(0x200c) else 'ZWJ' if x == chr(0x200d) else x}</span>")
    for r, (chars, scs) in enumerate(ROWS):
        rows = []
        for ch, sc in zip(chars, scs):
            e = lay.get(sc)
            if not e or not any(e): continue
            note = KEY_NOTE.get(ch); rows.append([K(ch.upper() if ch.isalpha() else ch)] + [vis(x) for x in e] + [f"<span class='m'>{note[0] if bn else note[1]}</span>" if note else ""])
        h.append(sec(rows_name[r])); h.append(tbl([L("কী", "Key"), L("সাধারণ", "Plain"), "Shift", "AltGr", "AltGr + Shift", L("মন্তব্য", "Note")], rows, ["9%", "11%", "11%", "11%", "13%", "45%"]))
    if lay_name == "bijoy":
        h.append(sec(L("কীভাবে লিখবেন: উদাহরণ", "How to type: examples"), L("<b>S+</b> = Shift চেপে, <b>A+</b> = ডান Alt (AltGr) চেপে। এখানে ইংরেজি কী-র নাম দেওয়া আছে।", "<b>S+</b> = with Shift, <b>A+</b> = with Right Alt (AltGr). The English key names are used.")))
        h.append(tbl([L("চাপুন", "Press"), L("পাবেন", "You get"), L("ব্যাখ্যা", "Explanation")], [[K(a), f"<span class='b'>{b}</span>", bn_ if bn else en_] for a, b, bn_, en_ in BJ_SEQ], ["26%", "14%", "60%"]))
        h.append(sec(L("মনে রাখার নিয়ম", "Rules to remember")))
        h.append(bullets([L("<b>ি ে ৈ</b> আগে চাপুন, তারপর ব্যঞ্জন (বিজয় বায়ান্ন স্টাইল): ে তারপর ক = কে। পর্দায় ঠিক জায়গাতেই বসে।", "<b>ি ে ৈ</b> come first, then the consonant (Bijoy Bayanno style): ে then ক = কে. They land in the right place on screen."),
                          L("<b>া ী ু ূ ৃ</b> ব্যঞ্জনের পরে চাপুন। ে-র পর ব্যঞ্জন, তারপর া চাপলে ো হয়; ৌ-র জন্য Shift+X।", "<b>া ী ু ূ ৃ</b> come after the consonant. ে, the consonant, then া gives ো; ৌ is Shift+X."),
                          L("শব্দের শুরুতে একা কার পুরো স্বর হয়: ি = ই, ে = এ, ৈ = ঐ। আ লিখতে Shift+F তারপর F।", "A kar alone at the start of a word is the whole vowel: ি = ই, ে = এ, ৈ = ঐ. For আ press Shift+F then F."),
                          L("<b>যুক্তাক্ষর:</b> ব্যঞ্জন, G (হসন্ত), ব্যঞ্জন। র-ফলা Z, য-ফলা Shift+Z।", "<b>Conjuncts:</b> consonant, G (hasanta), consonant. Ra-phala is Z, ya-phala is Shift+Z."),
                          L("<b>রেফ:</b> ব্যঞ্জন লিখে Shift+A চাপুন, র্ তার সামনে বসবে (ম, Shift+A = র্ম; ক ম Shift+A = কর্ম)।", "<b>Reph:</b> type the consonant, then Shift+A, and র্ goes in front of it (ম, Shift+A = র্ম; ক ম Shift+A = কর্ম)."),
                          L("<b>ফোঁটা (নুকতা):</b> য়, ড়, ঢ় এর ফোঁটা সবসময় অক্ষরের সাথে থাকে, আগে ে-কার চাপলেও।", "<b>Dot (nukta):</b> the dot of য় ড় ঢ় always stays with its letter, even when ে is typed first.")]))
    h.append(sec(L("অফিসে ও অন্য অ্যাপে ব্যবহার", "Using it in the office and other apps")))
    h.append(bullets([bn_ if bn else en_ for bn_, en_ in OFFICE]))
    return "".join(h)

class _GuideWindow(QWidget):
    """A guide window with a language switch (বাংলা / English) on top and the tables below."""
    TITLE = ("কিবোর্ড গাইড", "Keyboard guide")
    def __init__(s):
        super().__init__(); s.bn = True; s.setWindowIcon(app_icon()[0]); s.resize(960, 720); s.setStyleSheet("background:#f6f9f7")
        v = QVBoxLayout(s); v.setContentsMargins(14, 10, 14, 10); v.setSpacing(8); top = QHBoxLayout(); top.setSpacing(6)
        s.ttl = QLabel(); s.ttl.setStyleSheet("font-size:15px;font-weight:700;color:#14251a"); top.addWidget(s.ttl); top.addStretch(1)
        s.btns = []
        for code, name in (("bn", "বাংলা"), ("en", "English")):
            b = QPushButton(name); b.setCheckable(True); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setProperty("nolocalize", True); b.clicked.connect(lambda _, c=code: s.set_bn(c == "bn")); top.addWidget(b); s.btns.append((code, b))
        v.addLayout(top); s.view = QTextBrowser(); s.view.setStyleSheet("QTextBrowser{background:#f6f9f7;border:none}"); s.view.setOpenExternalLinks(True); s.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); v.addWidget(s.view, 1); s._look()
    def _look(s):
        for code, b in s.btns:
            on = (code == "bn") == s.bn; b.setChecked(on)
            b.setStyleSheet(f"QPushButton{{border-radius:9px;padding:6px 16px;font-weight:700;border:1px solid #c9d6cd;background:{'#0b7a35' if on else '#ffffff'};color:{'#ffffff' if on else '#14251a'}}}")
        s.setWindowTitle("Bayannor Kontho - " + s.TITLE[0 if s.bn else 1]); s.ttl.setText(s.TITLE[0 if s.bn else 1])
    def set_bn(s, on): s.bn = on; s._look(); s.fill()
    def fill(s): pass
    def showEvent(s, e): s.fill(); super().showEvent(e)

class BanglishGuide(_GuideWindow):
    TITLE = ("বাংলিশ গাইড", "Banglish guide")
    def __init__(s): super().__init__(); s.fill()
    def fill(s): sb = s.view.verticalScrollBar().value(); s.view.setHtml(banglish_html(s.bn)); s.view.verticalScrollBar().setValue(sb)

class BijoyGuide(_GuideWindow):
    def __init__(s, cfg=None): s.cfg = cfg or {}; super().__init__(); s.fill()
    def fill(s):
        name = s.cfg.get("layout", "bijoy"); sb = s.view.verticalScrollBar().value()
        s.view.setHtml(bijoy_html(name, effective(os.path.join(DATA, "layout.json"), name), s.bn)); s.view.verticalScrollBar().setValue(sb)


# ------------------------------------------------------------------ the keyboard picture (like a printed key chart)
class KeyboardView(QWidget):
    """Draws the keyboard: big letter = plain key, red = Shift, grey bottom-left = AltGr, grey top-left = AltGr+Shift, tiny = the English key."""
    OFFS = [0.0, 0.5, 0.75, 1.25]
    def __init__(s, cfg=None):
        super().__init__(); s.cfg = cfg or {}; s.setMinimumHeight(250); s.lay = {}; s.reload()
    def reload(s): s.lay = effective(os.path.join(DATA, "layout.json"), s.cfg.get("layout", "bijoy")); s.update()
    def hasHeightForWidth(s): return True
    def heightForWidth(s, w): return int((w - 20) / 14.2 * 4 + 52)
    def resizeEvent(s, e): s.setMinimumHeight(s.heightForWidth(s.width())); super().resizeEvent(e)
    def sizeHint(s): return QSize(700, s.heightForWidth(700))
    def paintEvent(s, e):
        from PyQt6.QtGui import QFontMetricsF
        p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); W = s.width(); u = (W - 20) / 14.2; g = u * 0.06
        p.setBrush(QColor("#2f5d3a")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(QRectF(0, 0, W, 4 * u + 46), 12, 12)
        def put(rc, txt, size, color, align, bold=False):
            if not txt: return
            p.setPen(color); p.setFont(font(SANS, size, bold)); p.drawText(rc, align | Qt.AlignmentFlag.AlignVCenter, {"\u200c": "ZWNJ", "\u200d": "ZWJ"}.get(txt, txt))
        for r, (chars, scs) in enumerate(ROWS):
            x0 = 12 + s.OFFS[r] * u; y = 12 + r * u
            for i, (ch, sc) in enumerate(zip(chars, scs)):
                rc = QRectF(x0 + i * u, y, u - g, u - g); p.setBrush(QColor("#ffffff")); p.setPen(QPen(QColor("#c9d4cc"), 1)); p.drawRoundedRect(rc, 6, 6)
                n, sh, a3, a4 = s.lay.get(sc, ("", "", "", ""))
                put(QRectF(rc.x() + 3, rc.y() + 2, rc.width() * 0.36, rc.height() * 0.3), ch.upper() if ch.isalpha() else ch, max(7, u * 0.14), QColor("#9aa9a0"), Qt.AlignmentFlag.AlignLeft)
                put(QRectF(rc.x() + rc.width() * 0.36, rc.y() + 2, rc.width() * 0.60, rc.height() * 0.42), sh, u * 0.30, QColor("#c1272d"), Qt.AlignmentFlag.AlignRight, True)
                put(QRectF(rc.x() + rc.width() * 0.34, rc.y() + rc.height() * 0.42, rc.width() * 0.62, rc.height() * 0.54), n, u * 0.38, QColor("#14251a"), Qt.AlignmentFlag.AlignRight, True)
                put(QRectF(rc.x() + 3, rc.y() + rc.height() * 0.55, rc.width() * 0.40, rc.height() * 0.4), a3, u * 0.24, QColor("#5d6f63"), Qt.AlignmentFlag.AlignLeft)
                put(QRectF(rc.x() + 3, rc.y() + rc.height() * 0.22, rc.width() * 0.40, rc.height() * 0.3), a4, u * 0.22, QColor("#8a9a8e"), Qt.AlignmentFlag.AlignLeft)
        p.setFont(font(SANS, max(8, u * 0.17))); ly = 12 + 4 * u + 6
        for x, col, txt in ((12, "#14251a", "Big = plain key"), (12 + u * 2.6, "#c1272d", "Red = Shift"), (12 + u * 4.8, "#5d6f63", "Grey, bottom left = Right Alt (AltGr)"), (12 + u * 9.4, "#8a9a8e", "Light grey, upper left = AltGr + Shift")):
            p.setPen(QColor("#ffffff") if col == "#14251a" else QColor(col).lighter(210)); p.drawText(QRectF(x, ly, u * 5, u * 0.3), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, txt)
