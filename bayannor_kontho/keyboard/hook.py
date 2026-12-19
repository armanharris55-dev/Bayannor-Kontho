"""System-wide low-level keyboard hook (WH_KEYBOARD_LL).
Jobs: (1) push-to-talk, (2) global hotkeys, (3) Unicode Bangla typing from physical keys (Unicode mode only).
Ctrl / Alt / Win shortcuts are never touched (the left Alt is only *observed* for push-to-talk)."""
import sys, threading, time, traceback
from . import inject
import os
from .layout import effective, ROWS
from .phonetic import transliterate
from ..settings import log, DATA
IS_WIN = sys.platform == "win32"
WM_KEYDOWN, WM_SYSKEYDOWN, LLKHF_EXT = 0x0100, 0x0104, 0x01

VK = {0xA0: "lshift", 0xA1: "rshift", 0xA2: "lctrl", 0xA3: "rctrl", 0xA4: "lalt", 0xA5: "ralt", 0x5B: "lwin", 0x5C: "rwin",
      0x20: "space", 0x0D: "enter", 0x1B: "esc", 0x09: "tab", 0x14: "capslock", 0x13: "pause", 0x91: "scrolllock",
      0x2D: "insert", 0x24: "home", 0x23: "end", 0x21: "pageup", 0x22: "pagedown", 0x2E: "delete"}
VK.update({0x30 + i: str(i) for i in range(10)}); VK.update({0x41 + i: chr(97 + i) for i in range(26)}); VK.update({0x70 + i: f"f{i + 1}" for i in range(12)})
GENERIC = {"shift": ("lshift", "rshift"), "ctrl": ("lctrl", "rctrl"), "alt": ("lalt", "ralt"), "win": ("lwin", "rwin")}
MODS = set(sum(GENERIC.values(), ())) | set(GENERIC)
NICE = {"lalt": "Alt", "ralt": "Right Alt", "alt": "Alt", "ctrl": "Ctrl", "shift": "Shift", "win": "Win", "lctrl": "Ctrl", "rctrl": "Right Ctrl"}

def parse(chord):
    """'ctrl+shift+l' -> [{'lctrl','rctrl'}, {'lshift','rshift'}, {'l'}]"""
    return [set(GENERIC.get(p, (p,))) for p in chord.lower().split("+") if p]
def nice(chord): return "+".join(NICE.get(p, p.upper() if len(p) > 1 else p.upper()) for p in chord.split("+") if p)

PRE_KAR = "\u09bf\u09c7\u09c8"            # ি ে ৈ are written BEFORE the consonant when the kar is typed first (visual order)
# a kar typed where no consonant comes before it stands for the whole vowel: ি->ই  ী->ঈ  ু->উ  ূ->ঊ  ৃ->ঋ  ে->এ  ৈ->ঐ  া->আ  ো->ও  ৌ->ঔ
KAR_VOWEL = {"\u09bf": "\u0987", "\u09c0": "\u0988", "\u09c1": "\u0989", "\u09c2": "\u098a", "\u09c3": "\u098b", "\u09c7": "\u098f",
             "\u09c8": "\u0990", "\u09be": "\u0986", "\u09cb": "\u0993", "\u09cc": "\u0994"}
NAV_VK = {0x08, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2E}      # backspace, page/home/end, arrows, delete: cursor context becomes unknown
def is_cons(c): return len(c) == 1 and ("\u0995" <= c <= "\u09b9" or c in "\u09dc\u09dd\u09df\u09ce\u09f0\u09f1")
def is_word(c): return bool(c) and "\u0980" <= c <= "\u09ff" and not ("\u09e6" <= c <= "\u09ef") and c != "\u09f3"

PH_NORMAL = ["`1234567890-=", "qwertyuiop[]\\", "asdfghjkl;'", "zxcvbnm,./"]
PH_SHIFT = ["~!@#$%^&*()_+", "QWERTYUIOP{}|", 'ASDFGHJKL:"', "ZXCVBNM<>?"]

class Hook:
    """cb must provide: ptt_start(), ptt_stop(cancel), hotkey(name), captured(chord)."""
    def __init__(s, cb, cfg):
        s.cb, s.cfg, s.mode = cb, cfg, cfg.get("lang", "uni")
        s.keys, s.supp, s.rec, s.lock, s.fired = set(), set(), False, False, set()
        s.capturing, s.cap_all, s.cap_t, s.used_l3, s.ok, s.err = False, [], 0, False, False, ""
        s.copy_t = 0.0                                          # when YOU last pressed Ctrl+C / Ctrl+X (our own copies are never seen here)
        s.pbuf, s.pout = "", ""                                 # Banglish: Latin letters of this word / what is typed for them
        s.ks, s.kar, s.ws, s.lc = "idle", "", "start", ""      # kar state, waiting kar, word state (start|in|unk), last typed char
        s.cl, s.tail = "", ""                                   # the last consonant cluster typed (ক্ষ) and the kar signs after it: the reph key moves র্ in front of it
        s.reload(); s.thread = None
    def reload(s):
        s.ptt = parse(s.cfg.get("ptt", "lalt"))
        s.hot = {"lang": parse(s.cfg.get("hk_lang", "")), "translate": parse(s.cfg.get("hk_translate", "")), "command": parse(s.cfg.get("hk_command", ""))}
        s.mode = s.cfg.get("lang", "uni"); s.visual = s.cfg.get("kar_order", "unicode") == "visual"; s.ks = "idle"
        s.banglish = s.cfg.get("layout", "bijoy") == "banglish"; s.pbuf = s.pout = ""; s.uni_bn = s.banglish or s.cfg.get("uni_lang", "bn") == "bn"
        s.layout = effective(os.path.join(DATA, "layout.json"), s.cfg.get("layout", "bijoy"))
        s.reph_after = s.visual and s.cfg.get("reph_order", "after") == "after"     # Bijoy: consonant first, then the reph key (য + reph = র্য)
        s.l3 = not any("ralt" in r for r in s.ptt)           # Right Alt (AltGr) = 3rd layer, unless it is the push-to-talk key
    def capture(s):
        s.capturing, s.cap_all, s.cap_t = True, [], time.time()

    # ---- chord helpers ----
    def _exact(s, req): return bool(req) and len(s.keys) == len(req) and all(r & s.keys for r in req)
    def _chord_str(s):
        order = ["ctrl", "shift", "lalt", "ralt", "lwin"]; names = []
        for k in s.cap_all: names.append({"lctrl": "ctrl", "rctrl": "ctrl", "lshift": "shift", "rshift": "shift", "rwin": "lwin"}.get(k, k))
        names = list(dict.fromkeys(names)); names.sort(key=lambda n: order.index(n) if n in order else 99)
        return "+".join(names)
    def _stop_rec(s, cancel):
        if s.rec:
            s.rec = False
            if any("lalt" in r or "ralt" in r for r in s.ptt) and not cancel:
                try: inject.tap(0xE8)          # a dummy key between Alt-down and Alt-up stops Windows opening the menu bar
                except Exception: pass
            s.cb.ptt_stop(cancel)

    # ---- Unicode Bangla output (kar after the consonant) ----
    def _track(s, text):
        """Remember the last consonant cluster (and the kar signs after it) so that the reph key can put র্ in front of it."""
        for c in text:
            if is_cons(c):
                if s.cl.endswith("\u09cd") and not s.tail: s.cl += c
                else: s.cl, s.tail = c, ""
            elif c == "\u09cd":
                if s.cl and not s.tail: s.cl += c
                else: s.cl = s.tail = ""
            elif c == "\u09bc":
                if s.cl and not s.tail: s.cl += c
                else: s.cl = s.tail = ""
            elif "\u09be" <= c <= "\u09cc" or c == "\u09d7":
                if s.cl: s.tail += c
                else: s.tail = ""
            else: s.cl = s.tail = ""
    def _out(s, text):
        inject.send_unicode(text); s.lc = text[-1] if text else s.lc; s.ws = "in" if is_word(s.lc) else "start"; s._track(text)
    def _bs(s):
        inject.tap(0x08)
        if s.tail: s.tail = s.tail[:-1]
        elif s.cl: s.cl = s.cl[:-1]
    def _emit_kar(s):
        """A kar that no consonant followed: at the start of a word it is the full vowel (ই এ ঐ), otherwise the bare sign."""
        k = s.kar; s._out((KAR_VOWEL.get(k) or k) if s.ws == "start" else k)
    def _flush(s, unk=False):
        """Any key that is not part of a syllable ends the syllable: emit a kar that is still waiting."""
        if s.ks == "wait":
            try: s._emit_kar()
            except Exception: pass
        elif s.ks == "hasanta":
            try: s._out(s.kar)
            except Exception: pass
        s.ks = "idle"; s.ws = "unk" if unk else "start"; s.lc = ""; s.pbuf = s.pout = ""; s.cl = s.tail = ""
    def _type(s, ch):
        """Type one Bangla character. Visual order: ি ে ৈ typed first are placed after the consonant (cluster)."""
        if ch in KAR_VOWEL and s.lc == "্" and s.ks == "idle":
            # Hasanta (G key) then a kar key = the whole independent vowel, the usual way: ্+ি -> ই, ্+ী -> ঈ, ্+ু -> উ, ্+ে -> এ ...
            s._bs(); s._out(KAR_VOWEL[ch]); return
        if s.visual:
            st = s.ks
            if st == "wait":
                if is_cons(ch): s._out(ch + s.kar); s.ks = "cons"; return
                s._emit_kar(); s.ks = "idle"
            elif st == "cons":
                if ch == "\u09bc": s._bs(); s._out(ch + s.kar); return        # nukta (য় ড় ঢ়) belongs to its consonant, so it goes before the kar
                if ch == "\u09cd": s._bs(); s._out(ch); s.ks = "hasanta"; return              # conjunct: move the kar behind the cluster
                if s.kar == "\u09c7" and ch in ("\u09be", "\u09d7"): s._bs(); s._out("\u09cb" if ch == "\u09be" else "\u09cc"); s.ks = "idle"; return   # ে + া = ো, ে + ৗ = ৌ
                s.ks = "idle"
            elif st == "hasanta":
                if is_cons(ch): s._out(ch + s.kar); s.ks = "cons"; return
                s._out(s.kar); s.ks = "idle"
            if ch in PRE_KAR: s.kar = ch; s.ks = "wait"; return                                 # shown only once the consonant is typed
        if ch in ("\u09be", "\u09d7") and s.lc == "\u09c7" and s.ws == "in": s._bs(); s._out("\u09cb" if ch == "\u09be" else "\u09cc"); return      # ে + া = ো, ে + ৗ = ৌ (one real character)
        if ch == "\u09be" and s.lc == "\u0985" and s.ws == "in": s._bs(); s._out("\u0986"); return   # অ + া = আ
        if ch in KAR_VOWEL and s.ws == "start": s._out(KAR_VOWEL[ch]); return                 # kar at the start of a word = the whole vowel
        s._out(ch)

    # ---- Banglish: type English letters, get Bangla (ami -> আমি). Only the changed tail is re-typed. ----
    def _render(s):
        new = transliterate(s.pbuf); old = s.pout; n = 0
        while n < min(len(old), len(new)) and old[n] == new[n]: n += 1
        for _ in range(len(old) - n): s._bs()
        if new[n:]: s._out(new[n:])
        s.pout = new
    def _caps(s):
        if not IS_WIN: return False
        try:
            import ctypes; return bool(ctypes.windll.user32.GetKeyState(0x14) & 1)
        except Exception: return False
    def _phon(s, name, vk, sc):
        shift = bool(s.keys & {"lshift", "rshift"}); ch = ""
        for r, (chars, scs) in enumerate(ROWS):
            if sc in scs: ch = (PH_SHIFT if shift else PH_NORMAL)[r][scs.index(sc)]
        if ch.isalpha() and s._caps(): ch = ch.swapcase()
        if ch and (ch.isalpha() or ch in ",^_") or (ch == "`" and s.pbuf[-1:] in ("t", "`")):
            if len(s.pbuf) > 40: s.pbuf = s.pout = ""
            s.pbuf += ch; s._render(); s.supp.add((vk, sc)); return True
        if vk == 0x08:
            if s.pbuf: s.pbuf = s.pbuf[:-1]; s._render(); s.supp.add((vk, sc)); return True
            return False
        was = s.pbuf; s.pbuf = s.pout = ""
        if ch.isdigit() and not shift:
            s._out(transliterate(ch)); s.supp.add((vk, sc)); return True
        if ch == "$": s._out("৳"); s.supp.add((vk, sc)); return True
        if ch == "." and not shift and not s.lc.isdigit():
            s._out("।"); s.supp.add((vk, sc)); return True
        s.lc = ch if ch.isdigit() else ""
        return False

    # ---- the event handler (pure logic, testable) ----
    def handle(s, vk, sc, flags, down):
        if vk == 0xA2 and sc == 0x21D: return False                 # fake Ctrl that Windows adds for AltGr
        name = VK.get(vk, "vk%d" % vk); ident = (vk, sc)
        if s.capturing:
            if time.time() - s.cap_t > 10: s.capturing = False
            else:
                if down: s.keys.add(name); s.cap_all.append(name)
                else:
                    s.keys.discard(name)
                    if not s.keys and s.cap_all:
                        s.capturing = False; s.cb.captured(s._chord_str()); s.cap_all = []
                return True
        if down: s.keys.add(name)
        else:
            s.keys.discard(name); s.fired = {f for f in s.fired if s.hot.get(f) and not (s.hot[f] and any(r & {name} for r in s.hot[f]))}
            if not s.keys: s.lock = False
            if ident in s.supp: s.supp.discard(ident); return True
            if name == "ralt" and s.used_l3:
                s.used_l3 = False
                try: inject.tap(0xE8)
                except Exception: pass
            if s.rec and not s._exact(s.ptt) and not all(r & s.keys for r in s.ptt): s._stop_rec(False)
            return False
        # ---- key down ----
        if name in ("c", "x", "insert") and s.keys & {"lctrl", "rctrl"}: s.copy_t = time.time()
        ptt_names = set().union(*s.ptt) if s.ptt else set()
        if s.rec:
            if name == "esc": s.lock = True; s.supp.add(ident); s._stop_rec(True); return True
            if name not in ptt_names and name not in MODS: s.lock = True; s._stop_rec(True)      # Alt+Tab, Alt+F4 ... it was a shortcut
        for hname, req in s.hot.items():
            if req and s._exact(req) and name in set().union(*req) and hname not in s.fired:
                s.fired.add(hname); s.cb.hotkey(hname)
                if name not in MODS: s.supp.add(ident); return True
                return False
        if not s.rec and not s.lock and s._exact(s.ptt) and name in ptt_names:
            s.rec = True; s.cb.ptt_start(); return False
        # ---- Bangla typing ----
        if s.mode == "uni" and s.uni_bn and not s.rec and not (flags & LLKHF_EXT or name in ("lctrl", "rctrl", "lalt", "ralt", "lwin", "rwin")):
            if s.keys & {"lctrl", "rctrl", "lalt", "lwin", "rwin"}:
                if name not in MODS: s._flush()
                return False                                                                   # shortcuts pass through untouched
            if s.banglish and name not in MODS:
                try: return s._phon(name, vk, sc)
                except Exception: log(traceback.format_exc()); s.pbuf = s.pout = ""; return False
            if "ralt" in s.keys and not s.l3: return False
            e = s.layout.get(sc); lvl = (1 if s.keys & {"lshift", "rshift"} else 0) + (2 if "ralt" in s.keys else 0); ch = e[lvl] if e else ""
            if ch:
                if lvl >= 2: s.used_l3 = True
                try:
                    if ch == "র\u09cd" and s.reph_after and s.cl and s.ks in ("idle", "cons") and (s.cl + s.tail)[-1:] == s.lc:
                        cl, tail = s.cl, s.tail                  # Bijoy reph: type the consonant first, the reph key after it -> র্ goes in front of that cluster (য + reph = র্য)
                        for _ in range(len(cl) + len(tail)): s._bs()
                        s.ks = "idle"; s._out("র\u09cd" + cl + tail)
                    else:
                        for c in ch: s._type(c)                  # a key may hold several characters (reph = র + ্)
                except Exception as e:
                    log(traceback.format_exc())
                    if isinstance(e, inject.Blocked) and time.time() - getattr(s, "_warn_t", 0) > 15:        # tell the user WHY English letters appear instead of Bangla
                        s._warn_t = time.time()
                        try: s.cb.warn_blocked(inject.fg_title(), getattr(e, "code", 0), getattr(e, "elevated", False))
                        except Exception: pass
                    return False
                s.supp.add(ident); return True
            if name == "backspace" or vk == 0x08:
                if s.ks == "wait": s.ks = "idle"; s.supp.add(ident); return True           # cancel the waiting kar
                if s.ks == "hasanta":
                    try: s._bs(); s._out(s.kar)
                    except Exception: pass
                    s.ks = "cons"; s.supp.add(ident); return True
                s.ks = "idle"; s.ws = "unk"; s.lc = ""; s.cl = s.tail = ""; return False
            if name not in MODS: s._flush(vk in NAV_VK)
        elif name not in MODS and s.ks != "idle": s.ks = "idle"
        return False

    # ---- Windows plumbing ----
    def start(s):
        if not IS_WIN: s.ok = False; s.err = "Keyboard hook needs Windows"; return
        s.thread = threading.Thread(target=s._run, daemon=True); s.thread.start()
    def stop(s):
        if IS_WIN and getattr(s, "tid", None):
            import ctypes; ctypes.windll.user32.PostThreadMessageW(s.tid, 0x0012, 0, 0)
    def _run(s):
        import ctypes
        from ctypes import wintypes
        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        class KBD(ctypes.Structure):
            _fields_ = [("vk", wintypes.DWORD), ("sc", wintypes.DWORD), ("flags", wintypes.DWORD), ("time", wintypes.DWORD), ("extra", ctypes.c_size_t)]
        PROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
        user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]; user32.CallNextHookEx.restype = ctypes.c_ssize_t
        user32.SetWindowsHookExW.argtypes = [ctypes.c_int, PROC, ctypes.c_void_p, wintypes.DWORD]; user32.SetWindowsHookExW.restype = ctypes.c_void_p
        kernel32.GetModuleHandleW.restype = ctypes.c_void_p
        def proc(n, w, l):
            try:
                if n >= 0:
                    k = ctypes.cast(l, ctypes.POINTER(KBD)).contents
                    if k.extra != inject.MAGIC and s.handle(k.vk, k.sc, k.flags, w in (WM_KEYDOWN, WM_SYSKEYDOWN)): return 1
            except Exception: log("hook: " + traceback.format_exc())
            return user32.CallNextHookEx(None, n, w, l)
        sel = {"down": None, "up_t": 0.0, "up_p": (0, 0)}           # for "select text, let go of the mouse": where the button went down, when and where it last came up
        def mproc(n, w, l):
            if n >= 0 and w in (0x0201, 0x0204, 0x0207): s.ks, s.ws, s.lc, s.pbuf, s.pout, s.cl, s.tail = "idle", "start", "", "", "", "", ""
            if n >= 0 and w in (0x0201, 0x0202) and s.cfg.get("tr_select", "button") != "off":
                try:
                    pt = ctypes.cast(l, ctypes.POINTER(wintypes.POINT)).contents; x, y = pt.x, pt.y
                    if w == 0x0201: sel["down"] = (x, y, time.time(), inject.is_ibeam())          # pressed on text (the pointer is an I-beam)?
                    else:
                        d, now = sel["down"], time.time(); sel["down"] = None
                        if d and inject.hit_client(d[0], d[1]):
                            dragged = abs(x - d[0]) + abs(y - d[1]) >= 12                                                         # dragged across text = a selection
                            dbl = now - sel["up_t"] < 0.45 and abs(x - sel["up_p"][0]) + abs(y - sel["up_p"][1]) < 8                  # double-click on a word
                            if (dragged or dbl) and now - d[2] < 20 and not inject.fg_is_self(): s.cb.select_end(x, y, bool(d[3]))
                        sel["up_t"], sel["up_p"] = now, (x, y)
                except Exception: pass
            return user32.CallNextHookEx(None, n, w, l)
        s._mproc = PROC(mproc)
        s._proc = PROC(proc); s.tid = kernel32.GetCurrentThreadId()
        h = user32.SetWindowsHookExW(13, s._proc, kernel32.GetModuleHandleW(None), 0)
        if not h: s.ok, s.err = False, "SetWindowsHookEx failed (%d)" % ctypes.GetLastError(); log(s.err); return
        hm = user32.SetWindowsHookExW(14, s._mproc, kernel32.GetModuleHandleW(None), 0)
        s.ok = True; msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0: pass
        user32.UnhookWindowsHookEx(h); s.ok = False
        if hm: user32.UnhookWindowsHookEx(hm)
