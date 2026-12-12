"""Optional online brain: Google Gemini API (free key from Google AI Studio). Used for more accurate voice typing and translation.
The key is sent in the x-goog-api-key header (never in a URL, never written to log.txt). Everything falls back to the offline engines."""
import base64, io, json, wave, urllib.request, urllib.error
import numpy as np
from .translate import langs

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
KEY_URL = "https://aistudio.google.com/api-keys"
MODELS = ["gemini-flash-latest", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]          # "-latest" is an alias Google keeps pointing at the current Flash model

class GeminiError(Exception):
    def __init__(s, msg, fatal=False): super().__init__(msg); s.fatal = fatal           # fatal = tell the user (bad key, quota), not just fall back silently

def _name(code): return langs.BY[code][1] if code in langs.BY else code

import os, shutil, subprocess, tempfile
_use_curl = False

def _curl(url, body, key, timeout):
    exe = shutil.which("curl")
    if not exe: raise OSError("curl not found")
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "wb") as f: f.write(body)
        cfg = 'header = "Content-Type: application/json"\nheader = "x-goog-api-key: %s"\n' % "".join(c for c in key if c.isalnum() or c in "._-")
        r = subprocess.run([exe, "-sS", "--connect-timeout", "10", "--max-time", str(timeout), "--data-binary", "@" + path,
                            "-w", "\n%{http_code}", "-K", "-", url], input=cfg.encode("utf-8"), capture_output=True,
                           timeout=timeout + 5, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode: raise OSError(r.stderr.decode("utf-8", "replace").strip()[:100])
        out, code = r.stdout.rsplit(b"\n", 1)
        return int(code), out
    finally: os.remove(path)

def _post(url, body, key, timeout):
    global _use_curl
    first = None
    if not _use_curl:
        req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r: return 200, r.read()
        except urllib.error.HTTPError as e: return e.code, e.read()
        except (urllib.error.URLError, OSError) as e: first = str(getattr(e, "reason", e))[:100]
    try: res = _curl(url, body, key, timeout)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        _use_curl = False
        raise GeminiError("No connection to Gemini: " + (first or str(e)[:100]))
    _use_curl = True
    return res

def _call(key, model, parts, timeout=30):
    if not key: raise GeminiError("No Gemini API key", True)
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.0}}).encode("utf-8"); last = None
    for m in dict.fromkeys([model] + MODELS if model else MODELS):
        code, raw = _post(URL.format(m), body, key, timeout)
        if code != 200:
            try: msg = json.loads(raw.decode("utf-8")).get("error", {}).get("message", "")
            except Exception: msg = ""
            if code in (404, 500, 503): last = GeminiError(f"Gemini is busy or unavailable ({code}). Try again in a minute."); continue
            if code in (400, 401, 403) and ("API key" in msg or code in (401, 403)): raise GeminiError("The Gemini API key is not valid. Check it in Settings, Gemini AI.", True)
            if code == 429: raise GeminiError("The free Gemini limit is used up for now. Try again in a minute, or later today.", True)
            raise GeminiError(f"Gemini error {code}: {msg[:120]}")
        d = json.loads(raw.decode("utf-8"))
        try: return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()
        except (KeyError, IndexError): return ""                                          # blocked or empty answer
    raise last or GeminiError("Gemini is not reachable")

def _wav(audio):
    a = np.asarray(audio, dtype="float32"); pk = float(np.max(np.abs(a))) if len(a) else 0.0
    if pk > 0: a = a / pk * 0.9
    b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((a * 32767).astype("<i2").tobytes())
    return b.getvalue()

def transcribe(audio, lang, key, model=""):
    """audio: float32 mono 16 kHz. Returns the text ('' if no speech)."""
    if len(audio) == 0 or float(np.max(np.abs(audio))) < 0.005: return None
    if lang == "bn": ask = "Transcribe the speech in this audio exactly as spoken, in Bangla (Bengali script). Keep words the speaker says in English in English letters. Add natural punctuation, using । for full stops."
    else: ask = f"Transcribe the speech in this audio exactly as spoken, in {_name(lang)}. Add natural punctuation and capital letters."
    ask += " Output ONLY the transcript, no quotes and no comments. If there is no speech, output nothing."
    return _call(key, model, [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(_wav(audio)).decode("ascii")}}, {"text": ask}])

def translate(text, src, tgt, key, model=""):
    frm = "the source language (detect it)" if src == "auto" else _name(src)
    ask = f"Translate the text between <<< and >>> from {frm} to {_name(tgt)}. Keep the meaning, tone and line breaks. Output ONLY the translation.\n<<<\n{text}\n>>>"
    out = _call(key, model, [{"text": ask}])
    if not out: raise GeminiError("Gemini returned no translation")
    return out

def test(key, model=""):
    return _call(key, model, [{"text": "Reply with the single word: OK"}], 15)
