"""Admin tools. They exist ONLY in the private admin installer (Bayannor-Kontho-Admin-Windows-Setup-x64.exe).
The public build has no bayannor_kontho/_admin_build.py, so none of this can be switched on there: IS_ADMIN_BUILD is False and unlocked() is always False.
_admin_build.py (never uploaded to GitHub, see .gitignore) holds only a salted hash of the password, not the password itself."""
import base64, hashlib, hmac, json, os, re, sys, time, unicodedata, urllib.error, urllib.request
try:
    from . import _admin_build as _b
    IS_ADMIN_BUILD = True
except Exception:
    _b = None; IS_ADMIN_BUILD = False

_state = {"on": False, "fails": 0, "block": 0.0}
RELEASES = "https://api.github.com/repos/armanharris55-dev/Bayannor-Kontho/releases?per_page=100"

def norm(pw): return re.sub(r"\s+", " ", unicodedata.normalize("NFC", pw or "")).strip().lower()

def hash_password(pw, salt=None, rounds=200000):
    salt = salt or __import__("os").urandom(16)
    return {"salt": base64.b64encode(salt).decode(), "hash": base64.b64encode(hashlib.pbkdf2_hmac("sha256", norm(pw).encode("utf-8"), salt, rounds)).decode(), "rounds": rounds}

def unlocked(): return IS_ADMIN_BUILD and _state["on"]

def unlock(pw):
    """True when the password is right. Five wrong tries in a row wait one minute."""
    if not IS_ADMIN_BUILD: return False
    now = time.time()
    if now < _state["block"]: return False
    ok = False
    for e in getattr(_b, "PASSWORDS", []):
        try:
            h = hashlib.pbkdf2_hmac("sha256", norm(pw).encode("utf-8"), base64.b64decode(e["salt"]), int(e["rounds"]))
            ok = hmac.compare_digest(h, base64.b64decode(e["hash"])) or ok
        except Exception: pass
    if ok: _state["on"], _state["fails"] = True, 0; return True
    _state["fails"] += 1
    if _state["fails"] >= 5: _state["block"], _state["fails"] = now + 60, 0
    return False

def wait_seconds(): return max(0, int(_state["block"] - time.time()))
def lock(): _state["on"] = False

# ---------- numbers ----------
def _get(url, headers=None, timeout=12):
    req = urllib.request.Request(url, headers=dict({"User-Agent": "BayannorKontho-Admin"}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=timeout) as r: return json.load(r)

def github_downloads():
    """Downloads of the installer files on GitHub, per release. NOTE: the in-app updater downloads the same file, so updates are counted too."""
    rels = _get(RELEASES, {"Accept": "application/vnd.github+json"}); out, total = [], 0
    for r in rels:
        n = sum(int(a.get("download_count") or 0) for a in r.get("assets", []) if a.get("name", "").lower().endswith(".exe") and a.get("name", "").startswith("Bayannor"))
        total += n; out.append((r.get("tag_name", "?"), n))
    return total, out

def server_stats(url, token):
    """Installs / running now / uninstalls from your own server (admin_server/worker.js). Returns the dict or raises."""
    return _get(url.rstrip("/") + "/stats", {"Authorization": "Bearer " + token})

def server_user(url, token, uid):
    """One user in detail: feature counts and the last opens / exits."""
    return _get(url.rstrip("/") + "/user?id=" + uid, {"Authorization": "Bearer " + token})

def publish_flags(url, token, flags):
    req = urllib.request.Request(url.rstrip("/") + "/flags", data=json.dumps({"flags": flags}).encode("utf-8"), method="POST",
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "BayannorKontho-Admin"})
    with urllib.request.urlopen(req, timeout=12) as r: return json.load(r)

def why(e):
    if isinstance(e, urllib.error.HTTPError): return {401: "The admin token is wrong.", 403: "The admin token is wrong.", 404: "Server address not found.", 429: "Too many requests, try again later."}.get(e.code, f"The server answered with an error (HTTP {e.code}).")
    if isinstance(e, (urllib.error.URLError, TimeoutError, OSError)): return "No internet connection, or the server is not reachable."
    return str(e)[:140] or e.__class__.__name__

# ---------- the server admin token: kept encrypted for this Windows user (same protection as the Gemini key) ----------
def _tfile():
    from .settings import DATA
    return os.path.join(DATA, "admin_token.dat")
def load_token():
    try:
        with open(_tfile(), "rb") as f: raw = f.read()
        if sys.platform == "win32":
            from .settings import _dpapi; raw = _dpapi(raw, False)
        return raw.decode("utf-8")
    except Exception: return ""
def save_token(t):
    try:
        raw = (t or "").strip().encode("utf-8")
        if sys.platform == "win32" and raw:
            from .settings import _dpapi; raw = _dpapi(raw, True)
        os.makedirs(os.path.dirname(_tfile()), exist_ok=True)
        with open(_tfile(), "wb") as f: f.write(raw)
    except Exception: pass
