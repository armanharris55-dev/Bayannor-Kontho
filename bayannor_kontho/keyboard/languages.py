"""Languages for Unicode typing. Bangla is built in (this app's own keyboard). Every other language uses its Windows keyboard layout:
the app asks the window you are typing in to switch to that layout (KLID = the 8-digit Windows layout id) while the toolbar language is Unicode."""
HOME = "00000409"          # English (US): used to switch back
UNI_LANGS = [("bn", "Bangla", "বাংলা", None),
 ("hi", "Hindi", "हिन्दी", "00000439"), ("mr", "Marathi", "मराठी", "0000044E"), ("ne", "Nepali", "नेपाली", "00000461"), ("ur", "Urdu", "اردو", "00000420"),
 ("ar", "Arabic", "العربية", "00000401"), ("fa", "Persian", "فارسی", "00000429"), ("he", "Hebrew", "עברית", "0000040D"),
 ("ta", "Tamil", "தமிழ்", "00000449"), ("te", "Telugu", "తెలుగు", "0000044A"), ("kn", "Kannada", "ಕನ್ನಡ", "0000044B"), ("ml", "Malayalam", "മലയാളം", "0000044C"),
 ("gu", "Gujarati", "ગુજરાતી", "00000447"), ("pa", "Punjabi", "ਪੰਜਾਬੀ", "00000446"), ("si", "Sinhala", "සිංහල", "0000045B"), ("th", "Thai", "ไทย", "0000041E"),
 ("ru", "Russian", "Русский", "00000419"), ("uk", "Ukrainian", "Українська", "00000422"), ("el", "Greek", "Ελληνικά", "00000408"), ("tr", "Turkish", "Türkçe", "0000041F"),
 ("fr", "French", "Français", "0000040C"), ("de", "German", "Deutsch", "00000407"), ("es", "Spanish", "Español", "0000040A"), ("it", "Italian", "Italiano", "00000410"),
 ("pt", "Portuguese (Brazil)", "Português", "00000416"), ("vi", "Vietnamese", "Tiếng Việt", "0000042A")]
BY = {c: (en, nat, k) for c, en, nat, k in UNI_LANGS}
def klid(code): return BY.get(code, (None, None, None))[2]          # None = Bangla (built in)
