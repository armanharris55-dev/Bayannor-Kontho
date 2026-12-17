"""Spoken prompts, like Siri: "Yes, go ahead" / "জি বলুন" when you press the key, "Thank you" / "ধন্যবাদ" when you let go.
The voice is made once by Gemini (needs your key; Bangla and English), saved in the data folder, then played instantly and offline. English also
falls back to the built-in Windows voice. While a prompt plays, the first moments of the recording are dropped so the app never types its own voice."""
import hashlib, os, random, subprocess, sys, threading, time, wave
from .settings import DATA, log

LINES = {"listen": {"bn": ("জি বলুন",), "en": ("Yes, go ahead",)},
         "thanks": {"bn": ("ধন্যবাদ", "ঠিক আছে"), "en": ("Thank you", "Got it")}}
DIR = os.path.join(DATA, "voice")
busy_until = 0.0
_started = set()

def _file(text): return os.path.join(DIR, hashlib.sha1(("v1|" + text).encode("utf-8")).hexdigest()[:14] + ".wav")
def _lang(cfg): return "bn" if cfg.get("ui_lang") == "bn" else "en"
def enabled(cfg):
    from . import features
    return sys.platform == "win32" and bool(cfg.get("orb", True)) and bool(cfg.get("voice_say", True)) and features.on("spoken_prompts")
def _ready(kind, cfg): return [p for p in (_file(t) for t in LINES[kind][_lang(cfg)]) if os.path.isfile(p)]
def available(cfg, kind): return enabled(cfg) and bool(_ready(kind, cfg))
def _dur(path):
    try:
        with wave.open(path, "rb") as w: return w.getnframes() / float(w.getframerate())
    except Exception: return 1.0

def say(kind, cfg):
    """Play one prompt. Returns how many seconds it lasts (0 = nothing was played, the orb then shows the words instead)."""
    global busy_until
    if not enabled(cfg): return 0.0
    r = _ready(kind, cfg)
    if not r: prefetch(cfg, _online); return 0.0
    path = random.choice(r); d = _dur(path)
    try:
        import winsound; winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception: return 0.0
    busy_until = time.time() + d + 0.15; return d

def cut_seconds(t0):
    """How much of a recording that began at t0 is the app's own prompt (to be thrown away)."""
    c = busy_until - t0; return c if 0.0 < c < 4.0 else 0.0

_online = False
def prefetch(cfg, online):
    from . import features
    if not features.on("voice_mode"): return
    """Make the prompts in the background if they are missing (Gemini voice when Cloud + key, else the Windows voice for English)."""
    global _online; _online = bool(online)
    if not enabled(cfg): return
    lang = _lang(cfg); tag = (lang, _online)
    todo = [t for k in LINES for t in LINES[k][lang] if not os.path.isfile(_file(t))]
    if not todo or tag in _started: return
    _started.add(tag); threading.Thread(target=_make, args=(todo, lang, cfg.get("gemini_key", ""), _online), daemon=True).start()

def _write(path, pcm, rate):
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)

def _sapi(text, out):
    ps = "Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('{}'); $s.Speak('{}'); $s.Dispose()".format(out.replace("'", "''"), text.replace("'", "''"))
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], timeout=40, creationflags=0x08000000, capture_output=True)

def _make(todo, lang, key, online):
    try: os.makedirs(DIR, exist_ok=True)
    except OSError: return
    from . import gemini
    for text in todo:
        out = _file(text); ok = False
        if online and key:
            try:
                pcm, rate = gemini.tts(text, key); _write(out, pcm, rate); ok = True
            except Exception as e:
                log("voice prompt (Gemini): " + str(e)[:160])
                if "limit" in str(e).lower(): return
        if not ok and lang == "en":
            try: _sapi(text, out)
            except Exception as e: log("voice prompt (Windows): " + str(e)[:160])
