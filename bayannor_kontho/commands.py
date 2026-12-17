"""Voice commands (Bangla + English): open / close apps, minimise / maximise / close / snap windows, screen off, lock, volume, search apps.
Plain Python + ctypes only (no extra library, no extra RAM). parse() is pure text logic; run() talks to Windows.
Nothing here ever runs a free-form command: only the fixed actions below, and apps from the Start Menu or from your own apps.json."""
import json, os, re, subprocess, sys, time, unicodedata
from . import i18n, settings

IS_WIN = sys.platform == "win32"
LIVE = False                                                       # voice commands are "coming soon": the code is here, nothing in the app switches it on yet
UNKNOWN = ("unknown",)
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

def norm(t):
    """Lower-case, no punctuation, ণ->ন and no chandrabindu (Whisper spells the same Bangla word several ways)."""
    t = (t or "").lower().translate(BN_DIGITS)
    t = unicodedata.normalize("NFC", t).replace("ড\u09bc", "\u09dc").replace("ঢ\u09bc", "\u09dd").replace("য\u09bc", "\u09df").replace("ণ", "ন").replace("ঁ", "").replace("\u200c", "").replace("\u200d", "")
    t = re.sub(r"[।,.?!;:\"'‘’“”()\[\]\-–—_/\\]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

# ---------- words ----------
FILLER = {"the", "a", "an", "please", "my", "microsoft", "app", "apps", "application", "program", "now", "and", "to", "for", "me", "on", "of", "in",
          "করো", "কর", "করুন", "করে", "দাও", "দিন", "দেখাও", "আমাকে", "আমার", "একটু", "মাইক্রোসফট", "প্লিজ", "এবং", "আর", "অ্যাপ", "এপ", "অ্যাপস", "এপস", "প্রোগ্রাম", "এখন", "জন্য", "তুমি", "তো"}
HERE = {"this", "it", "current", "window", "এই", "এটা", "এটি", "ওটা", "উইন্ডো", "উইনডো", "window", "windows"}
def has(tok, *prefixes): return any(tok.startswith(p) for p in prefixes)
def is_open(t): return t in ("open", "launch", "start", "run") or has(t, "ওপেন", "খোল", "খুল", "চালু", "চালা", "লঞ্চ", "স্টার্ট")
def is_close(t): return t in ("close", "quit", "exit") or has(t, "ক্লোজ", "বন্ধ", "বন্দ")
def is_min(t): return t in ("minimize", "minimise", "minimized") or has(t, "মিনিমাইজ", "ছোট", "নামা")
def is_max(t): return t in ("maximize", "maximise", "fullscreen") or has(t, "ম্যাক্সিমাইজ", "ম্যাক্সিমাইজ", "বড়", "ফুলস্ক্রিন")
def is_search(t): return t in ("search", "find", "lookup") or has(t, "সার্চ", "খোজ", "খুজ", "অনুসন্ধান")
def is_left(t): return t == "left" or has(t, "বাম", "বাঁ")
def is_right(t): return t == "right" or has(t, "ডান")

PC_WORDS = {"pc", "computer", "laptop", "system", "পিসি", "কম্পিউটার", "কম্পিউটার", "ল্যাপটপ", "লাপটপ", "ল্যাপটপ", "সিস্টেম"}
YES = {"yes", "yeah", "yep", "confirm", "ok", "okay", "sure", "হ্যা", "হ্যান", "হাঁ", "হা", "জি", "ঠিক", "ওকে", "নিশ্চিত", "কনফার্ম"}
NO = {"no", "nope", "cancel", "stop", "abort", "না", "নাহ", "বাতিল", "থাক", "থামো", "থামান", "ক্যান্সেল"}
POWER_MSG = {"shutdown": ("Shut down the PC? Say yes or no", "পিসি বন্ধ করব? বলুন: হ্যাঁ বা না"), "restart": ("Restart the PC? Say yes or no", "পিসি রিস্টার্ট করব? বলুন: হ্যাঁ বা না"),
             "sleep": ("Put the PC to sleep? Say yes or no", "পিসি স্লিপে দেব? বলুন: হ্যাঁ বা না"), "signout": ("Sign out? Say yes or no", "সাইন আউট করব? বলুন: হ্যাঁ বা না")}

# ---------- apps ----------
ALIAS = {
    "excel": ["excel", "এক্সেল", "এক্সেল"], "word": ["word", "ওয়ার্ড", "ওয়ার্ড"], "powerpoint": ["powerpoint", "power point", "পাওয়ারপয়েন্ট", "পাওয়ার পয়েন্ট"],
    "outlook": ["outlook", "আউটলুক"], "chrome": ["chrome", "google chrome", "ক্রোম", "গুগল ক্রোম"], "edge": ["edge", "এজ"], "firefox": ["firefox", "ফায়ারফক্স"],
    "notepad": ["notepad", "নোটপ্যাড", "নোট প্যাড"], "calculator": ["calculator", "calc", "ক্যালকুলেটর"], "paint": ["paint", "পেইন্ট", "পেন্ট"],
    "explorer": ["explorer", "file explorer", "files", "folder", "ফাইল", "ফাইল এক্সপ্লোরার", "এক্সপ্লোরার", "ফোল্ডার"], "camera": ["camera", "ক্যামেরা"],
    "settings": ["settings", "windows settings", "সেটিংস", "সেটিং"], "taskmgr": ["task manager", "টাস্ক ম্যানেজার"], "browser": ["browser", "web browser", "ব্রাউজার"],
}
LABEL = {"excel": "Excel", "word": "Word", "powerpoint": "PowerPoint", "outlook": "Outlook", "chrome": "Chrome", "edge": "Edge", "firefox": "Firefox", "notepad": "Notepad",
         "calculator": "Calculator", "paint": "Paint", "explorer": "File Explorer", "camera": "Camera", "settings": "Settings", "taskmgr": "Task Manager", "browser": "Browser"}
LAUNCH = {"excel": "excel", "word": "winword", "powerpoint": "powerpnt", "outlook": "outlook", "chrome": "chrome", "edge": "msedge", "firefox": "firefox", "notepad": "notepad",
          "calculator": "calc", "paint": "mspaint", "explorer": "explorer", "camera": "microsoft.windows.camera:", "settings": "ms-settings:", "taskmgr": "taskmgr"}
PROCS = {"excel": ("excel.exe",), "word": ("winword.exe",), "powerpoint": ("powerpnt.exe",), "outlook": ("outlook.exe", "olk.exe"), "chrome": ("chrome.exe",), "edge": ("msedge.exe",),
         "firefox": ("firefox.exe",), "notepad": ("notepad.exe",), "calculator": ("calculatorapp.exe", "calc.exe", "applicationframehost.exe"), "paint": ("mspaint.exe", "paintstudio.view.exe"),
         "explorer": ("explorer.exe",), "camera": ("windowscamera.exe",), "settings": ("systemsettings.exe", "applicationframehost.exe"), "taskmgr": ("taskmgr.exe",),
         "browser": ("chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe", "vivaldi.exe")}
A2C = {norm(a): c for c, names in ALIAS.items() for a in names}

def canon(target):
    n = norm(target); return A2C.get(n)

def apps_path(): return os.path.join(settings.DATA, "apps.json")
def custom_apps():
    """Your own names -> program / file / web address, from %APPDATA%\\Bayannor Kontho\\apps.json (any language)."""
    try:
        with open(apps_path(), encoding="utf-8") as f: d = json.load(f)
        return {norm(k): (k, str(v)) for k, v in d.items() if not str(k).startswith("_") and v}
    except Exception: return {}
def ensure_apps_file():
    p = apps_path()
    if not os.path.isfile(p):
        os.makedirs(settings.DATA, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write('{\n "_help": "Add your own names. Left: what you say (Bangla or English). Right: the program, file or web address to open. Save the file; it works at once.",\n'
                    ' "_example": "C:\\\\Program Files\\\\MyApp\\\\app.exe",\n "ইউটিউব": "https://www.youtube.com"\n}\n')
    return p

_SM = {"t": 0.0, "items": {}}
def start_menu():
    """{name: shortcut path} of the installed apps (Start Menu), cached for 5 minutes."""
    if _SM["items"] and time.time() - _SM["t"] < 300: return _SM["items"]
    items = {}
    for base in (os.path.join(os.environ.get("ProgramData", ""), "Microsoft", "Windows", "Start Menu", "Programs"), os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs")):
        try:
            for root, _, files in os.walk(base):
                for f in files:
                    if f.lower().endswith(".lnk") and "uninstall" not in f.lower(): items.setdefault(f[:-4], os.path.join(root, f))
        except Exception: pass
    _SM["t"], _SM["items"] = time.time(), items; return items

def candidates():
    """normalised name -> (display name, what to start)."""
    c = {norm(k): (k, v) for k, v in start_menu().items()}
    c.update(custom_apps()); return c

def find_apps(target, limit=5):
    """Apps whose name matches target: exact first, then 'contains', then spelling-close."""
    import difflib
    n = norm(target); c = candidates()
    if not n: return []
    if n in c: return [c[n]]
    hits = [c[k] for k in c if n in k or (len(k) > 3 and k in n)]
    if not hits: hits = [c[k] for k in difflib.get_close_matches(n, list(c), n=limit, cutoff=0.62)]
    seen, out = set(), []
    for h in hits:
        if h[0] not in seen: seen.add(h[0]); out.append(h)
    return out[:limit]

# ---------- parser ----------
def is_wake(tok, wakes):
    import difflib
    return any(tok == w or (len(tok) > 2 and difflib.SequenceMatcher(None, tok, w).ratio() >= 0.75) for w in wakes)

def parse(text, name="", need_wake=True, pending=False):
    """Returns None (ordinary dictation: type it), UNKNOWN (it was meant as a command but not understood) or a command tuple:
    ('open', target) ('close', target) ('min', target) ('max', target) ('snap', 'left'|'right', target) ('split',) ('search', target) ('open_n', n)
    ('screen_off',) ('lock',) ('vol', 'up'|'down'|'mute'). target '' = the window you are working in.
    need_wake: the command must start with your name (Settings > Voice commands), unless 'every voice press is a command' is on."""
    toks = norm(text).split()
    wakes = {norm(w) for w in re.split(r"[,;/]", (name or "")) if norm(w)} | {"কন্ঠ", "kontho", "kantho", "konto", "kontha", "kanto"}
    woke = False
    if toks and is_wake(toks[0], wakes): toks, woke = toks[1:], True
    S = set(toks)
    if pending and toks and len(toks) <= 3:                                                          # answering 'Shut down the PC? yes / no'
        if S & YES and not S & NO: return ("yes",)
        if S & NO: return ("no",)
    if need_wake and not woke: return None
    if not toks: return UNKNOWN
    pcw = bool(S & PC_WORDS); offw = any(t in ("off", "অফ") or is_close(t) for t in toks)
    if S & {"shutdown", "শাটডাউন", "শাটডাউন"} or ({"shut", "down"} <= S) or (pcw and offw and not S & {"screen", "display", "monitor", "স্ক্রিন", "ডিসপ্লে", "মনিটর"}): return ("power", "shutdown")
    if S & {"restart", "reboot", "রিস্টার্ট", "রিবুট"}: return ("power", "restart")
    if S & {"sleep", "hibernate", "স্লিপ", "ঘুমাও", "ঘুম"}: return ("power", "sleep")
    if S & {"logout", "logoff", "signout"} or ({"sign", "out"} <= S) or ({"log", "out"} <= S) or ({"সাইন", "আউট"} <= S) or ({"লগ", "আউট"} <= S): return ("power", "signout")
    if S & {"screen", "display", "monitor", "স্ক্রিন", "ডিসপ্লে", "মনিটর"} and any(t in ("off", "অফ") or is_close(t) for t in toks): return ("screen_off",)
    if S & {"lock", "লক"} or any(has(t, "লক") for t in toks): return ("lock",)
    if S & {"volume", "sound", "ভলিউম", "সাউন্ড", "আওয়াজ"}:
        if S & {"mute", "মিউট"} or any(has(t, "মিউট", "বন্ধ") for t in toks): return ("vol", "mute")
        if S & {"up", "increase", "louder"} or any(has(t, "বাড়া", "বেশি") for t in toks): return ("vol", "up")
        if S & {"down", "decrease", "lower", "quieter"} or any(has(t, "কমা", "কম") for t in toks): return ("vol", "down")
    if S & {"screenshot", "স্ক্রিনশট"} or ({"screen", "shot"} <= S): return ("shot",)
    if ({"show", "desktop"} <= S) or ({"ডেস্কটপ"} <= S): return ("desktop",)
    if S & {"pause", "পজ", "resume"} or ({"play"} <= S and not S & {"game"}) or S & {"প্লে"}: return ("media", "playpause")
    if S & {"next", "skip", "পরের"} and (S & {"song", "track", "গান", "ট্র্যাক"} or len(S) <= 2): return ("media", "next")
    if S & {"previous", "আগের"} and (S & {"song", "track", "গান", "ট্র্যাক"} or len(S) <= 2): return ("media", "prev")
    if S & {"unmute", "mute", "muted", "আনমিউট", "মিউট"}: return ("vol", "mute")
    if S & {"louder"}: return ("vol", "up")
    if S & {"quieter"}: return ("vol", "down")
    if S & {"split", "স্প্লিট"} or any(has(t, "ভাগ") for t in toks): return ("split",)
    words = [t for t in toks if t not in FILLER]
    left, right = any(is_left(t) for t in words), any(is_right(t) for t in words)
    if (left or right) and not any(is_search(t) for t in words):
        tgt = [t for t in words if not (is_left(t) or is_right(t) or has(t, "পাশ", "দিক", "সরাও", "সরান", "যাও") or t in ("snap", "move", "put", "side", "to", "দিকে", "পাশে", "সাইড", "স্ন্যাপ", "মুভ"))]
        tgt = [t for t in tgt if t not in HERE]; return ("snap", "left" if left else "right", " ".join(tgt))
    verb = None
    for t in words:
        if is_search(t): verb = "search"; break
        if is_min(t): verb = "min"; break
        if is_max(t): verb = "max"; break
        if is_close(t): verb = "close"; break
        if is_open(t): verb = "open"; break
    if not verb: return UNKNOWN
    rest = [t for t in words if not (is_search(t) or is_min(t) or is_max(t) or is_close(t) or is_open(t))]
    if verb == "open" and len(rest) == 1 and rest[0].isdigit(): return ("open_n", int(rest[0]))
    if verb in ("min", "max", "close"): rest = [t for t in rest if t not in HERE]
    elif verb == "open": rest = [t for t in rest if t not in ("it", "এটা", "এটি", "ওটা")] or ["it"]
    return (verb, " ".join(rest))

# ---------- Windows plumbing (ctypes, loaded only when a command runs) ----------
_W = {}
def _init():
    if _W: return _W
    import ctypes
    from ctypes import wintypes
    u, k = ctypes.windll.user32, ctypes.windll.kernel32; V, I, U = ctypes.c_void_p, ctypes.c_int, ctypes.c_uint
    u.GetForegroundWindow.restype = V
    for fn, a, r in (("IsWindowVisible", [V], I), ("GetWindowTextLengthW", [V], I), ("GetWindowTextW", [V, ctypes.c_wchar_p, I], I), ("GetWindow", [V, U], V), ("GetWindowLongW", [V, I], ctypes.c_long),
                     ("ShowWindow", [V, I], I), ("PostMessageW", [V, U, ctypes.c_size_t, ctypes.c_ssize_t], I), ("SetWindowPos", [V, V, I, I, I, I, U], I), ("IsIconic", [V], I),
                     ("GetWindowThreadProcessId", [V, ctypes.POINTER(ctypes.c_ulong)], ctypes.c_ulong), ("MonitorFromWindow", [V, U], V), ("GetMonitorInfoW", [V, V], I)):
        f = getattr(u, fn); f.argtypes, f.restype = a, r
    k.OpenProcess.argtypes, k.OpenProcess.restype = [ctypes.c_ulong, I, ctypes.c_ulong], V
    k.QueryFullProcessImageNameW.argtypes = [V, ctypes.c_ulong, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]; k.CloseHandle.argtypes = [V]
    _W.update(ct=ctypes, u=u, k=k, ENUM=ctypes.WINFUNCTYPE(I, V, V)); return _W

def _exe(h):
    w = _init(); ct = w["ct"]; pid = ct.c_ulong(0); w["u"].GetWindowThreadProcessId(h, ct.byref(pid))
    if not pid.value: return "", 0
    hp = w["k"].OpenProcess(0x1000, 0, pid.value)
    if not hp: return "", pid.value
    try:
        buf = ct.create_unicode_buffer(520); n = ct.c_ulong(520)
        return (os.path.basename(buf.value).lower() if w["k"].QueryFullProcessImageNameW(hp, 0, buf, ct.byref(n)) else ""), pid.value
    finally: w["k"].CloseHandle(hp)

def _title(h):
    w = _init(); n = w["u"].GetWindowTextLengthW(h); buf = w["ct"].create_unicode_buffer(n + 2); w["u"].GetWindowTextW(h, buf, n + 2); return buf.value

def windows():
    """Top-level windows you can see, top of the stack first (not this app's own)."""
    w = _init(); ct, u = w["ct"], w["u"]; out = []; me = os.getpid()
    def cb(h, _):
        try:
            if not u.IsWindowVisible(h) or u.GetWindowTextLengthW(h) == 0 or u.GetWindow(h, 4) or (u.GetWindowLongW(h, -20) & 0x80): return 1
            cl = ct.c_int(0)
            if ct.windll.dwmapi.DwmGetWindowAttribute(ct.c_void_p(h), 14, ct.byref(cl), 4) == 0 and cl.value: return 1       # hidden UWP windows
            if _title(h) == "Program Manager": return 1
            exe, pid = _exe(h)
            if pid != me: out.append((h, exe, _title(h).lower()))
        except Exception: pass
        return 1
    u.EnumWindows(w["ENUM"](cb), None); return out

def pick_windows(target):
    """Windows that belong to target ('' = the one you are working in, 'browser', an app name, or any part of a window title)."""
    ws = windows()
    if not ws: return []
    if not norm(target): return ws[:1]
    c = canon(target)
    if c: return [x[0] for x in ws if x[1] in PROCS.get(c, ())]
    n = norm(target); return [x[0] for x in ws if n in x[2] or n in x[1].replace(".exe", "")]

def _snap(h, side):
    w = _init(); ct, u = w["ct"], w["u"]
    class RECT(ct.Structure): _fields_ = [("l", ct.c_long), ("t", ct.c_long), ("r", ct.c_long), ("b", ct.c_long)]
    class MI(ct.Structure): _fields_ = [("size", ct.c_ulong), ("mon", RECT), ("work", RECT), ("flags", ct.c_ulong)]
    mi = MI(); mi.size = ct.sizeof(MI); hm = u.MonitorFromWindow(h, 2)
    if not hm or not u.GetMonitorInfoW(hm, ct.byref(mi)): return False
    wk = mi.work; half = (wk.r - wk.l) // 2; x = wk.l if side == "left" else wk.l + half
    u.ShowWindow(h, 9); return bool(u.SetWindowPos(h, None, x, wk.t, half, wk.b - wk.t, 0x0014))

def _launch(spec):
    try: os.startfile(spec)
    except Exception:
        subprocess.Popen(spec, shell=True, creationflags=0x08000000)

# ---------- running a command ----------
class Session:
    last, t = [], 0.0
    pending, pend_t, sched_t = None, 0.0, 0.0            # a risky command waiting for 'yes', and a shutdown that can still be cancelled
SESSION = Session()
def pending():
    """True while we wait for a yes/no (12 s) or a scheduled shutdown can still be cancelled (10 s)."""
    now = time.time(); return bool((SESSION.pending and now - SESSION.pend_t < 12) or (SESSION.sched_t and now - SESSION.sched_t < 10))
def vocab(lang):
    """A short hint for the speech model while every voice press is a command: it then spells these words the way the matcher expects."""
    return "কণ্ঠ, এক্সেল খোলো, ক্রোম বন্ধ করো, ব্রাউজার মিনিমাইজ, ভলিউম বাড়াও, স্ক্রিন বন্ধ করো, পিসি বন্ধ করো." if lang == "bn" else "open Excel, close Chrome, minimize the browser, volume up, screen off, shut down the PC."
def _bn(): return i18n.is_bn()
def _name(target): return LABEL.get(canon(target) or "", target.strip().title() if target.strip() else "")

def run(cmd):
    """Do it. Returns (message for the bubble, 'info' or 'err'). Never raises."""
    try:
        if not IS_WIN: return ("Voice commands need Windows", "err")
        return _run(cmd)
    except Exception as e:
        settings.log("command failed: " + (cmd[0] if cmd else "?") + " " + e.__class__.__name__); return ("Could not do that", "err")

def _do_open(display, spec):
    _launch(spec); return ((f"{display} খোলা হচ্ছে" if _bn() else f"Opening {display}"), "info")

def _list(items):
    SESSION.last, SESSION.t = items, time.time(); names = ", ".join(f"{i + 1} {n}" for i, (n, _) in enumerate(items))
    return ((f"পাওয়া গেছে: {names}। বলুন: ওপেন ১" if _bn() else f"Found: {names}. Say: open 1"), "info")

def _power(kind):
    """After 'yes'. Shutdown and restart wait 10 s (say cancel to stop); Windows still lets apps ask you to save."""
    no_win = 0x08000000
    if kind == "shutdown": subprocess.Popen(["shutdown", "/s", "/t", "10"], creationflags=no_win); SESSION.sched_t = time.time()
    elif kind == "restart": subprocess.Popen(["shutdown", "/r", "/t", "10"], creationflags=no_win); SESSION.sched_t = time.time()
    elif kind == "signout": subprocess.Popen(["shutdown", "/l"], creationflags=no_win)
    elif kind == "sleep": subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], creationflags=no_win)

def _run(cmd):
    k = cmd[0]; bn = _bn(); now = time.time()
    if k == "power":
        SESSION.pending, SESSION.pend_t = cmd[1], now; return (POWER_MSG[cmd[1]][1 if bn else 0], "info")
    if k == "yes":
        kind, SESSION.pending = SESSION.pending, None
        if not kind or now - SESSION.pend_t > 12: return (("কিসের জন্য হ্যাঁ?" if bn else "Nothing to confirm"), "info")
        _power(kind)
        if kind in ("shutdown", "restart"): return (("১০ সেকেন্ডে " + ("বন্ধ" if kind == "shutdown" else "রিস্টার্ট") + " হবে। থামাতে বলুন: না") if bn else (f"{'Shutting down' if kind == 'shutdown' else 'Restarting'} in 10 seconds. Say no to stop"), "info")
        return (("ঠিক আছে" if bn else "Done"), "info")
    if k == "no":
        SESSION.pending = None
        if SESSION.sched_t and now - SESSION.sched_t < 10:
            SESSION.sched_t = 0.0; subprocess.Popen(["shutdown", "/a"], creationflags=0x08000000); return (("বাতিল করা হলো" if bn else "Stopped"), "info")
        return (("বাতিল" if bn else "Cancelled"), "info")
    if k == "shot": _init()["u"].keybd_event(0x5B, 0, 0, 0); _init()["u"].keybd_event(0x10, 0, 0, 0); _init()["u"].keybd_event(0x53, 0, 0, 0); _init()["u"].keybd_event(0x53, 0, 2, 0); _init()["u"].keybd_event(0x10, 0, 2, 0); _init()["u"].keybd_event(0x5B, 0, 2, 0); return (("স্ক্রিনশট নিন" if bn else "Select the area to capture"), "info")
    if k == "desktop": u = _init()["u"]; u.keybd_event(0x5B, 0, 0, 0); u.keybd_event(0x44, 0, 0, 0); u.keybd_event(0x44, 0, 2, 0); u.keybd_event(0x5B, 0, 2, 0); return (("ডেস্কটপ" if bn else "Show desktop"), "info")
    if k == "media":
        u = _init()["u"]; vk = {"playpause": 0xB3, "next": 0xB0, "prev": 0xB1}[cmd[1]]; u.keybd_event(vk, 0, 0, 0); u.keybd_event(vk, 0, 2, 0); return (("মিডিয়া" if bn else "Media key sent"), "info")
    if k == "open":
        t = cmd[1]
        if t == "it":
            if SESSION.last and time.time() - SESSION.t < 90: n, spec = SESSION.last[0]; return _do_open(n, spec)
            return (("কোন অ্যাপ? নাম বলুন" if bn else "Which app? Say its name"), "info")
        c = canon(t)
        if c == "browser": import webbrowser; webbrowser.open("about:blank"); return (("ব্রাউজার খোলা হচ্ছে" if bn else "Opening the browser"), "info")
        mine = custom_apps().get(norm(t))
        if mine: return _do_open(mine[0], mine[1])
        if c: return _do_open(LABEL[c], LAUNCH[c])
        hits = find_apps(t)
        if len(hits) == 1: return _do_open(*hits[0])
        if hits: return _list(hits)
        return (("অ্যাপ পাওয়া যায়নি। সেটিংস > ভয়েস কমান্ডে যোগ করুন" if bn else "App not found. Add it in Settings > Voice commands"), "err")
    if k == "open_n":
        if SESSION.last and time.time() - SESSION.t < 90 and 1 <= cmd[1] <= len(SESSION.last): n, spec = SESSION.last[cmd[1] - 1]; return _do_open(n, spec)
        return (("আগে অ্যাপ সার্চ করুন" if bn else "Search for an app first"), "info")
    if k == "search":
        hits = find_apps(cmd[1])
        return _list(hits) if hits else (("কিছু পাওয়া যায়নি" if bn else "Nothing found"), "info")
    if k == "screen_off": _init()["u"].PostMessageW(0xFFFF, 0x0112, 0xF170, 2); return (("স্ক্রিন বন্ধ" if bn else "Screen off"), "info")
    if k == "lock": _init()["u"].LockWorkStation(); return (("লক করা হলো" if bn else "Locked"), "info")
    if k == "vol":
        u = _init()["u"]; vk, n = {"up": (0xAF, 5), "down": (0xAE, 5), "mute": (0xAD, 1)}[cmd[1]]
        for _ in range(n): u.keybd_event(vk, 0, 0, 0); u.keybd_event(vk, 0, 2, 0)
        return (("ভলিউম ঠিক করা হলো" if bn else "Volume changed"), "info")
    if k == "split":
        ws = windows()
        if len(ws) < 2: return (("দুটি উইন্ডো দরকার" if bn else "Need two windows"), "info")
        _snap(ws[0][0], "left"); _snap(ws[1][0], "right"); return (("দুই পাশে সাজানো হলো" if bn else "Windows placed side by side"), "info")
    # window commands
    t = cmd[-1]; hs = pick_windows(t); label = _name(t) or ("এই উইন্ডো" if bn else "the window")
    if not hs: return ((f"{label} খোলা নেই" if bn else f"{label}: no open window"), "info")
    u = _init()["u"]
    if k == "min":
        for h in hs: u.ShowWindow(h, 6)
        return ((f"{label} মিনিমাইজ" if bn else f"Minimised {label}"), "info")
    if k == "max":
        for h in hs[:1]: u.ShowWindow(h, 3)
        return ((f"{label} ম্যাক্সিমাইজ" if bn else f"Maximised {label}"), "info")
    if k == "close":
        for h in hs: u.PostMessageW(h, 0x0010, 0, 0)                     # WM_CLOSE: a polite request, the app can still ask 'save your work?'
        return ((f"{label} বন্ধ করা হচ্ছে" if bn else f"Closing {label}"), "info")
    if k == "snap":
        for h in hs[:1]: _snap(h, cmd[1])
        side = "বাম" if cmd[1] == "left" else "ডান"
        return ((f"{label} {side} পাশে" if bn else f"{label} to the {cmd[1]}"), "info")
    return (("বুঝিনি" if bn else "Command not understood"), "info")
