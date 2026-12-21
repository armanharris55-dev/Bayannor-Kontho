from .phonetic import transliterate
SWAPS = (("t","T"),("d","D"),("n","N"),("s","sh"),("r","R"),("i","I"),("u","U"),("o","O"),("c","ch"),("j","z"))
COMMON = dict(p.split(":") for p in ("facebook:ফেসবুক google:গুগল youtube:ইউটিউব whatsapp:হোয়াটসঅ্যাপ mobile:মোবাইল computer:কম্পিউটার "
    "online:অনলাইন order:অর্ডার delivery:ডেলিভারি payment:পেমেন্ট price:প্রাইস offer:অফার product:প্রোডাক্ট message:মেসেজ number:নাম্বার").split())

def candidates(word, shortcuts=None, limit=6):
    """Main spelling first, then near spellings (one sound changed)."""
    if not word: return []
    out = [transliterate(word)]
    for a, b in SWAPS:
        i = word.rfind(a)
        if i < 0: continue
        w = transliterate(word[:i] + b + word[i + len(a):])
        if w not in out: out.append(w)
    known = COMMON.get(word.lower())
    if known and known not in out: out.insert(1, known)
    mine = (shortcuts or {}).get(word.lower())
    for n, x in enumerate([mine] if isinstance(mine, str) else mine or []):
        if x not in out: out.insert(1 + n, x)                         # the person's own words for these letters (up to 7)
    limit = max(limit, len([mine] if isinstance(mine, str) else mine or []) + 2)
    out = out[:limit - 1]
    if word not in out: out.append(word)                              # the English spelling, no language switch needed
    return out
