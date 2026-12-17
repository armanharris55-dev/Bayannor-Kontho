"""Which features everybody can use, and which still say "Coming soon".
Order of truth: (1) an unlocked admin sees everything; (2) otherwise the flags the admin published (downloaded now and then, kept for offline);
(3) otherwise the built-in choice below. Edit PUBLIC_AT_FIRST to change what a fresh build shows."""
import json, os, time
from .settings import DATA

# id, English name, Bangla name, shown to everybody at first?
FEATURES = [
    ("voice_mode", "Voice mode (speak to type)", "ভয়েস মোড (বলে টাইপ)", False),
    ("voice_commands", "Voice commands", "ভয়েস কমান্ড", False),
    ("voice_translate", "Translate my voice", "কণ্ঠ অনুবাদ", False),
    ("translator_pad", "Translator pad", "অনুবাদ প্যাড", True),
    ("history", "History", "ইতিহাস", True),
    ("spoken_prompts", "Spoken replies (\"Yes, go ahead\")", "কণ্ঠে সাড়া (\"জি বলুন\")", True),
]
DEFAULTS = {f[0]: f[3] for f in FEATURES}
CACHE = os.path.join(DATA, "flags.json")
_mem = {"t": 0.0, "flags": None}

def _remote():
    """Flags the admin published, as last downloaded ({} when never)."""
    if _mem["flags"] is not None and time.time() - _mem["t"] < 20: return _mem["flags"]
    try:
        with open(CACHE, encoding="utf-8") as f: d = json.load(f)
        fl = {k: bool(v) for k, v in (d.get("flags") or {}).items() if k in DEFAULTS}
    except Exception: fl = {}
    _mem["flags"], _mem["t"] = fl, time.time(); return fl

def save_remote(flags):
    """Keep the downloaded flags for next time (and for when there is no internet)."""
    clean = {k: bool(v) for k, v in (flags or {}).items() if k in DEFAULTS}
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f: json.dump({"flags": clean, "saved": int(time.time())}, f)
    except OSError: pass
    _mem["flags"], _mem["t"] = clean, time.time()

def public(fid):
    """What a normal user sees (no admin)."""
    r = _remote(); return r[fid] if fid in r else DEFAULTS.get(fid, True)

def on(fid):
    from . import admin
    return True if admin.unlocked() else public(fid)

def name(fid, bn=False):
    for f in FEATURES:
        if f[0] == fid: return f[2] if bn else f[1]
    return fid
