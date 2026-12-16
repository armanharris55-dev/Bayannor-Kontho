"""Banglish (phonetic) typing: you type English letters, Bangla appears.  ami -> আমি,  bangla -> বাংলা,  kothay -> কথায়.
transliterate(word) turns the Latin letters typed since the last space into Bangla. The hook re-types only what changed.
Rules (Avro-like):  o inside a word is silent (kolom -> কলম), at the end of a word it is ো (bhalo -> ভালো), O always gives ো/ও.
Capital letters: T Th D Dh N S Sh R Rh Y give ট ঠ ড ঢ ণ শ ষ ড় ঢ় য়.  A = অ্যা (kAt -> ক্যাট).  A word typed fully in CAPITALS is read as small letters (AMI -> আমি).
ng = ং, Ng = ঙ, NG = ঞ, ngk/ngg = ঙ্ক/ঙ্গ, kkh = ক্ষ, GG = জ্ঞ, ^ = ঁ, H = ঃ, t`` = ৎ, _ = invisible break (bo_i = বই), ,, = ্ (hasanta), $ = ৳, rri = ঋ/ৃ."""
HAS = "্"
BN_DIGITS = "০১২৩৪৫৬৭৮৯"
def _vow(i, k): return ("V", (i, k))
# (pattern, kind, value): C consonant, V vowel (independent, kar), M sign that ends a syllable, L literal, B invisible break
_T = [
    ("kkh", "C", "ক্ষ"), ("kh", "C", "খ"), ("k", "C", "ক"), ("q", "C", "ক"), ("x", "C", "ক্স"),
    ("ngkh", "C", "ঙ্খ"), ("ngk", "C", "ঙ্ক"), ("nggh", "C", "ঙ্ঘ"), ("ngg", "C", "ঙ্গ"), ("Ng", "C", "ঙ"), ("NG", "C", "ঞ"), ("ng", "M", "ং"),
    ("gh", "C", "ঘ"), ("g", "C", "গ"), ("GG", "C", "জ্ঞ"),
    ("njh", "C", "ঞ্ঝ"), ("nch", "C", "ঞ্ছ"), ("nc", "C", "ঞ্চ"), ("nj", "C", "ঞ্জ"),
    ("chh", "C", "ছ"), ("ch", "C", "ছ"), ("c", "C", "চ"), ("jh", "C", "ঝ"), ("j", "C", "জ"), ("J", "C", "জ"),
    ("Th", "C", "ঠ"), ("T", "C", "ট"), ("Dh", "C", "ঢ"), ("D", "C", "ড"), ("N", "C", "ণ"),
    ("th", "C", "থ"), ("t``", "M", "ৎ"), ("t", "C", "ত"), ("dh", "C", "ধ"), ("d", "C", "দ"), ("n", "C", "ন"),
    ("ph", "C", "ফ"), ("f", "C", "ফ"), ("p", "C", "প"), ("bh", "C", "ভ"), ("v", "C", "ভ"), ("b", "C", "ব"), ("m", "C", "ম"),
    ("z", "C", "য"), ("Sh", "C", "ষ"), ("sh", "C", "শ"), ("S", "C", "শ"), ("s", "C", "স"), ("h", "C", "হ"),
    ("Rh", "C", "ঢ়"), ("R", "C", "ড়"), ("r", "C", "র"), ("l", "C", "ল"), ("Y", "C", "য়"),
    ("y", "Y", ""), ("w", "W", ""),
    ("rri", "V", ("ঋ", "ৃ")), ("oi", "V", ("ঐ", "ৈ")), ("OI", "V", ("ঐ", "ৈ")), ("ou", "V", ("ঔ", "ৌ")), ("OU", "V", ("ঔ", "ৌ")),
    ("aa", "V", ("আ", "া")), ("a", "V", ("আ", "া")), ("ii", "V", ("ঈ", "ী")), ("ee", "V", ("ঈ", "ী")), ("I", "V", ("ঈ", "ী")), ("i", "V", ("ই", "ি")),
    ("uu", "V", ("ঊ", "ূ")), ("oo", "V", ("উ", "ু")), ("U", "V", ("ঊ", "ূ")), ("u", "V", ("উ", "ু")), ("e", "V", ("এ", "ে")), ("E", "V", ("এ", "ে")),
    ("A", "V", ("অ্যা", "্যা")), ("O", "V", ("ও", "ো")), ("o", "O", ""),
    ("^", "M", "ঁ"), ("H", "M", "ঃ"), (",,", "H", HAS), ("$", "L", "৳"), ("_", "B", ""),
]
_BY = {}
for p, k, v in _T: _BY.setdefault(p[0], []).append((p, k, v))
for c in _BY: _BY[c].sort(key=lambda t: -len(t[0]))

def _tokens(w):
    out, i = [], 0
    while i < len(w):
        for p, k, v in _BY.get(w[i], ()):
            if w.startswith(p, i): out.append((k, v)); i += len(p); break
        else:
            lo = w[i].lower()
            if lo != w[i] and lo in _BY:                       # a capital with no special meaning = the small letter
                w = w[:i] + lo + w[i + 1:]; continue
            ch = w[i]; out.append(("L", BN_DIGITS[int(ch)] if ch.isdigit() and ch.isascii() else ch)); i += 1
    return out

COMMON = {"tomar": "তোমার", "tomake": "তোমাকে", "tomra": "তোমরা", "tomader": "তোমাদের", "bhalobasi": "ভালোবাসি", "bhalobashi": "ভালোবাসি", "bhalobashe": "ভালোবাসে", "bhalobasha": "ভালোবাসা",
          "valobasi": "ভালোবাসি", "valobasha": "ভালোবাসা", "valo": "ভালো", "thik": "ঠিক", "dhonnobad": "ধন্যবাদ", "dhonnyobad": "ধন্যবাদ", "ekhon": "এখন"}
def transliterate(word):
    if word.lower() in COMMON: return COMMON[word.lower()]                              # a few very common words whose spelling the rules cannot guess
    letters = [c for c in word if c.isalpha()]
    if len(letters) >= 2 and all(c.isupper() for c in letters): word = word.lower()      # CAPS LOCK typing: AMI -> ami
    elif word[:1] == "A": word = "a" + word[1:]                                          # Ami -> আমি
    toks = _tokens(word)
    for n, (k, v) in enumerate(toks):                                                    # ng before a vowel is the letter ঙ (ngo), otherwise ং (bangla)
        if (k, v) == ("M", "ং") and n + 1 < len(toks) and toks[n + 1][0] in ("V", "O"): toks[n] = ("C", "ঙ")
    res, pc, cc, nj = [], False, 0, False                                                           # pc: last thing written is a bare consonant; cc: consonants in that cluster
    for n, (k, v) in enumerate(toks):
        last = n == len(toks) - 1
        if k == "C": res.append((HAS if pc and not nj else "") + v); pc = True; cc = (cc if cc else 0) + (2 if HAS in v else 1); nj = v in ("ড়", "ঢ়", "য়")      # ড় ঢ় য় never take a hasanta
        elif k == "Y": res.append("্য" if pc and not nj else "য়"); cc = cc + 1 if pc else 1; nj = not (pc and not nj); pc = True
        elif k == "W":
            if pc: res.append("্ব"); cc += 1
            else: res.append("ও"); pc = False
        elif k == "V":
            ind, kar = v; res.append(kar if pc else ind); pc = False; cc = 0
        elif k == "O":
            if pc:
                if last and cc == 1: res.append("ো")                                     # bhalo -> ভালো  (after a single consonant, at the end)
                pc = False; cc = 0
            elif res and toks[n - 1][0] in ("V", "C", "Y", "W"): res.append("ও"); cc = 0   # a vowel before it: ও
            elif res and toks[n - 1][0] == "M": pc = False
            else: res.append("অ"); cc = 0
        elif k == "B": pc = False; cc = 0; nj = False                                    # _ = invisible break: bo_i = বই, kho_ = খ
        else: res.append(v); pc = False; cc = 0                                          # M, H and L
    return "".join(res)
