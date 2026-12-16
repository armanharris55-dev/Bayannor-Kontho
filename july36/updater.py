"""Auto-update: ask GitHub for the latest release, download the installer asset, verify it, run it.

No Qt in here, so it can be tested on its own. The UI lives in ui/update_dlg.py, the wiring in app.py.
Flow: check() -> Update | None  ->  download(update, progress_cb) -> path  ->  install_and_restart(path)
"""
import hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from . import VERSION

REPO = "armanharris55-dev/Bayannor-Kontho"
ASSET_NAME = "Bayannor-Kontho-Windows-Setup-x64.exe"          # must match OutputBaseFilename in setup.iss (every release ALSO carries a copy called July36-Windows-Setup-x64.exe, so old installed versions can still update)
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"
UPDATE_DIR = os.path.join(tempfile.gettempdir(), "BayannorKontho-update")
CHECK_EVERY = 6 * 3600
POLL_EVERY = 1800                                    # while the app is open it asks GitHub every 30 minutes (GitHub allows 60 anonymous requests an hour per network)


class UpdateError(Exception):
    """Message is safe to show to the user."""


class Cancelled(Exception):
    pass


class Update:
    def __init__(s, version, tag, notes, url, size, sha256, page):
        s.version, s.tag, s.notes, s.url, s.size, s.sha256, s.page = version, tag, notes, url, size, sha256, page


def parse_version(v):
    """'v1.2.3' / '1.2' / '1.2.3-beta1' -> (1, 2, 3). Raises ValueError when there is no number in it."""
    m = re.match(r"^\s*[vV]?(\d+(?:\.\d+)*)", str(v or ""))
    if not m: raise ValueError(f"not a version: {v!r}")
    nums = [int(x) for x in m.group(1).split(".")]
    while len(nums) > 1 and nums[-1] == 0: nums.pop()        # 1.0 == 1.0.0
    return tuple(nums)


def is_newer(remote, local=VERSION):
    try: return parse_version(remote) > parse_version(local)
    except ValueError: return False


_VERIFIED = {}                                       # installer path -> sha256 that was checked when it was downloaded


def _open(url, accept=None, timeout=20):
    if not str(url).lower().startswith("https://"): raise UpdateError("Refusing a non-HTTPS address.")
    h = {"User-Agent": f"BayannorKontho/{VERSION}"}
    if accept: h["Accept"] = accept
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout)


def _why(e):
    if isinstance(e, urllib.error.HTTPError):
        if e.code in (403, 429): return "GitHub is limiting requests right now. Try again in a while."
        if e.code == 404: return "No release found on GitHub yet."
        return f"GitHub answered with an error (HTTP {e.code})."
    if isinstance(e, (urllib.error.URLError, TimeoutError, ConnectionError, OSError)): return "No internet connection (or GitHub is blocked)."
    return str(e)[:120] or e.__class__.__name__


def check(current=VERSION, api_url=None):
    """Return an Update when GitHub has a newer release that carries ASSET_NAME, otherwise None. Raises UpdateError."""
    from . import admin
    if admin.IS_ADMIN_BUILD: raise UpdateError("This is the private admin build: install new admin builds by hand.")
    try:
        with _open(api_url or API_URL, "application/vnd.github+json") as r: rel = json.load(r)
    except Exception as e: raise UpdateError(_why(e))
    tag = rel.get("tag_name") or ""
    if rel.get("draft") or rel.get("prerelease") or not is_newer(tag, current): return None
    asset = next((a for a in rel.get("assets", []) if a.get("name") == ASSET_NAME), None)
    if not asset: raise UpdateError(f"Release {tag} has no file named {ASSET_NAME}.")
    url = asset.get("browser_download_url") or ""
    if not url.startswith(DOWNLOAD_PREFIX) and not (os.environ.get("JULY36_UPDATE_TEST") and not getattr(sys, "frozen", False)):      # only ever download from our own repo
        raise UpdateError("The update file is not hosted in the official repository.")
    digest = asset.get("digest") or ""                                                       # GitHub adds "sha256:<hex>" to release assets
    sha = digest.split(":", 1)[1].lower() if digest.lower().startswith("sha256:") else ""
    if not sha: raise UpdateError("The release has no checksum (SHA-256), so it was not downloaded.")        # an update is only accepted when its checksum can be verified
    return Update(tag.lstrip("vV"), tag, (rel.get("body") or "").strip(), url, int(asset.get("size") or 0), sha, rel.get("html_url") or "")


def download(u, progress=None, cancel=lambda: False, dest_dir=None):
    """Download the installer to a temp folder and verify it. progress(done, total). Returns the file path."""
    d = dest_dir or UPDATE_DIR
    try: os.makedirs(d, exist_ok=True)
    except OSError as e: raise UpdateError("Cannot write to the temp folder: " + str(e))
    final, part = os.path.join(d, ASSET_NAME), os.path.join(d, ASSET_NAME + ".part")
    for old in (final, part):
        try: os.remove(old)
        except FileNotFoundError: pass
        except OSError as e: raise UpdateError("Cannot remove an old download: " + str(e))
    h, done = hashlib.sha256(), 0
    try:
        with _open(u.url, timeout=30) as r, open(part, "wb") as f:
            total = int(r.headers.get("Content-Length") or u.size or 0)
            while True:
                if cancel(): raise Cancelled()
                b = r.read(256 * 1024)
                if not b: break
                f.write(b); h.update(b); done += len(b)
                if progress: progress(done, total)
    except Cancelled:
        _rm(part); raise
    except Exception as e:
        _rm(part); raise UpdateError("Download failed: " + _why(e))
    problem = None
    if u.size and done != u.size: problem = "the download is incomplete"
    elif u.sha256 and h.hexdigest().lower() != u.sha256: problem = "the file's checksum does not match"
    else:
        with open(part, "rb") as f:
            if f.read(2) != b"MZ": problem = "it is not a Windows program"
    if problem:
        _rm(part); raise UpdateError("The update was rejected: " + problem + ". Nothing was installed.")
    os.replace(part, final); _VERIFIED[final] = h.hexdigest().lower()
    return final


def _rm(p):
    try: os.remove(p)
    except OSError: pass


def install_and_restart(installer, app_exe=None):
    """Start the installer detached, so it keeps running after Bayannor Kontho exits, then start Bayannor Kontho again.
    The caller must quit the app right after this returns. Windows only."""
    if os.name != "nt": raise UpdateError("Installing updates is only supported on Windows.")
    want = _VERIFIED.get(installer)                                                           # check the file again just before it runs: nothing may have swapped it since the download
    if want:
        h = hashlib.sha256()
        with open(installer, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
        if h.hexdigest().lower() != want: _rm(installer); raise UpdateError("The downloaded update changed on disk, so it was deleted. Nothing was installed.")
    app_exe = app_exe if app_exe is not None else (sys.executable if getattr(sys, "frozen", False) else None)
    bat = os.path.join(os.path.dirname(installer), "run_update.bat")
    lines = ["@echo off", "chcp 65001 >nul",                                              # UTF-8, so non-English user names in paths work
             "ping -n 3 127.0.0.1 >nul",                                                   # let Bayannor Kontho finish exiting
             # /SILENT = progress window only; /CLOSEAPPLICATIONS closes a still-running Bayannor Kontho
             f'start /wait "" "{installer}" /SILENT /SP- /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS',
             ]
    if app_exe: lines.append(f'start "" "{app_exe}"')          # also after a failed install, so the user is never left without Bayannor Kontho
    lines += [f'del "{installer}" 2>nul', '(goto) 2>nul & del "%~f0"']
    try:
        with open(bat, "w", encoding="utf-8", newline="") as f: f.write("\r\n".join(lines) + "\r\n")
        subprocess.Popen(["cmd.exe", "/c", bat], creationflags=0x00000008 | 0x08000000, close_fds=True)     # DETACHED_PROCESS | CREATE_NO_WINDOW
    except OSError as e: raise UpdateError("Could not start the installer: " + str(e))


def due(cfg, now=None):
    return (now or time.time()) - float(cfg.get("last_update_check", 0) or 0) >= CHECK_EVERY
