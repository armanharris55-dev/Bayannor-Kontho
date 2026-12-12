"""Optional online brain: Google Gemini API (free key from Google AI Studio). Used for more accurate voice typing and translation.
The key is sent in the x-goog-api-key header (never in a URL, never written to log.txt). Everything falls back to the offline engines."""
import base64, io, json, wave, urllib.request, urllib.error
import numpy as np
from .translate import langs

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
KEY_URL = "https://aistudio.google.com/api-keys"
MODELS = ["gemini-flash-latest", "gemini-2.5-flash"]          # "-latest" is an alias Google keeps pointing at the current Flash model

class GeminiError(Exception):
    def __init__(s, msg, fatal=False): super().__init__(msg); s.fatal = fatal           # fatal = tell the user (bad key, quota), not just fall back silently

def _name(code): return langs.BY[code][1] if code in langs.BY else code

def _call(key, model, parts, timeout=30):
    if not key: raise GeminiError("No Gemini API key", True)
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.0}}).encode("utf-8"); last = None
    for m in dict.fromkeys([model] + MODELS if model else MODELS):
        req = urllib.request.Request(URL.format(m), data=body, method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r: d = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try: msg = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", "")
            except Exception: msg = ""
            if e.code == 404: last = GeminiError("Model not found: " + m); continue
            if e.code in (400, 401, 403) and ("API key" in msg or e.code in (401, 403)): raise GeminiError("The Gemini API key is not valid. Check it in Settings, Gemini AI.", True)
            if e.code == 429: raise GeminiError("The free Gemini limit is used up for now. Try again in a minute, or later today.", True)
            raise GeminiError(f"Gemini error {e.code}: {msg[:120]}")
        except (urllib.error.URLError, OSError, TimeoutError): raise GeminiError("No internet connection to Gemini")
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
