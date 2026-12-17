"""Microphone capture (sounddevice). Push-to-talk: record only between start() and stop()."""
import numpy as np
try:
    import sounddevice as sd
    SD_ERR = None
except Exception as _e:          # PortAudio missing, etc.
    sd, SD_ERR = None, _e
SR = 16000

def input_devices():
    """[(index, name)] of microphones on the default Windows host API (no duplicates)."""
    if sd is None: return []
    out, seen = [], set()
    try:
        api = sd.query_hostapis(sd.default.hostapi)["name"] if sd.default.hostapi >= 0 else None
        for i, d in enumerate(sd.query_devices()):
            if d["max_input_channels"] < 1: continue
            if api and sd.query_hostapis(d["hostapi"])["name"] != api: continue
            if d["name"] in seen or "Stereo Mix" in d["name"] or "Sound Mapper" in d["name"] or "Primary Sound" in d["name"]: continue
            seen.add(d["name"]); out.append((i, d["name"]))
    except Exception: pass
    return out

HEADSET = ("headset", "headphone", "hands-free", "handsfree", "bluetooth", "airpods", "earbud", "earphone", "buds")

def refresh():
    """Re-scan the sound devices (PortAudio caches the list at start-up). Call only while no stream is open."""
    if sd is None: return
    try: sd._terminate(); sd._initialize()
    except Exception: pass

def pick(name="", prefer_headset=True):
    """Device index to record from. A device chosen by name wins while it is plugged in; otherwise a connected headset
    (if allowed); otherwise None = whatever Windows currently uses as the default microphone."""
    i = resolve(name)
    if i is not None: return i
    if prefer_headset:
        for idx, n in input_devices():
            if any(k in n.lower() for k in HEADSET): return idx
    return None

def resolve(name):
    if not name: return None
    for i, n in input_devices():
        if n == name: return i
    return None

def _resample(x, sr):
    if sr == SR or len(x) == 0: return x
    n = int(len(x) * SR / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype("float32")

class Recorder:
    def __init__(s, on_level=None): s.on_level, s.frames, s.stream, s.sr = on_level, [], None, SR
    def start(s, device=None):
        if sd is None: raise RuntimeError(f"Audio library not available: {SD_ERR}")
        s.frames = []
        def cb(data, n, t, st):
            s.frames.append(data[:, 0].copy())
            if s.on_level: s.on_level(float(np.sqrt(np.mean(data ** 2))))
        try:
            s.sr = SR; s.stream = sd.InputStream(samplerate=SR, channels=1, dtype="float32", device=device, callback=cb); s.stream.start()
        except Exception:             # device refuses 16 kHz: record at its own rate and resample later
            d = sd.query_devices(device if device is not None else sd.default.device[0])
            s.sr = int(d["default_samplerate"]); s.stream = sd.InputStream(samplerate=s.sr, channels=1, dtype="float32", device=device, callback=cb); s.stream.start()
    def snapshot(s):
        """What has been recorded so far (the recording keeps going). Used for the live caption."""
        fr = list(s.frames); x = np.concatenate(fr) if fr else np.zeros(0, dtype="float32")
        return _resample(x, s.sr)
    def stop(s):
        st, s.stream = s.stream, None
        if st:
            try: st.stop(); st.close()
            except Exception: pass
        x = np.concatenate(s.frames) if s.frames else np.zeros(0, dtype="float32")
        s.frames = []
        return _resample(x, s.sr)

def test_mic(device=None, seconds=2.0):
    """Record a short clip. Returns peak level (0..1). ~0 means the microphone is silent."""
    r = Recorder(); r.start(device)
    import time; time.sleep(seconds)
    x = r.stop()
    return float(np.max(np.abs(x))) if len(x) else 0.0
