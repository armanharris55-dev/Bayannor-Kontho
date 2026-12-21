from .phonetic import transliterate
SWAPS = (("t","T"),("d","D"),("n","N"),("s","sh"),("r","R"),("i","I"),("u","U"),("o","O"),("c","ch"),("j","z"))
def candidates(word, limit=5):
    """Main spelling first, then near spellings (one sound changed)."""
    if not word: return []
    out = [transliterate(word)]
    for a, b in SWAPS:
        i = word.rfind(a)
        if i < 0: continue
        w = transliterate(word[:i] + b + word[i + len(a):])
        if w not in out: out.append(w)
    return out[:limit]
