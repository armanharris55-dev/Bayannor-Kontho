import os
from PyQt6.QtCore import Qt, QRectF, QRect, QSize
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import QWidget, QTextBrowser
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
            "Bijoy order: type ি ে ৈ before the consonant. Conjunct = consonant + ্ (the G key) + consonant. Reph = Shift+A (র্) before the consonant. A kar at the start of a word becomes the whole vowel (ি = ই). "
            "Ctrl and Alt shortcuts are never touched. Want a key somewhere else? Settings, Typing, Edit the key layout file.")


# ------------------------------------------------------------------ Banglish guide (what to type for every letter)
def _t(w):
    from ..keyboard.phonetic import transliterate
    return transliterate(w)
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
FIXES = [("বই", "bo_i", "_ is an invisible break: it stops o + i joining into ৈ"), ("কই", "ko_i", "same"), ("দুঃখ (o at the end)", "duHkho_", "a break after o keeps it silent"), ("খ (no ো at the end)", "kho_", "o before a break is silent"),
         ("ক্ত (joined)", "kt", "consonants typed together join automatically"), ("ক্ + ত (not joined)", "k,,ta", ",, = hasanta, then the next letter follows"), ("তোমার (o = ো in the middle)", "tOmar", "capital O is always ো"), ("ঠিক", "Thik", "capital T = ট, Th = ঠ"),
         ("ঈশ্বর", "Ishwor", "I = ঈ, sh + w = শ্ব"), ("ড়  ঢ়", "R  Rh", "ড় ঢ় never take a hasanta: poRte = পড়তে")]
WORDS = ["ami", "tumi", "se", "amra", "tara", "ke", "ki", "keno", "kothay", "kokhon", "kivabe", "ekhane", "okhane", "ache", "nei", "hobe", "korbo", "korechi", "jabo", "ashbo", "dekhbo", "bolbo", "lekha", "poRa", "kaj", "bari", "Taka", "dam", "ghonTa", "din", "raat", "shokal", "dupur", "bikel", "ajke", "kal", "ekTu", "onek", "kom", "beshi", "shuvo", "dhonnobad", "kShoma", "sagotom"]
EX = ["ami tumake bhalobashi", "amar sonar bangla", "kemon acho?", "ami bhalo achi", "tomar nam ki?", "Aj amar ma-er jonmodin", "kitab poRte bhalo lage", "dhonnobad", "shikkha sobar odhikar", "20 Taka, 3.5 Taka"]
def banglish_html():
    css = "body{font-family:'Segoe UI','Nirmala UI',sans-serif;color:#14251a;background:#f6f9f7} h1{font-size:20px;margin:0 0 4px} h2{font-size:15px;color:#0b7a35;margin:18px 0 6px;border-bottom:1px solid #d5ded8} td,th{padding:4px 14px 4px 0;font-size:13px;text-align:left} th{color:#5d6f63;font-weight:600} .b{font-size:17px;font-weight:700} .k{font-family:Consolas,monospace;font-weight:700;background:#e7f4eb;padding:1px 6px} .m{color:#5d6f63;font-size:12px}"
    h = [f"<style>{css}</style><h1>Banglish: type English letters, Bangla appears</h1><div class='m'>Everything below is produced by the same engine that types for you, so the examples are exact. Small and capital letters are different keys: <b>T</b> = ট but <b>t</b> = ত.</div>"]
    h.append("<h2>1. Vowels</h2><table><tr><th>Type</th><th>Alone / at word start · after a consonant</th><th>Example</th><th>Example</th></tr>")
    for k, bn, e1, e2 in VOWELS: h.append(f"<tr><td><span class='k'>{k}</span></td><td class='b'>{bn}</td><td>{e1} → <span class='b'>{_t(e1)}</span></td><td>{e2} → <span class='b'>{_t(e2)}</span></td></tr>")
    h.append("</table><div class='m'>Small <b>o</b>: silent inside a word (kolom → কলম), ো at the end after one consonant (bhalo → ভালো), অ at the start (onek → অনেক). Capital <b>O</b> always gives ো / ও.</div>")
    h.append("<h2>2. Consonants</h2><table><tr><th>Type</th><th>Letter</th><th>Example</th><th>Type</th><th>Letter</th><th>Example</th></tr>"); half = (len(CONS) + 1) // 2
    for i in range(half):
        row = ""
        for c in (CONS[i], CONS[i + half] if i + half < len(CONS) else None):
            row += "<td></td><td></td><td></td>" if c is None else f"<td><span class='k'>{c[0]}</span></td><td class='b'>{c[1]}</td><td>{c[2]} → <span class='b'>{_t(c[2])}</span></td>"
        h.append(f"<tr>{row}</tr>")
    h.append("</table>")
    h.append("<h2>3. Signs and punctuation</h2><table><tr><th>Type</th><th>Result</th><th>Example</th></tr>")
    for k, bn, e in SIGNS: h.append(f"<tr><td><span class='k'>{k}</span></td><td class='b'>{bn}</td><td>{e} → <span class='b'>{_t(e)}</span></td></tr>")
    h.append("<tr><td><span class='k'>$</span></td><td class='b'>৳</td><td></td></tr><tr><td><span class='k'>0 1 2 … 9</span></td><td class='b'>০ ১ ২ … ৯</td><td>2026 → <span class='b'>২০২৬</span></td></tr></table>")
    h.append("<h2>4. Conjuncts (juktakkhor): just type the letters together</h2><table>")
    cells = [f"<td><span class='k'>{a}</span></td><td class='b'>{_t(a)}</td>" for a, _ in CONJ]
    for i in range(0, len(cells), 4): h.append("<tr>" + "".join(cells[i:i + 4]) + "</tr>")
    h.append("</table><div class='m'>To stop two consonants joining, put a silent o between them or press <b>,,</b>: e.g. <span class='k'>k,,ta</span> → ক্তা.</div>")
    h.append("<h2>5. Whole words</h2><table>")
    for e in EX: h.append(f"<tr><td><span class='k'>{e}</span></td><td class='b'>{_t(e)}</td></tr>" if " " not in e else f"<tr><td colspan='2'>{e} &nbsp;→&nbsp; <span class='b'>{' '.join(_t(w.rstrip('?,.')) + w[len(w.rstrip('?,.')):].replace('.', '।') for w in e.split())}</span></td></tr>")
    h.append("</table><h2>6. Fixing a word that came out wrong</h2><table><tr><th>You want</th><th>Type</th><th>Why</th></tr>")
    for want, typed, why in FIXES: h.append(f"<tr><td class='b'>{want}</td><td><span class='k'>{typed}</span> → <span class='b'>{_t(typed)}</span></td><td class='m'>{why}</td></tr>")
    h.append("</table><h2>7. Everyday words</h2><table>"); cells = [f"<td><span class='k'>{w}</span></td><td class='b'>{_t(w)}</td>" for w in WORDS]
    for i in range(0, len(cells), 4): h.append("<tr>" + "".join(cells[i:i + 4]) + "</tr>")
    h.append("</table><h2>8. Good to know</h2><ul class='m'><li>The letters change while you type (a → আ, then am → আম, ami → আমি). Space, Enter, a mouse click or an arrow key ends the word; <b>Backspace</b> removes the last English letter and the Bangla updates.</li>"
             "<li>A word typed completely in CAPITALS (or with Caps Lock on) is read as small letters: AMI → আমি. Use mixed case (aTa, Dhaka) when you need ট ড ণ ষ.</li>"
             "<li>Ctrl, Alt and Windows shortcuts are never touched. English mode (toolbar → Language → English) types normally.</li>"
             "<li>Office work: it types into Word, Excel, Outlook, PowerPoint, browsers, Notepad and chat apps. Choose a Unicode Bangla font (Nirmala UI, Kalpurush, Noto Sans Bengali, Siyam Rupali). In Excel formulas, passwords and web addresses switch to English first (toolbar → Language → English, or your language hotkey).</li>"
             "<li>A few very common words are fixed so they come out right: tomar → তোমার, tomake → তোমাকে, bhalobashi → ভালোবাসি, thik → ঠিক, dhonnobad → ধন্যবাদ.</li></ul>")
    return "".join(h)
class BanglishGuide(QTextBrowser):
    def __init__(s):
        super().__init__(); s.setWindowTitle("Bayannor Kontho - Banglish guide"); s.setWindowIcon(app_icon()[0]); s.resize(900, 640); s.setHtml(banglish_html())
    def showEvent(s, e): s.setHtml(banglish_html()); super().showEvent(e)


# ------------------------------------------------------------------ Bijoy / Unicode keyboard guide
KEYNAME = {0x29: "`", 0x2B: "\\"}
def _kc(sc):
    for chars, scs in ROWS:
        if sc in scs: return chars[scs.index(sc)]
    return "?"
BJ_SEQ = [("H  F  ⇧Q  V  F", "বাংলা", "ব া ং ল া – ⇧ = Shift"), ("D  J", "কি", "ি is typed BEFORE the consonant (as in Bijoy)"), ("J  ⇧D", "কী", "ী (Shift+D) is typed after"), ("C  J  F", "কো", "ে + ক + া join into ো"),
          ("J  Z", "ক্র", "Z = ্র (ra-phala)"), ("J  ⇧Z", "ক্য", "Shift+Z = ্য (ya-phala)"), ("J  G  ⇧N", "ক্ষ", "consonant + G (hasanta) + consonant"), ("J  ⇧A  M", "কর্ম", "Shift+A = র্ (reph) is typed before the consonant it sits on"),
          ("⇧F  F", "আ", "Shift+F = অ, then া joins into আ"), ("AltGr+F", "আ", "independent vowels: AltGr+D = ই, AltGr+S = উ, AltGr+C = এ, AltGr+A = ঋ"), ("D", "ই", "a kar alone at the start of a word becomes the whole vowel"), ("X  J", "ওক", "X = ও"),
          ("J  ⇧F", "কঅ", "Shift+F = অ"), ("J  ⇧W", "কয়", "Shift+W = য়")]
OFFICE = ["Works in Word, Excel, PowerPoint, Outlook, browsers, Notepad, WhatsApp, Facebook and every other Windows app. The result is real Unicode, not ANSI Bijoy.",
          "Pick a Unicode Bangla font: Nirmala UI (comes with Windows), Kalpurush, Noto Sans Bengali, Siyam Rupali. Old fonts such as SutonnyMJ show garbage with Unicode text.",
          "Excel: typing in a cell works normally. Use English mode for formulas, sheet names and numbers you want to calculate with; Bangla digits (১২৩) are text, not numbers.",
          "Passwords, web addresses, file names and e-mail addresses: switch to English first (toolbar → Language → English, or the language hotkey).",
          "Ctrl, Alt and Windows shortcuts (Ctrl+C, Ctrl+S, Alt+Tab, Win+D) are never touched. AltGr is used for the extra vowels.",
          "Copy and paste between apps keeps the text as it is. To send Bangla to people using old Bijoy ANSI software, convert it with a Unicode-to-ANSI converter first.",
          "Mistake? Backspace removes one character. After Backspace the app starts a new word, so type the kar again before the consonant."]
def bijoy_html(lay_name="bijoy", lay=None):
    css = "body{font-family:'Segoe UI','Nirmala UI',sans-serif;color:#14251a;background:#f6f9f7} h1{font-size:20px;margin:0 0 4px} h2{font-size:15px;color:#0b7a35;margin:18px 0 6px;border-bottom:1px solid #d5ded8} td,th{padding:4px 16px 4px 0;font-size:13px;text-align:left} th{color:#5d6f63;font-weight:600} .b{font-size:18px;font-weight:700} .k{font-family:Consolas,monospace;font-weight:700;background:#e7f4eb;padding:1px 6px} .m{color:#5d6f63;font-size:12px}"
    names = {"bijoy": "Bijoy 52 (Unicode)", "national": "Bangla national layout (BDS 1738)"}
    h = [f"<style>{css}</style><h1>{names.get(lay_name, lay_name)} – what every key types</h1><div class='m'>Left to right: the key as printed on your keyboard, plain, with Shift, with Right Alt (AltGr), with AltGr + Shift. Keys that are not listed type normally.</div>"]
    rows = ["Number row", "Top row (Q W E R T Y …)", "Home row (A S D F G …)", "Bottom row (Z X C V B …)"]
    for r, (chars, scs) in enumerate(ROWS):
        h.append(f"<h2>{rows[r]}</h2><table><tr><th>Key</th><th>Plain</th><th>Shift</th><th>AltGr</th><th>AltGr + Shift</th></tr>")
        for ch, sc in zip(chars, scs):
            e = lay.get(sc)
            if not e or not any(e): continue
            vis = lambda x: "<span class='m'>–</span>" if not x else (f"<span class='b'>{'ZWNJ' if x == chr(0x200c) else 'ZWJ' if x == chr(0x200d) else x}</span>")
            h.append(f"<tr><td><span class='k'>{ch.upper() if ch.isalpha() else ch}</span></td>" + "".join(f"<td>{vis(x)}</td>" for x in e) + "</tr>")
        h.append("</table>")
    if lay_name == "bijoy":
        h.append("<h2>How to type (Bijoy order)</h2><table><tr><th>Press</th><th>You get</th><th>Note</th></tr>")
        for a, b, n in BJ_SEQ: h.append(f"<tr><td><span class='k'>{a}</span></td><td class='b'>{b}</td><td class='m'>{n}</td></tr>")
        h.append("</table><div class='m'>Kar order: ি ে ৈ are typed BEFORE the consonant (visual order, like Bijoy); া ী ু ূ ৃ ো are typed after. If you prefer Unicode order, change it in Settings → Typing → Kar typing order.</div>")
    h.append("<h2>Using it in the office</h2><ul class='m'>" + "".join(f"<li>{t}</li>" for t in OFFICE) + "</ul>")
    return "".join(h)
class BijoyGuide(QTextBrowser):
    def __init__(s, cfg=None):
        super().__init__(); s.cfg = cfg or {}; s.setWindowTitle("Bayannor Kontho - Keyboard guide"); s.setWindowIcon(app_icon()[0]); s.resize(900, 680)
    def showEvent(s, e):
        name = s.cfg.get("layout", "bijoy"); s.setHtml(bijoy_html(name, effective(os.path.join(DATA, "layout.json"), name))); super().showEvent(e)


# ------------------------------------------------------------------ the keyboard picture (like the printed Bijoy chart)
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
