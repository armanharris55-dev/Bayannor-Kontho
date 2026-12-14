"""Resumable Hugging Face downloader (no huggingface_hub needed)."""
import json, os, shutil, time, urllib.error, urllib.parse, urllib.request
HF = "https://huggingface.co"

def _open(url, headers=None, timeout=30):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "July36/1.0", **(headers or {})}), timeout=timeout)

def hf_list(repo, only=None):
    with _open(f"{HF}/api/models/{repo}/tree/main?recursive=true") as r: items = json.load(r)
    out = [(i["path"], int(i.get("size") or (i.get("lfs") or {}).get("size") or 0)) for i in items
           if i.get("type") == "file" and not i["path"].startswith(".") and not i["path"].endswith(".md")]
    return [x for x in out if x[0] in only] if only else out

def hf_download(repo, dest, cb=None, only=None, must="model.bin"):
    """cb(done_bytes, total_bytes, filename). Downloads to dest.tmp then renames, so half-downloads are never used."""
    files = hf_list(repo, only)
    if must and not any(p == must for p, _ in files): raise RuntimeError(f"{must} not found in {repo}")
    total, done = sum(n for _, n in files), 0
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if shutil.disk_usage(os.path.dirname(dest)).free < total * 1.1: raise OSError("Not enough disk space")
    tmp = dest + ".tmp"; os.makedirs(tmp, exist_ok=True)
    for path, size in files:
        out = os.path.join(tmp, *path.split("/")); os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.isfile(out) and os.path.getsize(out) == size: done += size; continue
        part, base, err = out + ".part", done, None
        for attempt in range(8):
            have = os.path.getsize(part) if os.path.isfile(part) else 0
            if size and have > size: os.remove(part); have = 0
            done = base + have
            try:
                if size and have == size: err = None; break
                with _open(f"{HF}/{repo}/resolve/main/{urllib.parse.quote(path)}", {"Range": f"bytes={have}-"} if have else None) as r:
                    if have and r.status != 206: have = 0; done = base
                    with open(part, "ab" if have else "wb") as f:
                        while True:
                            b = r.read(1 << 20)
                            if not b: break
                            f.write(b); done += len(b)
                            if cb: cb(done, total, path)
                if not size or os.path.getsize(part) == size: err = None; break
                err = OSError("incomplete file")
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 404): raise
                err = e
            except PermissionError: raise
            except Exception as e: err = e
            time.sleep(min(2 ** attempt, 15))
        if err: raise err
        os.replace(part, out)
    if os.path.isdir(dest): shutil.rmtree(dest, ignore_errors=True)
    for attempt in range(20):                 # Windows antivirus can lock fresh files for a moment
        try: os.replace(tmp, dest); return
        except PermissionError:
            if attempt == 19: raise
            time.sleep(1)

def why(e):
    if isinstance(e, urllib.error.HTTPError): return f"Server error (HTTP {e.code})"
    if isinstance(e, (urllib.error.URLError, TimeoutError, ConnectionError)) or "timed out" in str(e): return "No internet / firewall blocks huggingface.co"
    if isinstance(e, PermissionError): return "No permission to write the folder"
    return str(e)[:90] or e.__class__.__name__
