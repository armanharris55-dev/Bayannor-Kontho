"""Translation: online (Google web endpoint) when the internet works, offline NLLB-200 (CTranslate2) otherwise."""
import gc, json, os, re, threading, time, traceback, urllib.parse, urllib.request
from ..settings import DATA, MODEL_DIRS, log
from ..hf import hf_download
from . import langs

NLLB_REPO = "entai2965/nllb-200-distilled-600M-ctranslate2"      # CC-BY-NC 4.0 (non-commercial), ~2.5 GB
NLLB_FILES = ["config.json", "model.bin", "shared_vocabulary.json", "sentencepiece.bpe.model"]

class TranslateError(Exception): pass

def nllb_path():
    for b in MODEL_DIRS:
        p = os.path.join(b, "nllb")
        if os.path.isfile(os.path.join(p, "model.bin")) and os.path.isfile(os.path.join(p, "sentencepiece.bpe.model")): return p
    return None

def download_offline_pack(cb=None):
    hf_download(NLLB_REPO, os.path.join(DATA, "models", "nllb"), cb, only=NLLB_FILES)

def detect(text):
    """Very small script-based detector, used only for 'Auto-detect' when offline."""
    for ch in text:
        o = ord(ch)
        if 0x0980 <= o <= 0x09FF: return "bn"
        if 0x0900 <= o <= 0x097F: return "hi"
        if 0x0600 <= o <= 0x06FF: return "ar"
        if 0x4E00 <= o <= 0x9FFF: return "zh"
        if 0x3040 <= o <= 0x30FF: return "ja"
        if 0xAC00 <= o <= 0xD7AF: return "ko"
        if 0x0400 <= o <= 0x04FF: return "ru"
        if 0x0B80 <= o <= 0x0BFF: return "ta"
    return "en"

def _chunks(text, limit=1500):
    parts, cur = re.split(r"(?<=[.!?।؟\n])\s*", text), ""
    for p in parts:
        if cur and len(cur) + len(p) > limit: yield cur; cur = ""
        cur += p + " "
    if cur.strip(): yield cur.strip()

def online(text, src, tgt, timeout=6):
    g_src = "auto" if src == "auto" else langs.BY[src][3]; g_tgt = langs.BY[tgt][3]; out = []
    for ch in _chunks(text):
        url = "https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=%s&tl=%s&q=%s" % (g_src, g_tgt, urllib.parse.quote(ch))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r: data = json.loads(r.read().decode("utf-8"))
        out.append("".join(seg[0] for seg in data[0] if seg and seg[0]))
    return " ".join(x.strip() for x in out).strip()

class Offline:
    """Offline NLLB translator. Loaded the first time it is needed (or when the Translate popup opens) and released after idle minutes, so it does not sit in RAM all day."""
    def __init__(s, cfg=None):
        s.t = s.sp = None; s.lock = threading.Lock(); s.cfg = cfg if cfg is not None else {}; s.last = time.time(); s.busy = 0
        threading.Thread(target=s._janitor, daemon=True).start()
    def _janitor(s):
        while True:
            time.sleep(30)
            try:
                mins = float(s.cfg.get("model_idle_min", 10) or 0)
                if mins > 0 and s.t is not None and not s.busy and time.time() - s.last > mins * 60:
                    with s.lock: s.t = s.sp = None
                    gc.collect()
            except Exception: pass
    def _load(s):
        with s.lock:
            if s.t: return
            p = nllb_path()
            if not p: raise TranslateError("Offline translation pack is not installed (Settings > Translation).")
            import ctranslate2, sentencepiece
            try: gpu = s.cfg.get("device") == "cuda" and ctranslate2.get_cuda_device_count() > 0          # graphics card only when the user chose it
            except Exception: gpu = False
            s.t = ctranslate2.Translator(p, device="cuda" if gpu else "cpu", compute_type="float16" if gpu else "int8", inter_threads=1, intra_threads=max(2, min(4, os.cpu_count() or 2)))
            s.sp = sentencepiece.SentencePieceProcessor(); s.sp.load(os.path.join(p, "sentencepiece.bpe.model"))
    def preload(s):
        """Load the offline translation model in the background at start-up, so the first translation is instant. Also primes it with a tiny sentence."""
        try:
            if nllb_path(): s._load(); s.run("Hello", "en", "bn")
        except Exception: log(traceback.format_exc())
    def run(s, text, src, tgt):
        s.busy += 1
        try: return s._run(text, src, tgt)
        finally: s.busy -= 1; s.last = time.time()
    def _run(s, text, src, tgt):
        s._load(); s.last = time.time()
        if src == "auto": src = detect(text)
        a, b = langs.BY[src][4], langs.BY[tgt][4]; out = []
        for ch in _chunks(text, 400):
            toks = [a] + s.sp.encode(ch, out_type=str) + ["</s>"]
            r = s.t.translate_batch([toks], target_prefix=[[b]], beam_size=1, max_decoding_length=400)
            out.append(s.sp.decode(r[0].hypotheses[0][1:]))
        return " ".join(out).strip()

class Translator:
    def __init__(s, cfg): s.cfg, s.off = cfg, Offline(cfg)
    def translate(s, text, src, tgt):
        """src may be 'auto'. Returns (translated_text, mode) with mode 'online' or 'offline'."""
        if not text.strip() or src == tgt: return text, "none"
        def offline():
            try: return s.off.run(text, src, tgt), "offline"
            except TranslateError: raise
            except Exception: log(traceback.format_exc()); raise TranslateError("Offline translation failed (see log.txt)")
        if s.cfg.get("mode") != "cloud":                                   # OFFLINE mode: this computer only, the internet is never touched
            if not nllb_path(): raise TranslateError("Offline mode: the offline translation pack is not installed (Settings > Translation).")
            return offline()
        err = None                                                         # CLOUD mode: Gemini; if it is unreachable, fall back
        if not s.cfg.get("gemini_key"): err = "Cloud mode needs a Gemini key (Settings > Gemini AI)."
        else:
            try:
                from .. import gemini
                return gemini.translate(text, src, tgt, s.cfg["gemini_key"], s.cfg.get("gemini_model", "")), "gemini"
            except Exception as e: err = str(e) or "Gemini failed"; log("gemini translate failed: " + repr(e)[:200])
        if nllb_path(): return offline()
        if s.cfg.get("tr_online", True):
            try: return online(text, src, tgt), "online"
            except Exception as e: log("online translate failed: " + repr(e))
        raise TranslateError(err)
