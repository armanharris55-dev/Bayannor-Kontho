"""Dictation / translation history (kept on this PC only): %APPDATA%\\Bayannor Kontho\\history.json"""
import json, os, threading, time
from . import settings
_lock = threading.Lock(); MAX = 300
PATH = os.path.join(settings.DATA, "history.json")

def load():
    try:
        with open(PATH, encoding="utf-8") as f: return json.load(f)
    except Exception: return []

def add(kind, text, orig="", src="", tgt=""):
    """kind: voice | voice+translate | selection+translate"""
    with _lock:
        h = load(); h.append({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": kind, "text": text, "orig": orig, "src": src, "tgt": tgt})
        h = h[-MAX:]
        try:
            os.makedirs(settings.DATA, exist_ok=True)
            with open(PATH + ".tmp", "w", encoding="utf-8") as f: json.dump(h, f, ensure_ascii=False, indent=1)
            os.replace(PATH + ".tmp", PATH)
        except Exception: pass

def clear():
    with _lock:
        try: os.remove(PATH)
        except Exception: pass
