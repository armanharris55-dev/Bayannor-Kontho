"""Simulated typing: python tests/test_keyboard.py   (no Windows needed; the text box is a plain string)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bayannor_kontho.keyboard import hook as H, inject
from bayannor_kontho.keyboard.layout import SC_BY_CHAR

class Box:
    def __init__(s): s.t = ""
BOX = Box()
inject.send_unicode = lambda text: setattr(BOX, "t", BOX.t + text)
inject.tap = lambda vk: setattr(BOX, "t", BOX.t[:-1]) if vk == 0x08 else None

class CB:
    def ptt_start(s): pass
    def ptt_stop(s, c): pass
    def hotkey(s, n): pass
    def captured(s, c): pass

def typer(**cfg):
    BOX.t = ""; h = H.Hook(CB(), dict({"lang": "uni", "layout": "bijoy", "kar_order": "visual", "ptt": "lalt"}, **cfg)); h.reload()
    def press(spec):
        """spec like 'j', 'S-a' (Shift), 'R-s' (Right Alt), ' ' (space), '<bs>' (Backspace)"""
        if spec == " ":
            if not h.handle(0x20, 0x39, 0, True): BOX.t += " "                  # a key the hook does not take goes to the text box as usual
            h.handle(0x20, 0x39, 0, False); return
        if spec == "<bs>":
            if not h.handle(0x08, 0x0E, 0, True): BOX.t = BOX.t[:-1]
            h.handle(0x08, 0x0E, 0, False); return
        mods, key = (spec.split("-", 1) + [""])[:2] if "-" in spec and len(spec) > 2 else ("", spec)
        sc = SC_BY_CHAR[key]
        if "S" in mods: h.handle(0xA0, 0x2A, 0, True)
        if "R" in mods: h.handle(0xA5, 0x138, 1, True)
        h.handle(0x41, sc, 0, True); h.handle(0x41, sc, 0, False)
        if "R" in mods: h.handle(0xA5, 0x138, 1, False)
        if "S" in mods: h.handle(0xA0, 0x2A, 0, False)
    def type_(*keys):
        for k in keys: press(k)
        return BOX.t
    return type_

def check(name, got, want):
    ok = got == want; print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got {got!r} want {want!r}")); return ok

ok = True
# --- the number row on the Right Alt layer
t = typer(); ok &= check("AltGr+1 2 3 5 6 0 = ৴ ৵ ৶ ৷ ৸ ৹", t("R-1", "R-2", "R-3", "R-5", "R-6", "R-0"), "৴৵৶৷৸৹")
t = typer(); ok &= check("AltGr+Shift+4 = ৲, Shift+4 = ৳", t("RS-4", "S-4"), "৲৳")
t = typer(); ok &= check("plain letters still work: ক খ", t("j", "S-j"), "কখ")
t = typer(); ok &= check("kar first: ি then ক = কি", t("d", "j"), "কি")
# --- Bijoy reph: the consonant first, then the reph key (Shift+A)
t = typer(); ok &= check("য + reph = র্য", t("w", "S-a"), "র্য")
t = typer(); ok &= check("সূর্য: স, ূ (Shift+S), য, reph", t("n", "S-s", "w", "S-a"), "সূর্য")
t = typer(); ok &= check("conjunct + reph: ক, G (্), Shift+N (ষ), reph = র্ক্ষ", t("j", "g", "S-n", "S-a"), "র্ক্ষ")
t = typer(); ok &= check("reph with a kar: কা then reph = র্কা", t("j", "f", "S-a"), "র্কা")
t = typer(); ok &= check("reph at the start of a word still types র্", t("S-a", "j"), "র্ক")
t = typer(); ok &= check("reph after a space types র্", t("j", " ", "S-a"), "ক র্")
t = typer(); ok &= check("Backspace then reph: no guessing, plain র্", t("j", "<bs>", "S-a"), "র্")
t = typer(reph_order="before"); ok &= check("reph_order=before keeps the old way: ক + reph = কর্", t("j", "S-a"), "কর্")
t = typer(); ok &= check("কর্ম typed the usual way (ক র ্ ম) is untouched", t("j", "v", "g", "m"), "কর্ম")
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
