"""Paths, config file, log, autostart."""
import json, os, sys, time, traceback
from .. import APP_NAME, DATA_NAME

IS_WIN = sys.platform == "win32"
BASE = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(getattr(sys, "_MEIPASS", BASE), "assets")
if not os.path.isdir(ASSETS): ASSETS = os.path.join(BASE, "assets")
_ROOT = os.getenv("APPDATA") or os.path.expanduser("~")
DATA = os.path.join(_ROOT, DATA_NAME)
_OLD = os.path.join(_ROOT, "July36")                                 # the folder of the very first builds: moved once, so settings, history and the big models stay
if os.path.isdir(_OLD) and not os.path.exists(DATA):
    try: os.rename(_OLD, DATA)
    except OSError: DATA = _OLD                                       # could not move it now (a file is in use): keep using it, try again next start
LEGACY = [os.path.join(_ROOT, "Kotha"), os.path.join(_ROOT, "Katha")]       # earlier test builds: models downloaded there are re-used
CFG = os.path.join(DATA, "config.json")
LOGF = os.path.join(DATA, "log.txt")
MODEL_DIRS = [os.path.join(DATA, "models")] + [os.path.join(l, "models") for l in LEGACY] + [os.path.join(BASE, "models")]

DEFAULTS = {
    "lang": "uni",                 # "uni" = Unicode Bangla, "en" = English
    "ptt": "",                     # push-to-talk chord: NO default, the user sets it in Settings and saves it
    "hk_lang": "",                 # switch language (no default)
    "hk_translate": "",            # translate the selected text (no default)
    "hk_command": "",    # voice commands: every voice press is a command / back to typing
    "usage_share": True, "tb_compact": True, "cmd_enable": False, "cmd_always": False, "cmd_name": "কণ্ঠ",   # voice commands: on; need your name first (False) or every press is a command (True); the name
    "mic": "",                     # input device name ("" = Windows default)
    "model_en": "small",           # small (fast) | medium (better) | turbo (best): English / other-language speech
    "device": "cpu",               # cpu (lightest, default) | cuda (graphics card, only if you choose it)
    "model_idle_min": 1,          # release the speech + translation models from RAM after N idle minutes (0 = never)
    "autostart": True, "first_run": True, "splash": True,
    "pos": None, "collapsed": False, "dock_side": "left", "dock_x": None, "dock_y": None, "ui_scale": 90,
    "tb_compact": True,            # toolbar shows icons only (drag its left / right end outwards to show the words)
    "autohide": False, "hide_after": 4, "collapse_after": 6,   # toolbar: fade to a watermark after N s idle, collapse to the logo N s later (0 = never)
    "mode": "",                    # "cloud" = Gemini API, "offline" = everything on this computer (no internet used); "" = decide on first start
    "auto_install": True,          # at start-up: download and install a new version by itself
    "gemini_key": "", "gemini_voice": True, "gemini_translate": True, "gemini_model": "",   # optional free Gemini API key (Google AI Studio)
    "ui_lang": "", "sounds": True, "live_card": True,   # app language: "" = ask / follow Windows, "en", "bn"; soft sounds when recording starts and ends
    "layout": "bijoy",             # bijoy | national
    "tr_from": "bn", "tr_to": "en", "tr_voice": False, "tr_selection": "auto", "tr_chip": True, "tr_online": True,
    "auto_update": True, "skip_version": "", "last_update_check": 0,
    "auto_punct": True, "tr_select": "button", "card_w": 500, "card_h": 0, "auto_download": True, "prefer_headset": True, "kar_order": "visual", "reph_order": "after", "uni_lang": "bn",
}

def _dpapi(data, protect):
    """Windows DPAPI: only THIS Windows user on THIS PC can decrypt. Used so the Gemini key is not stored as readable text."""
    import ctypes
    from ctypes import wintypes
    class BLOB(ctypes.Structure): _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.c_void_p)]
    buf = ctypes.create_string_buffer(data, len(data)); inb = BLOB(len(data), ctypes.cast(buf, ctypes.c_void_p)); out = BLOB()
    fn = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    fn.argtypes = [ctypes.POINTER(BLOB), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(BLOB)]; fn.restype = wintypes.BOOL
    if not fn(ctypes.byref(inb), None, None, None, None, 0, ctypes.byref(out)): raise OSError("DPAPI failed")
    try: return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree.argtypes = [ctypes.c_void_p]; ctypes.windll.kernel32.LocalFree(out.pbData)

def load():
    c = dict(DEFAULTS)
    try:
        with open(CFG, encoding="utf-8") as f: c.update(json.load(f))
    except Exception: pass
    if IS_WIN and c.get("gemini_key_dp") and not c.get("gemini_key"):
        try:
            import base64; c["gemini_key"] = _dpapi(base64.b64decode(c["gemini_key_dp"]), False).decode("utf-8")
        except Exception: log("could not read the saved Gemini key (enter it again in Settings)")
    try:
        if float(c.get("model_idle_min", 1) or 0) > 2: c["model_idle_min"] = 1                       # low memory: voice model leaves RAM after ~1 idle minute (old default was 10)
    except Exception: c["model_idle_min"] = 1
    if c.get("mode") not in ("cloud", "offline"): c["mode"] = "offline"                          # first start: Offline mode; the user switches to Cloud when they want
    c["device"] = "cpu"; c["model_en"] = c.get("model_en") if c.get("model_en") in ("small", "medium", "turbo") else "small"                                                    # fixed: the lightest choices, no drop-downs for them
    c["kar_order"], c["tr_select"], c["tr_selection"], c["hide_after"], c["collapse_after"] = "visual", "button", "auto", 4, 6          # Bijoy Bayanno style: ে ি ৈ are typed BEFORE the consonant (ে then ক = কে)
    c["autohide"] = False                                                                           # fixed: the toolbar never fades on its own
    c["tb_compact"] = bool(c.get("tb_compact", True))                                              # icons only is the start-up look; drag an end of the bar outwards to show the words, and that is remembered
    if c.get("layout") not in ("bijoy", "banglish"): c["layout"] = "bijoy"                       # the standard layout; Banglish is switched from the toolbar's Language button
    if c.get("_dock_v") != 2: c["autohide"], c["_dock_v"] = False, 2                                   # new top-edge shutter bar: it stays open until YOU roll it up
    c["cmd_enable"] = False                                                                       # voice commands: coming soon
    c["auto_update"] = c["auto_install"] = True                                                    # updates are required: always checked, always installed
    return c

def save(c):
    try:
        os.makedirs(DATA, exist_ok=True)
        tmp = CFG + ".tmp"; c = dict(c); k = c.get("gemini_key") or ""
        if IS_WIN and k:
            try:
                import base64; c["gemini_key_dp"] = base64.b64encode(_dpapi(k.encode("utf-8"), True)).decode("ascii"); c["gemini_key"] = ""       # encrypted on disk, plain only in memory
            except Exception: pass                                                                                                                 # if encryption is unavailable the key stays as before
        elif not k: c.pop("gemini_key_dp", None)
        with open(tmp, "w", encoding="utf-8") as f: json.dump(c, f, ensure_ascii=False, indent=1)
        os.replace(tmp, CFG)
    except Exception: log(traceback.format_exc())

def log(msg):
    try:
        os.makedirs(DATA, exist_ok=True)
        try:
            if os.path.getsize(LOGF) > 300_000: os.replace(LOGF, LOGF + ".old")                      # the log never grows without limit
        except OSError: pass
        with open(LOGF, "a", encoding="utf-8") as f: f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except Exception: pass

def set_autostart(on):
    if not IS_WIN: return
    try:
        from . import admin as _a
    except ImportError:
        from .. import admin as _a
    if _a.IS_ADMIN_BUILD: return                                    # the private admin build must never replace the public app's entry
    import winreg
    exe = sys.executable
    if getattr(sys, "frozen", False):
        nx = os.path.join(os.path.dirname(sys.executable), APP_NAME + ".exe")                  # always the real exe
        if os.path.isfile(nx): exe = nx
    cmd = f'"{exe}"' if getattr(sys, "frozen", False) else f'"{sys.executable}" "{os.path.join(BASE, "main.py")}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
        try: winreg.DeleteValue(k, "July36")                                                      # the old start-up entry pointed to the old exe name
        except OSError: pass
        if on: winreg.SetValueEx(k, DATA_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try: winreg.DeleteValue(k, DATA_NAME)
            except FileNotFoundError: pass
