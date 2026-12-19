"""Speech-to-text with faster-whisper (offline once the model is on disk)."""
import gc, os, re, threading, time, traceback
import numpy as np
from ..settings import MODEL_DIRS, DATA, log
from ..hf import hf_download, why
from .. import mem

# Bangla: fine-tuned medium models (first one that downloads wins). English / other languages: multilingual Whisper.
MODELS = {"bn": ["bytx/tugstugi-medium-bn-ct2", "SayedShaun/bengali-whisper-medium-ct2"],
          "small": ["Systran/faster-whisper-small"], "medium": ["Systran/faster-whisper-medium"], "turbo": ["deepdml/faster-whisper-large-v3-turbo-ct2", "mobiuslabsgmbh/faster-whisper-large-v3-turbo"]}
SIZE_TXT = {"bn": "~1.5 GB", "small": "~0.5 GB", "medium": "~1.5 GB", "turbo": "~1.6 GB"}

def mpath(key):
    for b in MODEL_DIRS:
        p = os.path.join(b, key)
        if os.path.isfile(os.path.join(p, "model.bin")): return p
    return None

def model_key(lang, cfg):
    k = cfg.get("model_en", "small"); return "bn" if lang == "bn" else (k if k in MODELS and k != "bn" else "small")

def clean(t, lang="bn", punct=True, gemini=False):
    if gemini:                                    # Gemini already punctuated the text (? for questions, । for statements): only tidy the spaces
        return re.sub(r"[ \t]+", " ", t).strip()
    out = []
    for x in t.split():
        if len(out) >= 2 and out[-1] == x and out[-2] == x: continue     # whisper stutter loops
        out.append(x)
    h = len(out) // 2
    if len(out) >= 4 and len(out) % 2 == 0 and out[:h] == out[h:]: out = out[:h]
    t = " ".join(out).strip()
    if lang == "bn":
        t = re.sub(r"\s*(দাঁড়ি|দাড়ি)(?![ঀ-৿])", "।", t); t = re.sub(r"\s*কমা(?![ঀ-৿])", ",", t)
        t = re.sub(r"\s*প্রশ্নবোধক চিহ্ন", "?", t); t = t.replace("নতুন লাইন", "\n")
    elif lang == "en":
        t = re.sub(r"\s*\b(period|full stop)\b\.?", ".", t, flags=re.I); t = re.sub(r"\s*\bcomma\b,?", ",", t, flags=re.I)
        t = re.sub(r"\s*\bquestion mark\b\??", "?", t, flags=re.I); t = re.sub(r"\s*\bnew line\b", "\n", t, flags=re.I)
    t = t.strip()
    if punct and t and t[-1] not in "।?!.,\n":
        t += "।" if lang == "bn" else ("." if lang == "en" else "")
    if punct and lang == "en" and t: t = t[0].upper() + t[1:]
    return t

def trim_silence(a, sr=16000):
    """Light replacement for Silero VAD (which needs the 16 MB onnxruntime): cut leading/trailing silence so Whisper
    does not hallucinate on quiet audio. Keeps ~0.2 s before and ~0.3 s after the speech."""
    n = int(0.03 * sr)
    if len(a) < 6 * n: return a
    fr = a[:len(a) // n * n].reshape(-1, n); e = np.sqrt((fr ** 2).mean(1))
    thr = max(float(np.percentile(e, 10)) * 3.0, float(e.max()) * 0.04)
    idx = np.where(e > thr)[0]
    if len(idx) == 0: return a
    return a[max(0, idx[0] - 7) * n: (idx[-1] + 11) * n]

class _TokProxy:
    """faster-whisper asks its tokenizer for token_to_id(). Some tokenizers builds (or a half-bundled one) do not offer it; this wrapper answers
    from the vocabulary instead, and passes every other call straight through, so the offline model always works."""
    def __init__(s, tok): s._t = tok; s._v = None
    def __getattr__(s, n): return getattr(s._t, n)
    def token_to_id(s, token):
        f = getattr(s._t, "token_to_id", None)
        if f is not None:
            try: return f(token)
            except Exception: pass
        if s._v is None:
            try: s._v = s._t.get_vocab(True)
            except TypeError: s._v = s._t.get_vocab()
        if token in s._v: return s._v[token]
        try: return s._t.encode(token, add_special_tokens=False).ids[0]
        except Exception: return None

def _fix_tokenizer(m):
    try:
        t = m.hf_tokenizer
        if not isinstance(t, _TokProxy) and not (hasattr(t, "token_to_id") and hasattr(t, "get_vocab")):
            try: import tokenizers; log(f"tokenizers {getattr(tokenizers, '__version__', '?')} {type(t)}: {[n for n in dir(t) if not n.startswith('_')][:40]}")
            except Exception: pass
            m.hf_tokenizer = _TokProxy(t)
    except Exception: log(traceback.format_exc())

class Engine:
    def __init__(s, cfg):
        s.cfg, s.models, s.locks, s.gpu, s.sup = cfg, {}, {}, False, {}
        s.last, s.busy = time.time(), 0
        threading.Thread(target=s._janitor, daemon=True).start()
    def _janitor(s):
        """Low-memory mode: when nobody has used voice typing for a while, the speech model is released (RAM goes back to Windows).
        The next time you speak it loads again in a few seconds. cfg "model_idle_min" (default 10; 0 = keep it loaded)."""
        while True:
            time.sleep(30)
            try:
                mins = float(s.cfg.get("model_idle_min", 10) or 0)
                if mins > 0 and s.models and not s.busy and time.time() - s.last > mins * 60:
                    s.models.clear(); s.sup.clear(); mem.trim()
            except Exception: pass
    def have(s, key): return mpath(key) is not None

    def ensure(s, key, cb=None):
        """Make sure model `key` is on disk (download if needed). cb(pct, text). Raises on failure."""
        if s.have(key): return
        last = None
        for repo in MODELS[key]:
            try:
                dest = os.path.join(DATA, "models", key)
                def p(done, total, name): 
                    if cb and total: cb(int(done * 100 / total), f"Downloading speech model ({SIZE_TXT[key]})…")
                if cb: cb(0, f"Downloading speech model ({SIZE_TXT[key]})…")
                hf_download(repo, dest, p); return
            except Exception as e: last = e; log(f"model {repo}: {traceback.format_exc()}")
        raise RuntimeError(why(last))

    def load(s, key, cb=None):
        with s.locks.setdefault(key, threading.Lock()):       # one lock per model: downloading Bangla never blocks English
            if key in s.models: return s.models[key]
            s.ensure(key, cb)
            if s.models: s.models.clear(); s.sup.clear(); mem.trim()                        # only ONE voice model in RAM at a time (two together caused 'failed to allocate memory')
            if cb: cb(100, "Loading speech engine…")
            from faster_whisper import WhisperModel
            try:
                import ctranslate2; s.gpu = s.cfg.get("device") == "cuda" and ctranslate2.get_cuda_device_count() > 0     # the graphics card is used only when YOU choose it in Settings
            except Exception: s.gpu = False
            p, th = mpath(key), max(2, min(6, (os.cpu_count() or 4) - 1))                  # most of the CPU, one core stays free for Windows
            try: m = WhisperModel(p, device="cuda" if s.gpu else "cpu", compute_type="float16" if s.gpu else "int8", cpu_threads=th)
            except MemoryError: raise RuntimeError("Not enough free memory for this model. Close other programs or use the Small model.")
            except Exception as e:
                if "alloc" in str(e).lower() and not s.gpu: raise RuntimeError("Not enough free memory for this model. Close other programs or use the Small model.")
                if not s.gpu: raise
                s.gpu = False; m = WhisperModel(p, device="cpu", compute_type="int8", cpu_threads=th)
            _fix_tokenizer(m)
            try: list(m.transcribe(np.zeros(16000, dtype="float32"), language="bn" if key == "bn" else "en", beam_size=1, without_timestamps=True, vad_filter=False)[0])    # warm-up: the first real sentence is not slower than the rest
            except Exception: pass
            s.models[key] = m; mem.trim(); return m

    def _devanagari_ids(s, m):
        """Stop the Bangla model from drifting into Hindi script."""
        if id(m) in s.sup: return s.sup[id(m)]
        ids = []
        try:
            bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256)); cs = bs[:]; n = 0
            for b in range(256):
                if b not in bs: bs.append(b); cs.append(256 + n); n += 1
            dec = {chr(c): b for b, c in zip(bs, cs)}
            for tok, i in m.hf_tokenizer.get_vocab().items():
                try: bt = bytes(dec[ch] for ch in tok)
                except KeyError: continue
                if b"\xe0\xa4" in bt or b"\xe0\xa5" in bt: ids.append(i)
        except Exception: log(traceback.format_exc())
        s.sup[id(m)] = ids; return ids

    def transcribe(s, audio, lang):
        """Returns None if the microphone delivered silence, "" if no speech was recognised, else the text."""
        peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
        if peak < 0.005: return None
        audio = trim_silence((audio / peak * 0.9).astype("float32")); dur = len(audio) / 16000
        s.busy += 1
        try: return s._run(audio, lang, dur)
        finally: s.busy -= 1; s.last = time.time()
    def _run(s, audio, lang, dur):
        m = s.load(model_key(lang, s.cfg)); s.last = time.time()
        sup = [-1] + (s._devanagari_ids(m) if lang == "bn" else [])
        segs, _ = m.transcribe(audio, language=lang, task="transcribe", beam_size=5 if s.gpu else 3, best_of=3, suppress_tokens=sup,
                               temperature=[0.0, 0.2, 0.4], compression_ratio_threshold=2.0, log_prob_threshold=-1.0,
                               no_speech_threshold=0.6, vad_filter=False, without_timestamps=True, condition_on_previous_text=False, repetition_penalty=1.1,
                               no_repeat_ngram_size=4, initial_prompt=(getattr(s, "hint", "") or None), max_new_tokens=int(min(220, max(30, dur * 12))))
        return "".join(x.text for x in segs).strip()
