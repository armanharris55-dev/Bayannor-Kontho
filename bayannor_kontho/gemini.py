"""Optional online brain: Google Gemini API (free key from Google AI Studio). Used for more accurate voice typing and translation.
The key is sent in the x-goog-api-key header (never in a URL, never written to log.txt). Everything falls back to the offline engines."""
import base64, http.client, io, json, threading, wave
import numpy as np
from .translate import langs

HOST = "generativelanguage.googleapis.com"
PATH = "/v1beta/models/{}:generateContent"
KEY_URL = "https://aistudio.google.com/api-keys"
# Speed first. Voice: a Flash model (best Bangla hearing). Translation: Flash-Lite (about 2x faster). "-latest" aliases always point to the current model.
ASR_MODELS = ["gemini-flash-latest", "gemini-2.5-flash"]
TR_MODELS = ["gemini-flash-lite-latest", "gemini-2.5-flash-lite", "gemini-flash-latest"]
# New Gemini 3 models THINK by default (slow); they want thinkingLevel. Gemini 2.5 wants thinkingBudget. We try them in order and remember what worked.
THINK_TRIES = ({"thinkingLevel": "minimal"}, {"thinkingBudget": 0}, None)
_think, _bad = {}, set()                 # model -> index into THINK_TRIES that the model accepted ; models that do not exist

class GeminiError(Exception):
    def __init__(s, msg, fatal=False): super().__init__(msg); s.fatal = fatal           # fatal = tell the user (bad key, quota), not just fall back silently

def _name(code): return langs.BY[code][1] if code in langs.BY else code

# One persistent HTTPS connection (keep-alive): the TLS handshake (~0.3-0.6 s) is paid once, not on every sentence.
_conns = {"main": [None, threading.Lock()], "live": [None, threading.Lock()]}      # the live caption has its OWN connection: it can never make the final answer wait
def _http(body, key, model, timeout, which="main"):
    slot = _conns[which]; _clock = slot[1]
    hdr = {"Content-Type": "application/json", "x-goog-api-key": key, "Accept-Encoding": "identity"}
    with _clock:
        for attempt in (0, 1):
            try:
                if slot[0] is None: slot[0] = http.client.HTTPSConnection(HOST, timeout=timeout)
                c = slot[0]; c.timeout = timeout
                if c.sock: c.sock.settimeout(timeout)
                c.request("POST", PATH.format(model), body=body, headers=hdr)
                r = c.getresponse(); data = r.read(); return r.status, data
            except (http.client.HTTPException, OSError):          # stale keep-alive connection: reconnect once
                try: slot[0].close()
                except Exception: pass
                slot[0] = None
                if attempt: raise
def warm(key):
    """Open the connection in the background right after start-up / mode switch, so the first sentence is already fast."""
    if not key: return
    def run():
        for w in ("main", "live"):
            try:
                with _conns[w][1]:
                    if _conns[w][0] is None: _conns[w][0] = http.client.HTTPSConnection(HOST, timeout=10)
                    _conns[w][0].connect()
            except Exception: pass
    threading.Thread(target=run, daemon=True).start()

def _body(parts, think, max_tokens):
    cfg = {"temperature": 0.0, "maxOutputTokens": max_tokens}
    if think: cfg["thinkingConfig"] = think
    return json.dumps({"contents": [{"parts": parts}], "generationConfig": cfg}).encode("utf-8")

def _call(key, models, parts, timeout=25, max_tokens=1024, which="main"):
    if not key: raise GeminiError("No Gemini API key", True)
    if isinstance(models, str): models = [models]
    last = None
    for m in dict.fromkeys([x for x in models if x]):
      if m in _bad: continue
      ti = _think.get(m, 0)
      while ti < len(THINK_TRIES):
        try: st, raw = _http(_body(parts, THINK_TRIES[ti], max_tokens), key, m, timeout, which)
        except (http.client.HTTPException, OSError, TimeoutError): raise GeminiError("No internet connection to Gemini")
        if st == 200:
            _think[m] = ti
            try: d = json.loads(raw.decode("utf-8")); return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"] if not p.get("thought")).strip()
            except (KeyError, IndexError, ValueError): return ""                  # blocked or empty answer
        try: msg = json.loads(raw.decode("utf-8")).get("error", {}).get("message", "")
        except Exception: msg = ""
        if st == 400 and ("think" in msg.lower() or "budget" in msg.lower() or "level" in msg.lower()): ti += 1; continue      # this model wants the other thinking setting
        if st == 404: _bad.add(m); last = GeminiError("Model not found: " + m); break
        if st in (400, 401, 403) and ("API key" in msg or st in (401, 403)): raise GeminiError("The Gemini API key is not valid. Check it in Settings, Gemini AI.", True)
        if st == 429: raise GeminiError("The free Gemini limit is used up for now. Try again in a minute, or later today.", True)
        if st >= 500: last = GeminiError(f"Gemini is busy ({st})"); break           # try the next model
        raise GeminiError(f"Gemini error {st}: {msg[:120]}")
    raise last or GeminiError("Gemini is not reachable")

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

TTS_MODELS = ("gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts", "gemini-2.5-pro-preview-tts")
def tts(text, key, voice="Kore"):
    """Speak a short line with Gemini. Returns (16-bit mono PCM bytes, sample rate)."""
    if not key: raise GeminiError("No Gemini API key", True)
    body = json.dumps({"contents": [{"parts": [{"text": "Say this warmly, short and friendly: " + text}]}],
                       "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode("utf-8")
    last = None
    for m in TTS_MODELS:
        try: st, raw = _http(body, key, m, 40, "live")
        except (http.client.HTTPException, OSError, TimeoutError): raise GeminiError("No internet connection to Gemini")
        if st == 200:
            try:
                part = json.loads(raw.decode("utf-8"))["candidates"][0]["content"]["parts"][0]["inlineData"]; mime = part.get("mimeType", "") or part.get("mime_type", "")
                rate = 24000
                if "rate=" in mime:
                    try: rate = int(mime.split("rate=")[1].split(";")[0])
                    except ValueError: pass
                return base64.b64decode(part["data"]), rate
            except (KeyError, IndexError, ValueError): last = GeminiError("Gemini returned no audio"); continue
        if st == 429: raise GeminiError("The free Gemini limit is used up for now.", True)
        if st in (401, 403): raise GeminiError("The Gemini API key is not valid.", True)
        last = GeminiError(f"voice model {m}: {st}")
    raise last or GeminiError("Gemini voice is not available")

def _models(user, default): return ([user] if user else []) + default

def _trim(audio):
    try:
        from .stt import trim_silence; return trim_silence(np.asarray(audio, dtype="float32"))      # less audio to upload and to listen to = faster answer
    except Exception: return audio

def _audio_part(audio): return {"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(_wav(_trim(audio))).decode("ascii")}}

def _asr_ask(lang):
    if lang == "bn": return "Transcribe the speech in this audio in Bangla (Bengali script). Words the speaker says in English stay in English letters. " + PUNCT_BN
    if lang == "en": return "Transcribe the speech in this audio exactly as spoken, in English. " + PUNCT_EN
    return f"Transcribe the speech in this audio exactly as spoken, in {_name(lang)}. " + PUNCT_ANY

def transcribe(audio, lang, key, model="", live=False):
    """audio: float32 mono 16 kHz. Returns the text ('' if no speech). The text comes back already punctuated."""
    if len(audio) == 0 or float(np.max(np.abs(audio))) < 0.005: return None
    ask = _asr_ask(lang) + " Output ONLY the transcript text, with no quotes, no labels and no comments. If there is no speech, output nothing."
    return _call(key, _models(model, ASR_MODELS), [_audio_part(audio), {"text": ask}], max_tokens=1024, which="live" if live else "main")

def transcribe_translate(audio, src, tgt, key, model=""):
    """Voice translation in ONE request (listen + translate): half the waiting time of recognise-then-translate. src may be 'auto'."""
    if len(audio) == 0 or float(np.max(np.abs(audio))) < 0.005: return None
    frm = "the language spoken (detect it)" if src == "auto" else _name(src)
    punct = PUNCT_BN.split(" Write correct")[0] if tgt == "bn" else PUNCT_ANY
    ask = (f"Listen to this audio (speech in {frm}) and translate what is said into {_name(tgt)}. Make it natural and fluent, as a native speaker would write it. "
           f"{punct} Output ONLY the translation, with no quotes, labels or comments. If there is no speech, output nothing.")
    return _call(key, _models(model, ASR_MODELS), [_audio_part(audio), {"text": ask}], max_tokens=1024)

def translate(text, src, tgt, key, model=""):
    frm = "the source language (detect it)" if src == "auto" else _name(src)
    punct = PUNCT_BN.split(" Write correct")[0] if tgt == "bn" else PUNCT_ANY
    ask = (f"Translate the text between <<< and >>> from {frm} to {_name(tgt)}. Keep the meaning, tone and line breaks. Make the translation natural and fluent, as a native speaker would write it. "
           f"{punct} Output ONLY the translation, nothing else.\n<<<\n{text}\n>>>")
    out = _call(key, _models(model, TR_MODELS), [{"text": ask}], max_tokens=min(8192, 256 + len(text) * 4))
    if not out: raise GeminiError("Gemini returned no translation")
    return out

def test(key, model=""):
    return _call(key, _models(model, TR_MODELS), [{"text": "Reply with the single word: OK"}], 15, 16)
