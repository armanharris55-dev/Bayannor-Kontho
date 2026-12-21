"""Memory helpers: give freed RAM back to Windows so Task Manager shows the real (small) number."""
import gc, sys

def trim():
    """Release unused pages of this process (Windows EmptyWorkingSet). Pages come back automatically only when really needed."""
    gc.collect()
    if sys.platform != "win32": return
    try:
        import ctypes
        k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
        ctypes.windll.psapi.EmptyWorkingSet(ctypes.c_void_p(k.GetCurrentProcess()))
    except Exception: pass
