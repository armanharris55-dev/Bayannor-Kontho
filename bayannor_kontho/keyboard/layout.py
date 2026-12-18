"""Unicode Bangla keyboard layouts. Default: the standard Bangla key positions. Also available: the Bangla national layout (BDS 1738).
Keys are PHYSICAL keys (Windows scan codes). Each entry: (normal, shift, AltGr, AltGr+Shift). Empty string = leave the key alone
(ASCII punctuation passes through). An entry may hold several characters (e.g. the reph key types র + ্)."""
BIJOY = {
    0x29: ('ঁ', '', '', ''),                                   # `
    # Right Alt (the chart's "Link" layer) on the number row = the Bengali currency / fraction signs
    0x02: ('১', '', '৴', ''), 0x03: ('২', '', '৵', ''), 0x04: ('৩', '', '৶', ''), 0x05: ('৪', '৳', '৳', '৲'), 0x06: ('৫', '', '৷', ''),
    0x07: ('৬', '', '৸', ''), 0x08: ('৭', '', '', ''), 0x09: ('৮', '', '', ''), 0x0A: ('৯', '', '', ''), 0x0B: ('০', '', '৹', ''),
    0x0C: ('', '', '\u200c', ''), 0x0D: ('', '', '\u200d', ''),    # AltGr + - = ZWNJ, AltGr + = = ZWJ
    0x10: ('ঙ', 'ং', '', ''),      # Q
    0x11: ('য', 'য়', '', ''),      # W
    0x12: ('ড', 'ঢ', '', ''),      # E
    0x13: ('প', 'ফ', '', ''),      # R
    0x14: ('ট', 'ঠ', '', ''),      # T
    0x15: ('চ', 'ছ', '', ''),      # Y
    0x16: ('জ', 'ঝ', '', ''),      # U
    0x17: ('হ', 'ঞ', '', ''),      # I
    0x18: ('গ', 'ঘ', '', ''),      # O
    0x19: ('ড়', 'ঢ়', '', ''),      # P
    0x2B: ('ৎ', 'ঃ', '', ''),      # \
    0x28: ('ৎ', 'ঃ', "'", '"'),    # '   (as on the key chart: ৎ and ঃ; AltGr gives the English quote)
    0x1E: ('ৃ', 'র্', 'ঋ', 'ৠ'),    # A   (Shift = reph)
    0x1F: ('ু', 'ূ', 'উ', 'ঊ'),     # S
    0x20: ('ি', 'ী', 'ই', 'ঈ'),     # D
    0x21: ('া', 'অ', 'আ', ''),      # F
    0x22: ('্', '।', '॥', ''),      # G   (hasanta / danda)
    0x23: ('ব', 'ভ', '', ''),      # H
    0x24: ('ক', 'খ', '', ''),      # J
    0x25: ('ত', 'থ', 'ৎ', ''),      # K
    0x26: ('দ', 'ধ', '', ''),      # L
    0x2C: ('্র', '্য', '', ''),     # Z   (ra-phala / ya-phala)
    0x2D: ('ও', 'ৌ', 'ঔ', 'ৗ'),     # X
    0x2E: ('ে', 'ৈ', 'এ', 'ঐ'),     # C
    0x2F: ('র', 'ল', '', ''),      # V
    0x30: ('ন', 'ণ', '', ''),      # B
    0x31: ('স', 'ষ', '', ''),      # N
    0x32: ('ম', 'শ', '', ''),      # M
    0x33: ('', '', 'ৰ', ''), 0x34: ('', '', 'ৱ', ''),      # AltGr + , = ৰ    AltGr + . = ৱ
    0x35: ('', '', '়', ''),                                 # AltGr + / = nukta
}

NATIONAL = {
    0x02: ('১', '', '৴', ''),  # AE01
    0x03: ('২', '', '৵', ''),  # AE02
    0x04: ('৩', '', '৶', ''),  # AE03
    0x05: ('৪', '', '৳', '৲'),  # AE04
    0x06: ('৫', '', '৷', ''),  # AE05
    0x07: ('৬', '', '৸', ''),  # AE06
    0x08: ('৭', '', '', ''),  # AE07
    0x09: ('৮', '', '', ''),  # AE08
    0x0A: ('৯', '', '', ''),  # AE09
    0x0B: ('০', '', '৹', ''),  # AE10
    0x0C: ('', '', '\u200c', ''),  # AE11
    0x0D: ('', '', '\u200d', ''),  # AE12
    0x10: ('ঙ', 'ং', 'ৢ', 'ৣ'),  # AD01
    0x11: ('য', 'য়', '', ''),  # AD02
    0x12: ('ড', 'ঢ', 'ৄ', ''),  # AD03
    0x13: ('প', 'ফ', '', ''),  # AD04
    0x14: ('ট', 'ঠ', '', ''),  # AD05
    0x15: ('চ', 'ছ', '', ''),  # AD06
    0x16: ('জ', 'ঝ', '', ''),  # AD07
    0x17: ('হ', 'ঞ', 'ঽ', ''),  # AD08
    0x18: ('গ', 'ঘ', '', ''),  # AD09
    0x19: ('ড়', 'ঢ়', '', ''),  # AD10
    0x1E: ('ৃ', 'ৗ', 'ঋ', 'ৠ'),  # AC01
    0x1F: ('ু', 'ূ', 'উ', 'ঊ'),  # AC02
    0x20: ('ি', 'ী', 'ই', 'ঈ'),  # AC03
    0x21: ('ব', 'ভ', 'ৰ', 'ৱ'),  # AC04
    0x22: ('্', '।', '॥', ''),  # AC05
    0x23: ('া', 'অ', 'আ', ''),  # AC06
    0x24: ('ক', 'খ', '', ''),  # AC07
    0x25: ('ত', 'থ', 'ৎ', ''),  # AC08
    0x26: ('দ', 'ধ', 'ঌ', 'ৡ'),  # AC09
    0x2C: ('ঁ', 'ঃ', '৺', ''),  # AB01
    0x2D: ('ো', 'ৌ', 'ও', 'ঔ'),  # AB02
    0x2E: ('ে', 'ৈ', 'এ', 'ঐ'),  # AB03
    0x2F: ('র', 'ল', '', ''),  # AB04
    0x30: ('ন', 'ণ', '', ''),  # AB05
    0x31: ('স', 'ষ', '', ''),  # AB06
    0x32: ('ম', 'শ', '', ''),  # AB07
    0x34: ('', '', '়', ''),  # AB09
}
LAYOUTS = {"bijoy": BIJOY, "national": NATIONAL}


# Physical rows: (US key labels, scan codes). Used by the chart and by the user override file.
ROWS = [("`1234567890-=", [0x29] + list(range(0x02, 0x0E))), ("qwertyuiop[]\\", list(range(0x10, 0x1C)) + [0x2B]),
        ("asdfghjkl;'", list(range(0x1E, 0x29))), ("zxcvbnm,./", list(range(0x2C, 0x36)))]
SC_BY_CHAR = {ch: sc for chars, scs in ROWS for ch, sc in zip(chars, scs)}

def effective(path=None, name="bijoy"):
    """The chosen layout + the user's own changes from %APPDATA%\\Bayannor Kontho\\layout.json, e.g. {"f": ["া", "অ", "", ""]}
    (US key -> [normal, shift, AltGr, AltGr+shift]). Keys starting with _ are ignored (comments)."""
    import json
    lay = dict(LAYOUTS.get(name, BIJOY))
    if path:
        try:
            with open(path, encoding="utf-8") as f: ov = json.load(f)
            for ch, v in ov.items():
                sc = SC_BY_CHAR.get(ch)
                if sc is not None and isinstance(v, list): lay[sc] = tuple((list(map(str, v)) + ["", "", "", ""])[:4])
        except FileNotFoundError: pass
        except Exception: pass
    return lay
