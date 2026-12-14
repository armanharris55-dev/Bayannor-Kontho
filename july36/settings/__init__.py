"""Paths, config file, log, autostart."""
import json, os, sys, time, traceback
from .. import APP_NAME

IS_WIN = sys.platform == "win32"
BASE = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(getattr(sys, "_MEIPASS", BASE), "assets")
if not os.path.isdir(ASSETS): ASSETS = os.path.join(BASE, "assets")
_ROOT = os.getenv("APPDATA") or os.path.expanduser("~")
DATA = os.path.join(_ROOT, APP_NAME)
LEGACY = [os.path.join(_ROOT, "Kotha"), os.path.join(_ROOT, "Katha")]       # earlier test builds: models downloaded there are re-used
CFG = os.path.join(DATA, "config.json")
LOGF = os.path.join(DATA, "log.txt")
MODEL_DIRS = [os.path.join(DATA, "models")] + [os.path.join(l, "models") for l in LEGACY] + [os.path.join(BASE, "models")]

DEFAULTS = {
    "lang": "uni",                 # "uni" = Unicode Bangla, "en" = English
    "ptt": "lalt",                 # push-to-talk chord
    "hk_lang": "ctrl+shift+l",     # switch language
    "hk_translate": "ctrl+shift+t",  # translate the selected text
    "mic": "",                     # input device name ("" = Windows default)
    "model_en": "small",           # small | medium (English / other-language speech)
    "device": "auto",              # auto | cpu | cuda
    "autostart": True, "first_run": True, "splash": True,
    "pos": None, "collapsed": False, "ui_scale": 90,
    "autohide": True, "hide_after": 4, "collapse_after": 6,   # toolbar: fade to a watermark after N s idle, collapse to the logo N s later (0 = never)
    "mode": "",                    # "cloud" = Gemini API, "offline" = everything on this computer (no internet used); "" = decide on first start
    "auto_install": True,          # at start-up: download and install a new version by itself
    "gemini_key": "", "gemini_voice": True, "gemini_translate": True, "gemini_model": "",   # optional free Gemini API key (Google AI Studio)
    "ui_lang": "", "sounds": True,   # app language: "" = ask / follow Windows, "en", "bn"; soft sounds when recording starts and ends
    "layout": "bijoy",             # bijoy | national
    "tr_from": "bn", "tr_to": "en", "tr_voice": False, "tr_selection": "auto", "tr_chip": True, "tr_online": True,
    "auto_update": True, "skip_version": "", "last_update_check": 0,
    "auto_punct": True, "tr_select": "button", "card_w": 500, "card_h": 0, "auto_download": True, "prefer_headset": True, "kar_order": "visual",
}

def _dpapi(data, protect):
    """Windows DPAPI: only this Windows user can decrypt."""
    import ctypes
    from ctypes import wintypes
    class BLOB(ctypes.Structure): _fields_ = [("n", wintypes.DWORD), ("p", ctypes.POINTER(ctypes.c_char))]
    buf = ctypes.create_string_buffer(data, len(data)); a, b = BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), BLOB()
    f = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(a), None, None, None, None, 0, ctypes.byref(b)): raise OSError("DPAPI failed")
    try: return ctypes.string_at(b.p, b.n)
    finally: ctypes.windll.kernel32.LocalFree(ctypes.cast(b.p, ctypes.c_void_p))

def _key(v, protect):
    if not v or not IS_WIN: return v
    try:
        if protect: return "dpapi:" + _dpapi(v.encode(), True).hex()
        return _dpapi(bytes.fromhex(v[6:]), False).decode() if v.startswith("dpapi:") else v
    except Exception: log(traceback.format_exc()); return v if protect else ""

def load():
    c = dict(DEFAULTS)
    try:
        with open(CFG, encoding="utf-8") as f: c.update(json.load(f))
    except Exception: pass
    c["gemini_key"] = _key(c.get("gemini_key", ""), False)
    if c.get("mode") not in ("cloud", "offline"): c["mode"] = "offline"                          # first start: Offline mode; the user switches to Cloud when they want
    c["auto_update"] = c["auto_install"] = True                                                    # updates are required: always checked, always installed
    return c

def save(c):
    try:
        os.makedirs(DATA, exist_ok=True)
        tmp = CFG + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump({**c, "gemini_key": _key(c.get("gemini_key", ""), True)}, f, ensure_ascii=False, indent=1)
        os.replace(tmp, CFG)
    except Exception: log(traceback.format_exc())

def log(msg):
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(LOGF, "a", encoding="utf-8") as f: f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except Exception: pass

def set_autostart(on):
    if not IS_WIN: return
    import winreg
    cmd = f'"{sys.executable}"' if getattr(sys, "frozen", False) else f'"{sys.executable}" "{os.path.join(BASE, "main.py")}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
        if on: winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try: winreg.DeleteValue(k, APP_NAME)
            except FileNotFoundError: pass
