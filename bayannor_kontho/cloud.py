"""Anonymous usage count and the "Coming soon" switches. Does NOTHING until assets/server.json holds your server address.
What is sent: a random install number (made on this PC, not linked to you), the app version, one of start / still-running / exit / uninstall, and how many times each feature was used (numbers only, for example translate: 3).
The server also learns the country and city from the connection (Cloudflare), and does not keep the IP address.
Never sent: text, audio, key presses, names, files, the Gemini key. The user can switch it off in Settings, General, App; the admin build never reports."""
import json, os, re, threading, urllib.request, uuid
from .settings import ASSETS, DATA, log
from . import admin, features
from . import VERSION

_ID = os.path.join(DATA, "install_id.txt")
OFF_FLAG = os.path.join(DATA, "no_usage.flag")          # the uninstaller looks for this file: it means "do not send anything"

def server_url(cfg=None):
    if admin.IS_ADMIN_BUILD and cfg and cfg.get("admin_server"): return cfg["admin_server"].strip().rstrip("/")
    try:
        with open(os.path.join(ASSETS, "server.json"), encoding="utf-8") as f: return (json.load(f).get("api_url") or "").strip().rstrip("/")
    except Exception: return ""

def install_id():
    try:
        with open(_ID, encoding="utf-8") as f:
            v = f.read().strip()
            if re.fullmatch(r"[0-9a-f]{32}", v): return v
    except OSError: pass
    v = uuid.uuid4().hex
    try: os.makedirs(DATA, exist_ok=True); open(_ID, "w", encoding="utf-8").write(v)
    except OSError: pass
    return v

def sharing(cfg): return bool(cfg.get("usage_share", True))

def set_sharing(on):
    try:
        if on:
            if os.path.isfile(OFF_FLAG): os.remove(OFF_FLAG)
        else: os.makedirs(DATA, exist_ok=True); open(OFF_FLAG, "w").write("1")
    except OSError: pass

def _post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST", headers={"Content-Type": "application/json", "User-Agent": "BayannorKontho/" + VERSION})
    with urllib.request.urlopen(req, timeout=8) as r: r.read(200)

_acts, _alock = {}, threading.Lock()
ACTS = ("translate", "pad", "voice", "voice_translate", "history", "settings", "language", "keys", "update_check", "typing")          # only these names ever leave this PC
def count(name, n=1):
    """Remember that a feature was used. Only a number per feature is kept; it goes out with the next report."""
    if name in ACTS:
        with _alock: _acts[name] = _acts.get(name, 0) + int(n)
def _take():
    with _alock: d = dict(_acts); _acts.clear(); return d
def _give_back(d):
    with _alock:
        for k, v in d.items(): _acts[k] = _acts.get(k, 0) + v

def _send(cfg, ev, wait=0.0):
    u = server_url(cfg)
    if not u or admin.IS_ADMIN_BUILD or not sharing(cfg): return
    def go():
        acts = _take() if ev != "uninstall" else {}
        body = {"id": install_id(), "v": VERSION, "ev": ev}
        if acts: body["act"] = acts
        try: _post(u + "/ping", body)
        except Exception: _give_back(acts)                                       # try again with the next report
    th = threading.Thread(target=go, daemon=True); th.start()
    if wait: th.join(wait)

def ping(cfg, ev):
    """ev: start | hb. In the background; never blocks, never raises."""
    _send(cfg, ev)

def ping_exit(cfg):
    """When the app closes: tell the server (waits at most 2 seconds, then the app closes anyway)."""
    _send(cfg, "exit", wait=2.0)

def refresh_flags(cfg):
    """Download the 'Coming soon' switches (works for the admin build too, which just ignores them while unlocked)."""
    u = server_url(cfg)
    if not u: return
    def go():
        try:
            req = urllib.request.Request(u + "/flags", headers={"User-Agent": "BayannorKontho/" + VERSION})
            with urllib.request.urlopen(req, timeout=8) as r: d = json.load(r)
            if isinstance(d.get("flags"), dict): features.save_remote(d["flags"])
        except Exception: pass
    threading.Thread(target=go, daemon=True).start()
