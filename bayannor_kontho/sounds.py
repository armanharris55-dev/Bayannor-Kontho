"""Soft feedback sounds. assets/sounds/start.wav, stop.wav, cancel.wav are played with the Windows sound API (no extra libraries).
Replace those files with your own if you like. If a file is missing, a gentle chime is made on the fly."""
import io, os, sys, wave
from .settings import ASSETS

SR = 44100
_cache = {}

def _bell(f, dur, vol, delay=0.0, total=0.32):
    import numpy as np
    n = int(SR * total); out = np.zeros(n, dtype="float64"); t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1.0, t / 0.012) * np.exp(-t * 17.0)                                     # soft 12 ms attack, smooth decay: no click
    y = (np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * 2 * f * t) + 0.06 * np.sin(2 * np.pi * 3 * f * t)) * env * vol
    i = int(delay * SR); out[i:i + len(y)] += y[:n - i]; return out

def make(kind):
    import numpy as np
    if kind == "start":   y = _bell(659.3, 0.22, 0.20) + _bell(880.0, 0.26, 0.20, 0.085)          # E5 then A5: gently rising, "I'm listening"
    elif kind == "stop":  y = _bell(880.0, 0.20, 0.15) + _bell(659.3, 0.26, 0.15, 0.085)          # A5 then E5: gently falling, "got it"
    elif kind == "update": y = _bell(523.3, 0.30, 0.20, 0.0, 0.95) + _bell(659.3, 0.30, 0.20, 0.13, 0.95) + _bell(784.0, 0.34, 0.20, 0.26, 0.95) + _bell(1046.5, 0.55, 0.18, 0.42, 0.95)   # C5 E5 G5 C6: a bright rising chime, "news"
    else:                 y = _bell(440.0, 0.24, 0.13, 0.0, 0.28)                                    # A4 alone: a quiet "dismissed"
    y = np.tanh(y * 1.2) * 0.9; b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    return b.getvalue()

def _data(kind):
    if kind not in _cache:
        f = os.path.join(ASSETS, "sounds", kind + ".wav")
        try:
            with open(f, "rb") as fh: _cache[kind] = fh.read()
        except OSError: _cache[kind] = make(kind)
    return _cache[kind]

def play(kind):
    if sys.platform != "win32": return
    try:
        import winsound
        winsound.PlaySound(_data(kind), winsound.SND_MEMORY | winsound.SND_ASYNC)
    except Exception: pass
