"""Tiny stand-in for PyAV (~28 MB). faster-whisper imports `av` at start-up but only uses it to decode audio FILES;
Bayannor Kontho passes NumPy audio directly, so this stub is never called. It keeps the installer much smaller."""
class _Err:
    class InvalidDataError(Exception): pass
error = _Err
def open(*a, **k): raise RuntimeError("PyAV is not bundled in Bayannor Kontho (audio files are not decoded).")
