"""Text injection (SendInput / clipboard) and elevated-window detection. Windows only; harmless stubs elsewhere."""
import sys, time
IS_WIN = sys.platform == "win32"
MAGIC = 0x4B415448          # dwExtraInfo tag: our own key events, which our hook must ignore

class Blocked(Exception): pass

if IS_WIN:
    import ctypes
    from ctypes import wintypes
    user32, kernel32, advapi32, shell32 = ctypes.windll.user32, ctypes.windll.kernel32, ctypes.windll.advapi32, ctypes.windll.shell32
    ULONG_PTR = ctypes.c_size_t
    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]
    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]
    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD), ("wParamH", wintypes.WORD)]
    class _U(ctypes.Union): _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]
    class INPUT(ctypes.Structure): _fields_ = [("type", wintypes.DWORD), ("u", _U)]
    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]; user32.SendInput.restype = wintypes.UINT
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    user32.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD)]
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]; kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    advapi32.OpenProcessToken.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)]
    advapi32.GetTokenInformation.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    KEYUP, UNICODE = 0x0002, 0x0004

    def _ki(vk=0, scan=0, flags=0):
        i = INPUT(); i.type = 1; i.u.ki = KEYBDINPUT(vk, scan, flags, 0, MAGIC); return i

    def _send(items):
        arr = (INPUT * len(items))(*items)
        n = user32.SendInput(len(items), arr, ctypes.sizeof(INPUT))
        if n == 0: raise Blocked("Windows blocked text injection into the focused window (it is running as administrator).")

    def tap(vk): _send([_ki(vk), _ki(vk, 0, KEYUP)])

    def send_unicode(text):
        """Type text with KEYEVENTF_UNICODE: independent of the keyboard layout, perfect for Bangla."""
        raw = text.encode("utf-16-le"); items = []
        for k in range(0, len(raw), 2):
            u = int.from_bytes(raw[k:k + 2], "little")
            items += [_ki(0, u, UNICODE), _ki(0, u, UNICODE | KEYUP)]
        if items: _send(items)

    def _combo(mod, key): _send([_ki(mod), _ki(key), _ki(key, 0, KEYUP), _ki(mod, 0, KEYUP)])
    def ctrl_v(): _combo(0x11, 0x56)
    def ctrl_c(): _combo(0x11, 0x43)
    def clip_seq():
        """Windows counts every change of the clipboard. Comparing this number tells us whether a copy happened, without writing anything into it."""
        try: return int(user32.GetClipboardSequenceNumber())
        except Exception: return 0
    def clip_plain():
        """True when the clipboard is empty or holds text only, so borrowing it for a moment cannot lose a picture or files."""
        try: return user32.CountClipboardFormats() == 0 or bool(user32.IsClipboardFormatAvailable(13))
        except Exception: return True
    def keys_down():
        """Is Shift / Ctrl / Alt / Win held down right now?"""
        try: return any(user32.GetAsyncKeyState(v) & 0x8000 for v in (0x10, 0x11, 0x12, 0x5B, 0x5C))
        except Exception: return False

    def _elevated(h):
        tok = ctypes.c_void_p(); el = wintypes.DWORD(0); ret = wintypes.DWORD(0)
        if not advapi32.OpenProcessToken(h, 0x0008, ctypes.byref(tok)): return True      # cannot even open it: assume protected
        try:
            if not advapi32.GetTokenInformation(tok, 20, ctypes.byref(el), ctypes.sizeof(el), ctypes.byref(ret)): return False
            return bool(el.value)
        finally: kernel32.CloseHandle(tok)

    def foreground_blocked():
        """True when the focused window is elevated but Bayannor Kontho is not (Windows would silently drop our keystrokes)."""
        try:
            if shell32.IsUserAnAdmin(): return False
            pid = wintypes.DWORD(0); user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), ctypes.byref(pid))
            if not pid.value: return False
            h = kernel32.OpenProcess(0x1000, False, pid.value)
            if not h: return True
            try: return _elevated(h)
            finally: kernel32.CloseHandle(h)
        except Exception: return False
    class _RC(ctypes.Structure): _fields_ = [("l", wintypes.LONG), ("t", wintypes.LONG), ("r", wintypes.LONG), ("b", wintypes.LONG)]
    class _GTI(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD), ("hwndActive", ctypes.c_void_p), ("hwndFocus", ctypes.c_void_p), ("hwndCapture", ctypes.c_void_p),
                    ("hwndMenuOwner", ctypes.c_void_p), ("hwndMoveSize", ctypes.c_void_p), ("hwndCaret", ctypes.c_void_p), ("rcCaret", _RC)]
    class _PT(ctypes.Structure): _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

    def caret_info():
        """(has_caret, (x, y, w, h) in screen pixels or None) for the focused window. Normal text boxes have a caret; web pages usually do not."""
        try:
            fg = user32.GetForegroundWindow(); tid = user32.GetWindowThreadProcessId(fg, None)
            g = _GTI(); g.cbSize = ctypes.sizeof(_GTI)
            if not user32.GetGUIThreadInfo(tid, ctypes.byref(g)) or not g.hwndCaret: return False, None
            pt = _PT(g.rcCaret.l, g.rcCaret.t); user32.ClientToScreen(ctypes.c_void_p(g.hwndCaret), ctypes.byref(pt))
            return True, (pt.x, pt.y, max(1, g.rcCaret.r - g.rcCaret.l), max(1, g.rcCaret.b - g.rcCaret.t))
        except Exception: return False, None
    class _CI(ctypes.Structure): _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD), ("hCursor", ctypes.c_void_p), ("pt", wintypes.POINT)]
    user32.LoadCursorW.restype = ctypes.c_void_p; user32.LoadCursorW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    _IBEAM = None
    def is_ibeam():
        """True when the mouse pointer is the text I-beam: the user is pointing at selectable text (web page, PDF, text box)."""
        global _IBEAM
        try:
            if _IBEAM is None: _IBEAM = user32.LoadCursorW(None, 32513)
            ci = _CI(); ci.cbSize = ctypes.sizeof(_CI)
            return bool(user32.GetCursorInfo(ctypes.byref(ci))) and ci.hCursor == _IBEAM
        except Exception: return False
    def hit_client(x, y):
        """False when the point is on a title bar, border, scroll bar... (dragging a window is not selecting text). True when unsure."""
        try:
            user32.WindowFromPoint.argtypes = [wintypes.POINT]; user32.WindowFromPoint.restype = ctypes.c_void_p
            hw = user32.WindowFromPoint(wintypes.POINT(int(x), int(y)))
            if not hw: return True
            r = ctypes.c_size_t(0); user32.SendMessageTimeoutW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t, wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
            user32.SendMessageTimeoutW.restype = ctypes.c_ssize_t
            ok = user32.SendMessageTimeoutW(hw, 0x84, 0, ((int(y) & 0xFFFF) << 16) | (int(x) & 0xFFFF), 2, 60, ctypes.byref(r))
            return (not ok) or r.value == 1
        except Exception: return True
    def fg_noprobe():
        """True for windows where sending Ctrl+C is unsafe or pointless: consoles/terminals, the desktop and the taskbar."""
        try:
            buf = ctypes.create_unicode_buffer(64); user32.GetClassNameW(user32.GetForegroundWindow(), buf, 64)
            return buf.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS", "mintty", "VirtualConsoleClass", "Progman", "WorkerW", "Shell_TrayWnd", "CabinetWClass", "ExploreWClass")
        except Exception: return False
    def fg_window(): return user32.GetForegroundWindow() or 0
    def set_layout(klid):
        """Ask the window you are typing in to use a Windows keyboard layout (klid = 8 hex digits). Returns that window, or 0."""
        hwnd = user32.GetForegroundWindow()
        if not hwnd: return 0
        user32.LoadKeyboardLayoutW.restype = ctypes.c_void_p; user32.LoadKeyboardLayoutW.argtypes = [wintypes.LPCWSTR, wintypes.UINT]
        user32.PostMessageW.argtypes = [ctypes.c_void_p, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        hkl = user32.LoadKeyboardLayoutW(klid, 0)
        if not hkl: return 0
        user32.PostMessageW(hwnd, 0x0050, 0, hkl); return hwnd                                   # WM_INPUTLANGCHANGEREQUEST
    def fg_title():
        """The title of the focused window (for the 'cannot type here' message)."""
        try:
            h = user32.GetForegroundWindow(); b = ctypes.create_unicode_buffer(120); user32.GetWindowTextW(ctypes.c_void_p(h), b, 120); return b.value.strip()
        except Exception: return ""
    def fg_is_self():
        """True when the focused window belongs to Bayannor Kontho itself (its own cards and windows must not trigger the Translate button)."""
        try:
            pid = wintypes.DWORD(0); user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), ctypes.byref(pid)); return pid.value == kernel32.GetCurrentProcessId()
        except Exception: return False
else:
    def is_ibeam(): return False
    def fg_is_self(): return False
    def fg_title(): return ""
    def fg_window(): return 0
    def set_layout(klid): return 0
    def hit_client(x, y): return True
    def fg_noprobe(): return False
    def caret_info(): return False, None
    def tap(vk): pass
    def send_unicode(text): pass
    def ctrl_v(): pass
    def ctrl_c(): pass
    def clip_seq(): return 0
    def clip_plain(): return True
    def keys_down(): return False
    def foreground_blocked(): return False

def _clip():
    import pyperclip; return pyperclip

def paste(text, restore=True):
    """Put text at the cursor via the clipboard (fast, handles any script). The user's clipboard is restored in the BACKGROUND,
    so the caller (and the "Done" message) is not held up for half a second."""
    import threading
    pc = _clip(); old = None
    try: old = pc.paste()
    except Exception: pass
    pc.copy(text); seq = clip_seq(); time.sleep(0.03)
    ctrl_v()
    if restore and old is not None:
        def back():
            time.sleep(0.5)
            if seq and clip_seq() != seq: return                      # you copied something in the meantime: keep that
            try: pc.copy(old)
            except Exception: pass
        threading.Thread(target=back, daemon=True).start()

_last_seq = 0
def copy_selection(timeout=0.7, auto=False, copied=None):
    """Copy the selected text of the focused app. Returns (text, old_clipboard); old is None when the clipboard was never touched.
    auto=True is the background check after you select text with the mouse. It is gentle: it waits until Shift/Ctrl/Alt are released (so it can
    never mix with your own Ctrl+C), leaves a clipboard with a picture or files alone, and gives up at once if you press Ctrl+C yourself.
    The clipboard change counter tells whether a copy happened, so nothing is written to the clipboard first."""
    global _last_seq
    pc = _clip(); t0 = time.time()
    if auto and not clip_plain(): return "", None
    if auto:
        end = time.time() + 1.0
        while keys_down() and time.time() < end: time.sleep(0.03)
        if keys_down() or (copied and copied() >= t0): return "", None
    old = None
    try: old = pc.paste()
    except Exception: pass
    seq = clip_seq()
    if seq:                                                              # Windows: watch the change counter
        ctrl_c(); end = time.time() + timeout; got = ""
        while time.time() < end:
            time.sleep(0.04)
            if clip_seq() != seq:
                time.sleep(0.03)
                try: got = pc.paste()
                except Exception: got = ""
                _last_seq = clip_seq(); break
        return got, (old if got else None)
    mark = "\u0000bayannor_kontho-%f" % time.time(); pc.copy(mark); time.sleep(0.03)      # other systems: marker method
    ctrl_c(); end = time.time() + timeout; got = ""
    while time.time() < end:
        time.sleep(0.04)
        try: v = pc.paste()
        except Exception: continue
        if v != mark: got = v; break
    return got, old

def restore_clipboard(old):
    """Put the old clipboard text back, unless somebody (you) has copied something since our copy."""
    if old is None: return
    if _last_seq and clip_seq() != _last_seq: return
    try: _clip().copy(old)
    except Exception: pass
