"""Translation languages: (code, English name, native name, google code, NLLB code, whisper code or None)."""
L = [
 ("bn","Bangla","বাংলা","bn","ben_Beng","bn"), ("en","English","English","en","eng_Latn","en"),
 ("hi","Hindi","हिन्दी","hi","hin_Deva","hi"), ("ur","Urdu","اردو","ur","urd_Arab","ur"),
 ("ar","Arabic","العربية","ar","arb_Arab","ar"), ("ta","Tamil","தமிழ்","ta","tam_Taml","ta"),
 ("te","Telugu","తెలుగు","te","tel_Telu","te"), ("mr","Marathi","मराठी","mr","mar_Deva","mr"),
 ("gu","Gujarati","ગુજરાતી","gu","guj_Gujr","gu"), ("kn","Kannada","ಕನ್ನಡ","kn","kan_Knda","kn"),
 ("ml","Malayalam","മലയാളം","ml","mal_Mlym","ml"), ("pa","Punjabi","ਪੰਜਾਬੀ","pa","pan_Guru","pa"),
 ("ne","Nepali","नेपाली","ne","npi_Deva","ne"), ("si","Sinhala","සිංහල","si","sin_Sinh","si"),
 ("as","Assamese","অসমীয়া","as","asm_Beng","as"), ("or","Odia","ଓଡ଼ିଆ","or","ory_Orya",None),
 ("fr","French","Français","fr","fra_Latn","fr"), ("es","Spanish","Español","es","spa_Latn","es"),
 ("de","German","Deutsch","de","deu_Latn","de"), ("it","Italian","Italiano","it","ita_Latn","it"),
 ("pt","Portuguese","Português","pt","por_Latn","pt"), ("ru","Russian","Русский","ru","rus_Cyrl","ru"),
 ("zh","Chinese (Simplified)","简体中文","zh-CN","zho_Hans","zh"), ("zt","Chinese (Traditional)","繁體中文","zh-TW","zho_Hant","zh"),
 ("ja","Japanese","日本語","ja","jpn_Jpan","ja"), ("ko","Korean","한국어","ko","kor_Hang","ko"),
 ("tr","Turkish","Türkçe","tr","tur_Latn","tr"), ("fa","Persian","فارسی","fa","pes_Arab","fa"),
 ("id","Indonesian","Bahasa Indonesia","id","ind_Latn","id"), ("ms","Malay","Bahasa Melayu","ms","zsm_Latn","ms"),
 ("th","Thai","ไทย","th","tha_Thai","th"), ("vi","Vietnamese","Tiếng Việt","vi","vie_Latn","vi"),
 ("nl","Dutch","Nederlands","nl","nld_Latn","nl"), ("pl","Polish","Polski","pl","pol_Latn","pl"),
 ("uk","Ukrainian","Українська","uk","ukr_Cyrl","uk"), ("el","Greek","Ελληνικά","el","ell_Grek","el"),
 ("he","Hebrew","עברית","iw","heb_Hebr","he"), ("sv","Swedish","Svenska","sv","swe_Latn","sv"),
 ("da","Danish","Dansk","da","dan_Latn","da"), ("no","Norwegian","Norsk","no","nob_Latn","no"),
 ("fi","Finnish","Suomi","fi","fin_Latn","fi"), ("cs","Czech","Čeština","cs","ces_Latn","cs"),
 ("ro","Romanian","Română","ro","ron_Latn","ro"), ("hu","Hungarian","Magyar","hu","hun_Latn","hu"),
 ("bg","Bulgarian","Български","bg","bul_Cyrl","bg"), ("sr","Serbian","Српски","sr","srp_Cyrl","sr"),
 ("hr","Croatian","Hrvatski","hr","hrv_Latn","hr"), ("sw","Swahili","Kiswahili","sw","swh_Latn","sw"),
 ("am","Amharic","አማርኛ","am","amh_Ethi","am"), ("tl","Filipino","Filipino","tl","tgl_Latn","tl"),
 ("km","Khmer","ខ្មែរ","km","khm_Khmr","km"), ("lo","Lao","ລາວ","lo","lao_Laoo","lo"),
 ("my","Burmese","မြန်မာ","my","mya_Mymr","my"), ("uz","Uzbek","Oʻzbek","uz","uzn_Latn","uz"),
 ("kk","Kazakh","Қазақ","kk","kaz_Cyrl","kk"), ("ps","Pashto","پښتو","ps","pbt_Arab","ps"),
 ("sd","Sindhi","سنڌي","sd","snd_Arab","sd"), ("ha","Hausa","Hausa","ha","hau_Latn","ha"),
 ("yo","Yoruba","Yorùbá","yo","yor_Latn","yo"), ("zu","Zulu","isiZulu","zu","zul_Latn",None),
 ("af","Afrikaans","Afrikaans","af","afr_Latn","af"),
]
BY = {x[0]: x for x in L}
AUTO = ("auto", "Auto-detect", "Auto", "auto", None, None)
def name(code): return BY[code][1] if code in BY else "Auto-detect"
def short(code): return {"bn": "BN", "en": "EN", "zh": "ZH", "zt": "ZH"}.get(code, code.upper()) if code != "auto" else "AUTO"
