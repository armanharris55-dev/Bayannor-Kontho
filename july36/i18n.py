"""Interface language: English (default) or Bangla. t("English text") returns the Bangla text when the interface is set to Bangla.
Add or fix a translation in BN below; anything missing simply stays English."""
_lang = "en"

def set_lang(code): global _lang; _lang = "bn" if code == "bn" else "en"
def lang(): return _lang
def t(s): return BN.get(s, EN.get(s, s)) if _lang == "bn" else EN.get(s, s)

# long English texts that are referenced by a short key
EN = {
 "CHART_FOOT": "Order: type the consonant first, then the kar sign (Unicode order), or kar first in Bijoy-style. Conjunct = consonant + ্ (the G key) + consonant. Reph = র + ্ + consonant. Ctrl / Alt shortcuts are never touched. Keys in other places than you are used to? Settings > Unicode typing > Edit key layout file.",
 "LICENCES_TEXT": "This app uses these open-source components:\n - OpenAI Whisper models (MIT) and faster-whisper (MIT)\n - CTranslate2 (MIT), SentencePiece (Apache-2.0), Tokenizers (Apache-2.0), NumPy (BSD-3), sounddevice (MIT), pyperclip (BSD)\n - PyQt6 (GPL v3 / Riverbank commercial licence)\n - Offline translation pack: NLLB-200 by Meta (CC-BY-NC 4.0, non-commercial)\n - The Bangla speech model is a community fine-tune of Whisper; see its Hugging Face page for its licence.\nPlease review these licences before any commercial distribution.",
 "PERM_TEXT": "This app needs your <b>microphone</b> to type what you say, and a <b>keyboard hook</b> to type Unicode Bangla in any app. Nothing is sent anywhere: speech recognition runs on this computer.",
}

BN = {
 "10 seconds": "১০ সেকেন্ড", "3 seconds": "৩ সেকেন্ড", "4 seconds": "৪ সেকেন্ড", "5 seconds": "৫ সেকেন্ড", "Never": "কখনো না",
 "About": "পরিচিতি", "About the developer": "ডেভেলপার সম্পর্কে", "Legal": "আইনি তথ্য", "Version": "ভার্সন", "by": "তৈরি করেছে", "Website": "ওয়েবসাইট",
 "Developer portfolio": "ডেভেলপারের পোর্টফোলিও", "Order a custom website": "নিজের ওয়েবসাইট অর্ডার করুন", "Open-source licences": "ওপেন-সোর্স লাইসেন্স",
 "Offline voice typing & Unicode Bangla keyboard": "অফলাইন ভয়েস টাইপিং ও ইউনিকোড বাংলা কীবোর্ড",
 "General": "সাধারণ", "Hotkeys": "হটকি", "Microphone": "মাইক্রোফোন", "Voice models": "ভয়েস মডেল", "Translation": "অনুবাদ", "Unicode typing": "ইউনিকোড টাইপিং", "Settings": "সেটিংস",
 "Language & behaviour": "ভাষা ও আচরণ", "Typing & voice language": "টাইপিং ও ভয়েসের ভাষা", "Interface language": "ইন্টারফেসের ভাষা", "Start with Windows": "Windows চালু হলে সাথে চালু করুন",
 "Add punctuation and a capital letter automatically": "স্বয়ংক্রিয়ভাবে যতিচিহ্ন ও বড় হাতের অক্ষর বসান", "Show the start-up screen": "শুরুর স্ক্রিন দেখান", "The basics.": "মূল বিষয়গুলো।",
 "Toolbar": "টুলবার", "Drag it from anywhere. Right-click it for Hide and Auto-hide. When hidden, double-click it to bring it back.": "যেকোনো জায়গা ধরে টেনে সরান। লুকাতে ও অটো-হাইড ঠিক করতে ডান-ক্লিক করুন। লুকানো থাকলে ডাবল-ক্লিক করলে ফিরে আসবে।",
 "Size": "আকার", "Auto-hide after": "এত সময় পর অটো-হাইড", "Reset toolbar position": "টুলবারের অবস্থান আগের মতো করুন", "Hide now": "এখনই লুকান",
 "Updates": "আপডেট", "Check for updates automatically": "স্বয়ংক্রিয়ভাবে আপডেট খুঁজুন", "Check for updates now": "এখনই আপডেট খুঁজুন", "Check for updates": "আপডেট খুঁজুন",
 "Keyboard shortcuts": "কীবোর্ড শর্টকাট", "Click a button, then press the keys you want (for example Alt, F8 or Ctrl+Shift+L). Esc cancels.": "একটি বাটনে ক্লিক করে পছন্দের কী চাপুন (যেমন Alt, F8 বা Ctrl+Shift+L)। Esc চাপলে বাতিল।",
 "Push-to-talk (hold, speak, release)": "বলার কী (ধরে রাখুন, বলুন, ছাড়ুন)", "Switch language": "ভাষা বদলান", "Translate selected text": "নির্বাচিত লেখা অনুবাদ করুন", "Everything can be changed.": "সবকিছু বদলানো যায়।", "Press keys…": "কী চাপুন…",
 "Input device": "ইনপুট ডিভাইস", "Automatic = a connected headset or Bluetooth headphones are used at once; when you remove them the app goes back to the Windows default microphone.": "অটোমেটিক = হেডসেট বা ব্লুটুথ হেডফোন লাগালেই সেটার মাইক ব্যবহার হবে; খুলে ফেললে আবার Windows-এর ডিফল্ট মাইকে ফিরবে।",
 "Automatic (headset if connected, else Windows default)": "অটোমেটিক (হেডসেট থাকলে সেটা, নইলে Windows ডিফল্ট)", "Prefer a headset / headphones microphone when one is connected": "হেডসেট বা হেডফোন লাগানো থাকলে তার মাইককে অগ্রাধিকার দিন",
 "Test": "পরীক্ষা", "Test microphone (speak for 2 seconds)": "মাইক পরীক্ষা করুন (২ সেকেন্ড বলুন)", "Speak now…": "এখন বলুন…", "Choose how the app listens.": "অ্যাপ কীভাবে শুনবে তা ঠিক করুন।",
 "Permissions & status": "অনুমতি ও অবস্থা", "Open Windows microphone privacy settings": "Windows-এর মাইক প্রাইভেসি সেটিংস খুলুন", "Keyboard hook:": "কীবোর্ড হুক:", "Keyboard hook: running": "কীবোর্ড হুক: চলছে", "not running": "চলছে না",
 "Window access: normal": "উইন্ডো অ্যাক্সেস: স্বাভাবিক", "The focused app runs as administrator: start this app as administrator to type into it.": "যে অ্যাপে লিখছেন সেটা অ্যাডমিনিস্ট্রেটর হিসেবে চলছে: সেখানে লিখতে এই অ্যাপও অ্যাডমিনিস্ট্রেটর হিসেবে চালান।",
 "Could not open the microphone:": "মাইক খোলা যায়নি:", "Check Windows > Privacy > Microphone.": "Windows > Privacy > Microphone দেখুন।", "Could not open the microphone. Allow it in Windows settings.": "মাইক খোলা যায়নি। Windows সেটিংসে অনুমতি দিন।",
 "This microphone is SILENT. Fix it in Windows > Sound > Input (right device, volume 100, not muted, driver installed), or choose another device above.": "এই মাইক সম্পূর্ণ নীরব। Windows > Sound > Input-এ ঠিক করুন (সঠিক ডিভাইস, ভলিউম ১০০, মিউট নয়, ড্রাইভার ইনস্টল), অথবা ওপর থেকে অন্য ডিভাইস বাছুন।",
 "Very quiet. Raise the microphone volume in Windows or speak closer.": "খুব আস্তে। Windows-এ মাইকের ভলিউম বাড়ান বা কাছে এসে বলুন।", "The microphone works.": "মাইক ঠিকমতো কাজ করছে।", "Silent. Check Windows > Sound > Input.": "নীরব। Windows > Sound > Input দেখুন।",
 "Voice models": "ভয়েস মডেল", "Models download in the background. Until one is ready you can already type Unicode Bangla and translate selected text; voice starts the moment the download finishes.": "মডেল পেছনে ডাউনলোড হয়। তৈরি না হওয়া পর্যন্ত ইউনিকোড বাংলা টাইপ ও নির্বাচিত লেখা অনুবাদ চলবে; ডাউনলোড শেষ হলেই ভয়েস চালু হবে।",
 "Download the model of the selected language automatically": "নির্বাচিত ভাষার মডেল স্বয়ংক্রিয়ভাবে ডাউনলোড করুন", "Bangla (~1.5 GB)": "বাংলা (~১.৫ GB)", "English small (~0.5 GB, faster)": "ইংরেজি ছোট (~০.৫ GB, দ্রুত)", "English medium (~1.5 GB, more accurate)": "ইংরেজি মাঝারি (~১.৫ GB, বেশি নির্ভুল)",
 "Download": "ডাউনলোড", "Options": "অপশন", "English model to use": "ইংরেজির জন্য মডেল", "Small (faster)": "ছোট (দ্রুত)", "Medium (more accurate)": "মাঝারি (বেশি নির্ভুল)", "Run on (after restart)": "যেটাতে চলবে (রিস্টার্টের পর)",
 "Automatic (GPU if available)": "অটোমেটিক (GPU থাকলে সেটা)", "CPU only": "শুধু CPU", "GPU (CUDA)": "GPU (CUDA)", "Speech recognition runs on this computer.": "বলা কথা চেনার কাজ এই কম্পিউটারেই হয়।",
 "Installed and ready": "ইনস্টল করা ও প্রস্তুত", "Installed (loads when needed)": "ইনস্টল করা (দরকারে লোড হবে)", "Not installed": "ইনস্টল করা নেই", "Downloading {p}%": "ডাউনলোড হচ্ছে {p}%", "Loading…": "লোড হচ্ছে…",
 "Translation engine": "অনুবাদের ইঞ্জিন", "Use online translation when the internet works": "ইন্টারনেট থাকলে অনলাইন অনুবাদ ব্যবহার করুন", "Download offline pack (~2.5 GB, non-commercial licence)": "অফলাইন প্যাক ডাউনলোড (~২.৫ GB, অবাণিজ্যিক লাইসেন্স)",
 "Offline translation pack:": "অফলাইন অনুবাদ প্যাক:", "installed": "ইনস্টল করা আছে", "not installed (online translation only)": "ইনস্টল করা নেই (শুধু অনলাইন অনুবাদ)",
 "Online first; the offline pack works without internet. Pick the languages with the Translate button on the toolbar.": "আগে অনলাইন; অফলাইন প্যাক ইন্টারনেট ছাড়া চলে। ভাষা বাছতে টুলবারের Translate বাটন ব্যবহার করুন।",
 "Unicode Bangla keyboard": "ইউনিকোড বাংলা কীবোর্ড", "Type with your physical keyboard; Bangla appears in every app.": "আপনার কীবোর্ড দিয়ে টাইপ করুন; সব অ্যাপে বাংলা আসবে।", "Kar typing order": "কার টাইপের ক্রম",
 "Bijoy-style: type ি ে ৈ BEFORE the consonant": "বিজয়-স্টাইল: ি ে ৈ ব্যঞ্জনের আগে টাইপ করুন", "Unicode order: type ি ে ৈ AFTER the consonant": "ইউনিকোড ক্রম: ি ে ৈ ব্যঞ্জনের পরে টাইপ করুন",
 "Show the Bangla keyboard chart (what each key types)": "বাংলা কীবোর্ড চার্ট দেখুন (কোন কী কী টাইপ করে)", "Edit key layout file (advanced: change single keys)": "কী-লেআউট ফাইল সম্পাদনা (উন্নত: আলাদা কী বদলান)",
 "Kar signs, hasanta (্), conjuncts and reph all work in both orders.": "কার, হসন্ত (্), যুক্তাক্ষর ও রেফ দুই ক্রমেই কাজ করে।", "Bangla keyboard chart (Unicode mode)": "বাংলা কীবোর্ড চার্ট (ইউনিকোড মোড)",
 "Big letter = the key, upper-right = Shift, lower-right = Right Alt (AltGr), gray = the English key": "বড় অক্ষর = কী, ওপরে ডানে = Shift, নিচে ডানে = Right Alt (AltGr), ধূসর = ইংরেজি কী",
 "Language": "ভাষা", "Unicode": "ইউনিকোড", "Unicode (Bangla)": "ইউনিকোড (বাংলা)", "English": "English", "Translate": "অনুবাদ", "Translate my voice": "আমার কণ্ঠ অনুবাদ করুন", "From": "যে ভাষা থেকে", "To": "যে ভাষায়", "Auto-detect": "নিজে শনাক্ত",
 "Online when the internet works, otherwise the offline pack (Settings > Translation).": "ইন্টারনেট থাকলে অনলাইন, নইলে অফলাইন প্যাক (Settings > Translation)।", "Typed text: select it, press {key} to replace it with the translation.": "টাইপ করা লেখা: লেখাটি সিলেক্ট করে {key} চাপুন, অনুবাদে বদলে যাবে।",
 "Recording…": "রেকর্ড হচ্ছে…", "Processing…": "প্রক্রিয়াকরণ…", "Translating…": "অনুবাদ হচ্ছে…", "Didn't catch that": "শুনতে পাইনি", "Select some text first, then press the hotkey": "আগে কিছু লেখা সিলেক্ট করুন, তারপর হটকি চাপুন",
 "No sound from the microphone — Settings > Microphone > Test": "মাইক থেকে কোনো শব্দ আসছে না — Settings > Microphone > Test দেখুন", "Microphone error:": "মাইকের সমস্যা:", "Error:": "ত্রুটি:", "Voice engine is loading…": "ভয়েস ইঞ্জিন লোড হচ্ছে…",
 "Voice model not downloaded yet — see Settings > Voice models": "ভয়েস মডেল এখনও ডাউনলোড হয়নি — Settings > Voice models দেখুন", "Voice model not ready — see Settings > Voice models": "ভয়েস মডেল প্রস্তুত নয় — Settings > Voice models দেখুন",
 "Downloading the voice model ({size}) in the background. Typing and translation work meanwhile.": "ভয়েস মডেল ({size}) পেছনে ডাউনলোড হচ্ছে। এর মধ্যে টাইপিং ও অনুবাদ চলবে।", "Voice model downloading {p}% — typing & translation work meanwhile": "ভয়েস মডেল ডাউনলোড হচ্ছে {p}% — এর মধ্যে টাইপিং ও অনুবাদ চলবে",
 "Voice model:": "ভয়েস মডেল:", "retry in Settings": "Settings থেকে আবার চেষ্টা করুন", "Can't type into an administrator window. Run the app as administrator.": "অ্যাডমিনিস্ট্রেটর উইন্ডোতে লেখা যাচ্ছে না। অ্যাপটি অ্যাডমিনিস্ট্রেটর হিসেবে চালান।",
 "Can't reach an administrator window. Run the app as administrator.": "অ্যাডমিনিস্ট্রেটর উইন্ডোতে পৌঁছানো যাচ্ছে না। অ্যাপটি অ্যাডমিনিস্ট্রেটর হিসেবে চালান।", "Speech recognition does not support {lang}. Pick another From language.": "{lang} ভাষার কথা চেনা সম্ভব নয়। অন্য একটি ভাষা বাছুন।",
 "You already have the latest version ({v}).": "আপনার কাছে সর্বশেষ সংস্করণ ({v}) আছে।", "Could not check for updates:": "আপডেট খোঁজা যায়নি:", "Could not check for updates.": "আপডেট খোঁজা যায়নি।",
 "Show": "দেখান", "History": "ইতিহাস", "Quit": "বন্ধ করুন", "Refresh": "রিফ্রেশ", "Clear all": "সব মুছুন", "Copy result": "ফলাফল কপি", "Copy original": "মূল লেখা কপি", "Voice": "ভয়েস", "Voice → translated": "ভয়েস → অনুবাদ", "Selection → translated": "সিলেকশন → অনুবাদ", "original": "মূল",
 "Everything you dictated or translated (stored only on this PC). Click an entry to see it; copy it with the buttons.": "আপনার বলা ও অনুবাদ করা সব লেখা (শুধু এই পিসিতে থাকে)। দেখতে একটিতে ক্লিক করুন, বাটন দিয়ে কপি করুন।", "Nothing yet. Dictate or translate something and it will appear here.": "এখনও কিছু নেই। কিছু বললে বা অনুবাদ করলে এখানে আসবে।",
 "Continue": "চালিয়ে যান", "Allow microphone": "মাইকের অনুমতি", "Welcome to": "স্বাগতম —",
 "CHART_FOOT": "ক্রম: আগে ব্যঞ্জন, তারপর কার (ইউনিকোড ক্রম), অথবা বিজয়-স্টাইলে আগে কার। যুক্তাক্ষর = ব্যঞ্জন + ্ (G কী) + ব্যঞ্জন। রেফ = র + ্ + ব্যঞ্জন। Ctrl / Alt শর্টকাটে হাত পড়ে না। কী অন্য জায়গায়? Settings > ইউনিকোড টাইপিং > কী-লেআউট ফাইল।",
 "PERM_TEXT": "এই অ্যাপের <b>মাইক্রোফোন</b> লাগে আপনার কথা লিখতে, আর <b>কীবোর্ড হুক</b> লাগে যেকোনো অ্যাপে ইউনিকোড বাংলা টাইপ করতে। কিছুই কোথাও পাঠানো হয় না: কথা চেনার কাজ এই কম্পিউটারেই হয়।",
 "LICENCES_TEXT": "এই অ্যাপ নিচের ওপেন-সোর্স উপাদান ব্যবহার করে:\n - OpenAI Whisper মডেল (MIT) ও faster-whisper (MIT)\n - CTranslate2 (MIT), SentencePiece (Apache-2.0), Tokenizers (Apache-2.0), NumPy (BSD-3), sounddevice (MIT), pyperclip (BSD)\n - PyQt6 (GPL v3 / Riverbank বাণিজ্যিক লাইসেন্স)\n - অফলাইন অনুবাদ প্যাক: Meta-র NLLB-200 (CC-BY-NC 4.0, অবাণিজ্যিক)\n - বাংলা ভয়েস মডেলটি Whisper-এর কমিউনিটি ফাইন-টিউন; এর লাইসেন্স Hugging Face পেজে দেখুন।\nবাণিজ্যিকভাবে বিলি করার আগে এই লাইসেন্সগুলো দেখে নিন।",
}
