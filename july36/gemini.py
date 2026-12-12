"""Optional online brain: Google Gemini API (free key from Google AI Studio). Used for more accurate voice typing and translation.
The key is sent in the x-goog-api-key header (never in a URL, never written to log.txt). Everything falls back to the offline engines."""
import base64, io, json, wave, urllib.request, urllib.error
import numpy as np
from .translate import langs

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
KEY_URL = "https://aistudio.google.com/api-keys"
# "-latest" aliases follow Google's current models. If a name is gone (404) or its free quota is used up (429), the next one is tried,
# and finally the models this key can really use are asked from Google (list of models) and tried too.
MODELS = ["gemini-flash-latest", "gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-2.5-flash-lite"]
_good = None                                                  # the model that worked last time: tried first from then on
_no_think = set()                                            # models that refused the "no thinking" setting: it is left out for them from then on

class GeminiError(Exception):
    def __init__(s, msg, fatal=False, code=0): super().__init__(msg); s.fatal = fatal; s.code = code     # fatal = tell the user (bad key, quota), not just fall back silently

def _name(code): return langs.BY[code][1] if code in langs.BY else code

def _body(parts, think):
    cfg = {"temperature": 0.0}
    if think is False: cfg["thinkingConfig"] = {"thinkingBudget": 0}          # no "thinking" for plain typing: much faster answers
    return json.dumps({"contents": [{"parts": parts}], "generationConfig": cfg}).encode("utf-8")

def _once(key, m, parts, timeout):
    """One model, one answer. Errors carry the HTTP code in .code."""
    think = None if m in _no_think else False
    for _ in (0, 1):
        req = urllib.request.Request(URL.format(m), data=_body(parts, think), method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r: d = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try: msg = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", "")
            except Exception: msg = ""
            if e.code == 400 and think is False and "API key" not in msg: think = None; _no_think.add(m); continue      # this model does not accept the "no thinking" setting: ask again without it
            if e.code == 404: raise GeminiError("Model not found: " + m, False, 404)
            if e.code in (400, 401, 403) and ("API key" in msg or e.code in (401, 403)): raise GeminiError("The Gemini API key is not valid. Check it in Settings, Gemini AI.", True, 401)
            if e.code == 429: raise GeminiError("The free Gemini limit is used up for now. Try again in a minute, or later today." + (" (" + msg[:90] + ")" if msg else ""), True, 429)
            raise GeminiError(f"Gemini error {e.code}: {msg[:120]}", False, e.code)
        except (urllib.error.URLError, OSError, TimeoutError): raise GeminiError("No internet connection to Gemini", False, -1)
        try: return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()
        except (KeyError, IndexError): return ""                                          # blocked or empty answer
    raise GeminiError("Gemini did not accept the request", False, 400)

def _discover(key, skip):
    """Ask Google which models this key can use; returns a few Flash models that can generate content, newest first."""
    try:
        req = urllib.request.Request(URL.split("{}")[0].rstrip("/") + "?pageSize=200", headers={"x-goog-api-key": key})
        with urllib.request.urlopen(req, timeout=15) as r: ms = json.loads(r.read().decode("utf-8")).get("models", [])
    except Exception: return []
    out = []
    for x in ms:
        n = (x.get("name") or "").split("/", 1)[-1]
        if "flash" in n and "generateContent" in (x.get("supportedGenerationMethods") or []) and n not in skip and not any(b in n for b in ("image", "tts", "live", "native", "robotics", "computer", "thinking", "exp")): out.append(n)
    return sorted(out, reverse=True)[:4]

def _call(key, model, parts, timeout=30):
    global _good
    if not key: raise GeminiError("No Gemini API key", True)
    order = list(dict.fromkeys(([_good] if _good else []) + ([model] if model else []) + MODELS)); tried, errs = set(), []
    def run(names):
        global _good
        for m in names:
            tried.add(m)
            try: out = _once(key, m, parts, timeout); _good = m; return True, out
            except GeminiError as e:
                if e.code in (404, 429, 500, 502, 503, 504): errs.append(e); continue            # gone, quota used up or overloaded: next model
                raise
        return False, None
    ok, out = run(order)
    if not ok: ok, out = run(_discover(key, tried))
    if ok: return out
    raise next((e for e in errs if e.code == 429), errs[0] if errs else GeminiError("Gemini is not reachable"))       # show the quota message rather than a "not found" for an old name

def _wav(audio):
    a = np.asarray(audio, dtype="float32"); pk = float(np.max(np.abs(a))) if len(a) else 0.0
    if pk > 0: a = a / pk * 0.9
    b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((a * 32767).astype("<i2").tobytes())
    return b.getvalue()

PUNCT_BN = ("Punctuate exactly like a careful Bangla writer. Decide from the meaning AND the speaker's tone: "
            "a question (e.g. তুমি কী খেয়েছ, কোথায় যাচ্ছ, এটা কি ঠিক, কেন করলে, কত দাম, ভালো আছ তো) ends with ? and NEVER with ।; "
            "a statement ends with ।; an exclamation or command spoken with strong feeling ends with !; "
            "put commas (,) where a reader would pause, around vocatives, and between list items; use ? even when the speaker only raises their voice at the end. "
            "Write correct standard Bangla spelling (e.g. খেয়েছ, যাচ্ছ, করেছি, কী/কি used correctly), but keep the speaker's own words and do not rephrase or add anything.")
PUNCT_EN = ("Punctuate like a careful writer: questions end with ?, statements with ., strong feeling with !; add commas where a reader would pause; capitalise the first word of each sentence and proper names. "
            "Keep the speaker's own words; do not rephrase or add anything.")
PUNCT_ANY = "Use the correct question mark, full stop and exclamation mark of that language (a question must end with a question mark, never a full stop), and commas where a reader would pause. "

def transcribe(audio, lang, key, model=""):
    """audio: float32 mono 16 kHz. Returns the text ('' if no speech). The text comes back already punctuated."""
    if len(audio) == 0 or float(np.max(np.abs(audio))) < 0.005: return None
    if lang == "bn": ask = "Transcribe the speech in this audio in Bangla (Bengali script). Words the speaker says in English stay in English letters. " + PUNCT_BN
    elif lang == "en": ask = "Transcribe the speech in this audio exactly as spoken, in English. " + PUNCT_EN
    else: ask = f"Transcribe the speech in this audio exactly as spoken, in {_name(lang)}. " + PUNCT_ANY
    ask += " Output ONLY the transcript text, with no quotes, no labels and no comments. If there is no speech, output nothing."
    return _call(key, model, [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(_wav(audio)).decode("ascii")}}, {"text": ask}])

def translate(text, src, tgt, key, model=""):
    frm = "the source language (detect it)" if src == "auto" else _name(src)
    punct = PUNCT_BN.split(" Write correct")[0] if tgt == "bn" else PUNCT_ANY
    ask = (f"Translate the text between <<< and >>> from {frm} to {_name(tgt)}. Keep the meaning, tone and line breaks. Make the translation natural and fluent, as a native speaker would write it. "
           f"{punct} Output ONLY the translation, nothing else.\n<<<\n{text}\n>>>")
    out = _call(key, model, [{"text": ask}])
    if not out: raise GeminiError("Gemini returned no translation")
    return out

def test(key, model=""):
    return _call(key, model, [{"text": "Reply with the single word: OK"}], 15)
