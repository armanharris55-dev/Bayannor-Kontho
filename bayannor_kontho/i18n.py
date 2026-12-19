"""App language (English / বাংলা). Strings are written in English in the code; t() / localize() swap in the Bangla text when the
interface language is Bangla. Missing entries simply stay in English."""
import re

lang = "en"
def set_lang(l): global lang; lang = l if l in ("en", "bn") else "en"
def is_bn(): return lang == "bn"
_DG = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
def digits(s): return str(s).translate(_DG) if lang == "bn" else str(s)

BN = {
 "Fast: small model (about 0.5 GB)": "দ্রুত: ছোট মডেল (প্রায় ০.৫ জিবি)", "Better: medium model (about 1.5 GB)": "ভালো: মাঝারি মডেল (প্রায় ১.৫ জিবি)", "Best: large turbo model (about 1.6 GB)": "সেরা: বড় টার্বো মডেল (প্রায় ১.৬ জিবি)",
 "Bangla voice model (made for Bangla, about 1.5 GB)": "বাংলা ভয়েস মডেল (বাংলার জন্য তৈরি, প্রায় ১.৫ জিবি)", "English / other languages: Fast (about 0.5 GB)": "ইংরেজি ও অন্য ভাষা: দ্রুত (প্রায় ০.৫ জিবি)",
 "English / other languages: Better (about 1.5 GB)": "ইংরেজি ও অন্য ভাষা: ভালো (প্রায় ১.৫ জিবি)", "English / other languages: Best (about 1.6 GB)": "ইংরেজি ও অন্য ভাষা: সেরা (প্রায় ১.৬ জিবি)", "English voice quality": "ইংরেজি ভয়েসের মান",
 "Better and Best understand English more accurately but need more memory and are slower on a computer without a graphics card. Bangla always uses its own Bangla model. For the most accurate Bangla and English choose Cloud mode (Gemini API).": "ভালো ও সেরা মডেল ইংরেজি আরও নির্ভুল বোঝে, তবে বেশি মেমোরি লাগে আর গ্রাফিক্স কার্ড ছাড়া কম্পিউটারে ধীর চলে। বাংলার জন্য সবসময় আলাদা বাংলা মডেল ব্যবহার হয়। বাংলা ও ইংরেজি সবচেয়ে নির্ভুল পেতে ক্লাউড মোড (জেমিনি এপিআই) বেছে নিন।",
 "Type Bangla on the keyboard, or type ami and get আমি. Real Unicode, works everywhere.": "কিবোর্ডে বাংলা লিখুন, বা ami লিখে আমি পান। আসল ইউনিকোড, সব জায়গায় চলে।",
 "Unicode typing language": "ইউনিকোড টাইপের ভাষা", "Bangla is built in. Any other language uses its Windows keyboard layout, which this app switches on for you while the toolbar language is Unicode.": "বাংলা অ্যাপেই আছে। অন্য যেকোনো ভাষা Windows-এর নিজের কিবোর্ড লেআউটে চলে; টুলবারের ভাষা ইউনিকোড থাকলে অ্যাপ নিজেই সেটা চালু করে দেয়।",
 "Key list": "কী লিস্ট", "See the full keyboard layout": "পুরো কিবোর্ড লেআউট দেখুন", "Gemini API and key": "জেমিনি এপিআই ও কী", "Keyboard layout chart": "কিবোর্ড লেআউট চার্ট",
 "Translate my voice": "আমার ভয়েস অনুবাদ করুন", "More languages…": "আরও ভাষা…", "to speak": "বলতে", "Set your push-to-talk key": "পুশ-টু-টক কী ঠিক করুন",
 "Show live captions at the bottom right while I speak": "কথা বলার সময় নিচের ডান দিকে লাইভ লেখা দেখান", "A see-through card shows what you say, then the translation. In Cloud mode the words appear while you are still speaking.": "একটি স্বচ্ছ কার্ডে আপনি যা বলছেন তা দেখা যায়, তারপর অনুবাদ। ক্লাউড মোডে কথা বলার মাঝেই লেখা আসতে থাকে।",
 # toolbar / popups / menu
 "Language": "ভাষা", "Translate": "অনুবাদ", "Voice": "ভয়েস", "Listening": "শুনছি", "Bangla": "বাংলা", "English": "ইংরেজি", "Off": "বন্ধ",
 "Fade now (double-click to bring back)": "এখনই হালকা করুন (ফেরাতে ডাবল-ক্লিক)", "Open the toolbar": "টুলবার খুলুন", "Collapse to the logo": "লোগোতে গুটিয়ে নিন", "Collapse to the arrow": "ছোট তীরে গুটিয়ে নিন", "Hide the toolbar (bring it back from the tray icon)": "টুলবার লুকান (ট্রে আইকন থেকে ফেরত আসবে)",
 "History": "ইতিহাস", "Settings": "সেটিংস", "Quit": "বন্ধ করুন", "Cancel recording": "রেকর্ডিং বাতিল", "Show toolbar": "টুলবার দেখান", "Check for updates": "আপডেট দেখুন", "Mode": "মোড", "Cloud": "ক্লাউড", "Offline": "অফলাইন", "Cloud mode (Gemini)": "ক্লাউড মোড (জেমিনি)", "Offline mode": "অফলাইন মোড",
 "Checking for updates…": "আপডেট দেখা হচ্ছে…", "Installing the update…": "আপডেট ইনস্টল হচ্ছে…",
 "Cloud (Gemini API)": "ক্লাউড (জেমিনি এপিআই)", "Offline (this computer only)": "অফলাইন (শুধু এই কম্পিউটারে)", "Voice typing and translation": "ভয়েস টাইপিং ও অনুবাদ", "Choose Cloud or Offline mode.": "ক্লাউড না অফলাইন মোড বেছে নিন।",
 "Cloud mode needs a Gemini key. Settings, Gemini AI.": "ক্লাউড মোডে জেমিনি কী লাগে। সেটিংস > জেমিনি এআই দেখুন।",
 "Install a new version at start-up by itself (while the start-up screen is showing)": "চালু হওয়ার সময় নতুন ভার্সন নিজে থেকে ইনস্টল হোক (স্টার্ট-আপ স্ক্রিন চলাকালীন)",
 "Unicode, Bangla keyboard": "ইউনিকোড, বাংলা কিবোর্ড", "Voice and typing": "ভয়েস ও টাইপিং",
 "Bangla → English": "বাংলা → ইংরেজি", "English → Bangla": "ইংরেজি → বাংলা", "From": "যে ভাষা থেকে", "To": "যে ভাষায়", "Auto-detect": "নিজে থেকে চিনুন",
 "Translate my voice as I speak": "কথা বলার সময় আমার ভয়েস অনুবাদ করুন",
 # bubbles / messages
 "More": "আরও", "Helps count and improve the app. Sent: a random number (not your name), the app version, your country and city, when the app opens and closes, and how many times each feature is used. Never your text, voice, keys or files. Turn it off any time.": "অ্যাপ গোনা ও উন্নত করতে সাহায্য করে। পাঠানো হয়: একটি এলোমেলো নম্বর (আপনার নাম নয়), অ্যাপের সংস্করণ, আপনার দেশ ও শহর, অ্যাপ কখন খোলা ও বন্ধ হলো, এবং প্রতিটি ফিচার কতবার ব্যবহার হলো। কখনো আপনার লেখা, ভয়েস, কী বা ফাইল নয়। যেকোনো সময় বন্ধ করতে পারেন।", "Speak to me like Siri": "সিরির মতো কথা বলুন", "Says \"Yes, go ahead\" when you press the key and \"Thank you\" when you let go. The voice is made once with your Gemini key, then it works offline.": "কী চাপলে \"জি বলুন\" আর ছাড়লে \"ধন্যবাদ\" বলে। ভয়েসটি আপনার Gemini key দিয়ে একবার তৈরি হয়, তারপর অফলাইনেও চলে।", "Done": "হয়ে গেছে", "Go ahead, I'm listening": "জি বলুন, আমি শুনছি", "Got it, doing it now": "ঠিক আছে, আমি করে দিচ্ছি", "Thank you": "ধন্যবাদ", "One moment": "জি, এক মুহূর্ত", "Show the voice animation": "ভয়েস অ্যানিমেশন দেখান", "A glowing Siri-style orb appears at the bottom of the screen while you speak.": "কথা বলার সময় স্ক্রিনের নিচে সিরির মতো একটি রঙিন গোল অ্যানিমেশন আসে।", "tap to switch": "ক্লিক করে বদলান", "Typing…": "লিখছি…", "Translating…": "অনুবাদ হচ্ছে…", "Done": "হয়েছে", "Didn't catch that": "বুঝতে পারিনি", "Loading…": "লোড হচ্ছে…", "Model error": "মডেলে সমস্যা",
 "Voice engine is loading…": "ভয়েস ইঞ্জিন লোড হচ্ছে…", "Voice model not ready. See Settings, Voice models.": "ভয়েস মডেল তৈরি নয়। সেটিংস > ভয়েস মডেল দেখুন।",
 "No sound from the microphone. See Settings, Microphone, Test.": "মাইক্রোফোন থেকে কোনো শব্দ আসছে না। সেটিংস > মাইক্রোফোন > টেস্ট দেখুন।",
 "Select some text first, then press the hotkey": "আগে কিছু লেখা সিলেক্ট করুন, তারপর হটকি চাপুন",
 # start-up
 "Starting…": "চালু হচ্ছে…", "Almost ready…": "প্রায় তৈরি…", "Ready": "তৈরি", "VOICE TYPING · EST. 2026": "ভয়েস টাইপিং · ২০২৬",
 "Speak in any tongue. Watch it type.": "যেকোনো ভাষায় বলুন। লেখা দেখুন।", "Powered by": "পরিচালনায়", "Developed by": "ডেভেলপ করেছেন", "Arman": "আরমান", "Version": "ভার্সন",
 # settings: shell + nav
 "General": "সাধারণ", "Hotkeys": "হটকি", "Microphone": "মাইক্রোফোন", "Voice models": "ভয়েস মডেল", "Gemini AI": "জেমিনি এআই", "Typing": "টাইপিং", "About": "সম্পর্কে",
 "The basics.": "মূল বিষয়গুলো।", "Everything can be changed.": "সবকিছু বদলানো যায়।", "Speech recognition runs on this computer.": "ভয়েস চেনা এই কম্পিউটারেই হয়।",
 "Better accuracy when you are online.": "অনলাইনে থাকলে আরও নির্ভুল।", "Unicode Bangla.": "ইউনিকোড বাংলা।",
 # general
 "Language and behaviour": "ভাষা ও আচরণ", "App language": "অ্যাপের ভাষা", "Typing and voice language": "টাইপিং ও ভয়েসের ভাষা", "Bangla (Unicode)": "বাংলা (ইউনিকোড)",
 "Add punctuation and capital letters automatically": "যতিচিহ্ন ও বড় হাতের অক্ষর নিজে থেকে বসান", "Show the start-up screen": "স্টার্ট-আপ স্ক্রিন দেখান",
 "Play a soft sound when recording starts and ends": "রেকর্ডিং শুরু ও শেষে হালকা শব্দ বাজান",
 "Toolbar": "টুলবার", "Show the toolbar": "টুলবার খুলুন", "Hide the toolbar": "টুলবার লুকান", "Drag the toolbar from anywhere to move it. Right-click it for more options.": "যেকোনো জায়গা থেকে টেনে টুলবার সরান। আরও অপশনের জন্য রাইট-ক্লিক করুন।",
 "Size": "আকার", "Fade the toolbar when I am not using it": "ব্যবহার না করলে টুলবার হালকা হয়ে যাক", "Fade after": "হালকা হবে", "Then collapse to the logo after": "এরপর লোগোতে গুটিয়ে যাবে", "Never": "কখনো না",
 "A faded toolbar is see-through, like a watermark, and ignores clicks. Double-click it to bring it back. When it is hidden, click the eye on the right edge of the screen to open it.": "হালকা টুলবার ওয়াটারমার্কের মতো স্বচ্ছ থাকে এবং ক্লিক নেয় না। ফিরিয়ে আনতে ডাবল-ক্লিক করুন। লুকানো থাকলে স্ক্রিনের ডান পাশের চোখ চিহ্নে ক্লিক করে খুলুন।",
 "Reset toolbar position": "টুলবারের জায়গা রিসেট", "Updates": "আপডেট", "Check for updates automatically": "নিজে থেকে আপডেট দেখুন", "Check for updates now": "এখনই আপডেট দেখুন",
 # hotkeys
 "Keyboard shortcuts": "কিবোর্ড শর্টকাট", "Click a button, then press the keys you want (for example Alt, F8 or Ctrl+Shift+L). Esc cancels.": "একটি বাটনে ক্লিক করে পছন্দের কী চাপুন (যেমন Alt, F8 বা Ctrl+Shift+L)। Esc চাপলে বাতিল।",
 "Push-to-talk (hold, speak, release)": "পুশ-টু-টক (ধরে রাখুন, বলুন, ছাড়ুন)", "Switch language": "ভাষা বদলান", "Translate selected text": "সিলেক্ট করা লেখা অনুবাদ", "Press the keys…": "কী চাপুন…",
 # microphone
 "Input device": "ইনপুট ডিভাইস", "Automatic (headset if connected, else Windows default)": "অটোমেটিক (হেডসেট থাকলে হেডসেট, নইলে উইন্ডোজ ডিফল্ট)",
 "Prefer a headset or headphone microphone when one is connected": "হেডসেট বা হেডফোনের মাইক্রোফোন থাকলে সেটিকে প্রাধান্য দিন",
 "Test": "টেস্ট", "Test microphone (speak for 2 seconds)": "মাইক্রোফোন টেস্ট (২ সেকেন্ড বলুন)", "Permissions and status": "অনুমতি ও অবস্থা", "Open Windows microphone privacy settings": "উইন্ডোজের মাইক্রোফোন প্রাইভেসি সেটিংস খুলুন",
 "Speak now…": "এখন বলুন…", "Testing…": "পরীক্ষা হচ্ছে…", "Keyboard hook running": "কিবোর্ড হুক চালু আছে", "Window access normal": "উইন্ডো অ্যাক্সেস ঠিক আছে",
 # models
 "Download": "ডাউনলোড", "Options": "অপশন", "Download the model of the selected language automatically": "বেছে নেওয়া ভাষার মডেল নিজে থেকে ডাউনলোড হোক",
 "Bangla (about 1.5 GB)": "বাংলা (প্রায় ১.৫ জিবি)", "English small (about 0.5 GB, faster)": "ইংরেজি স্মল (প্রায় ০.৫ জিবি, দ্রুত)", "English medium (about 1.5 GB, more accurate)": "ইংরেজি মিডিয়াম (প্রায় ১.৫ জিবি, বেশি নির্ভুল)",
 "English model to use": "ব্যবহারের ইংরেজি মডেল", "Small (faster)": "স্মল (দ্রুত)", "Medium (more accurate)": "মিডিয়াম (বেশি নির্ভুল)", "Run on (after restart)": "যেটিতে চলবে (রিস্টার্টের পর)",
 "Automatic (GPU if available)": "অটোমেটিক (জিপিইউ থাকলে)", "CPU only": "শুধু সিপিইউ", "GPU (CUDA)": "জিপিইউ (CUDA)",
 "Installed and ready": "ইনস্টল করা ও তৈরি", "Installed (loads when needed)": "ইনস্টল করা (দরকারে লোড হবে)", "Not installed": "ইনস্টল করা নেই",
 # gemini
 "Gemini API key": "জেমিনি এপিআই কী", "Paste your key here (it starts with AIza)": "এখানে কী পেস্ট করুন (AIza দিয়ে শুরু)", "Get free key": "ফ্রি কী নিন", "Test the key": "কী পরীক্ষা করুন",
 "Use Gemini for voice typing when the internet works (more accurate)": "ইন্টারনেট থাকলে ভয়েস টাইপিংয়ে জেমিনি ব্যবহার করুন (বেশি নির্ভুল)", "Use Gemini for translation": "অনুবাদে জেমিনি ব্যবহার করুন",
 "How to get the free key": "ফ্রি কী পাবেন যেভাবে", "Good to know": "জেনে রাখুন", "The key works. Gemini is ready.": "কী ঠিক আছে। জেমিনি তৈরি।",
 "Add a free Google Gemini key for more accurate voice typing and translation. Without a key, Bayannor Kontho keeps working with the offline voice model.": "আরও নির্ভুল ভয়েস টাইপিং ও অনুবাদের জন্য গুগলের ফ্রি জেমিনি কী যোগ করুন। কী না দিলে Bayannor Kontho অফলাইন ভয়েস মডেল দিয়েই চলবে।",
 "1.  Click Get free key. Google AI Studio opens in your browser.": "১।  \"ফ্রি কী নিন\" চাপুন। ব্রাউজারে গুগল এআই স্টুডিও খুলবে।", "2.  Sign in with a Google account and click Create API key.": "২।  গুগল অ্যাকাউন্টে সাইন ইন করে \"Create API key\" চাপুন।",
 "3.  Copy the key, paste it above, then click Test the key.": "৩।  কী কপি করে উপরে পেস্ট করুন, তারপর \"কী পরীক্ষা করুন\" চাপুন।",
 "The free key has daily limits. When it runs out, Bayannor Kontho switches back to the offline model by itself.": "ফ্রি কী-তে দৈনিক সীমা আছে। শেষ হয়ে গেলে Bayannor Kontho নিজে থেকেই অফলাইন মডেলে ফিরে যায়।",
 "With Gemini on, your voice recording or text is sent to Google to be processed. On the free tier Google may use it to improve its products, so do not use it for private material. Turn Gemini off to stay fully offline.": "জেমিনি চালু থাকলে আপনার ভয়েস বা লেখা প্রক্রিয়া করার জন্য গুগলে যায়। ফ্রি সংস্করণে গুগল এটি নিজেদের প্রোডাক্ট উন্নত করতে ব্যবহার করতে পারে, তাই গোপন বিষয়ে ব্যবহার করবেন না। পুরোপুরি অফলাইন থাকতে জেমিনি বন্ধ রাখুন।",
 "The key stays on this computer in your settings file. Every person should use their own free key.": "কী এই কম্পিউটারের সেটিংস ফাইলেই থাকে। প্রত্যেকের নিজের ফ্রি কী ব্যবহার করা উচিত।",
 # translation
 "Translation": "অনুবাদ", "Translation engine": "অনুবাদ ইঞ্জিন", "Use online translation when the internet works": "ইন্টারনেট থাকলে অনলাইন অনুবাদ ব্যবহার করুন",
 "Download offline pack (about 2.5 GB, non-commercial licence)": "অফলাইন প্যাক ডাউনলোড (প্রায় ২.৫ জিবি, অবাণিজ্যিক লাইসেন্স)",
 "Online first; the offline pack works without internet. Pick the languages with the Translate button on the toolbar.": "আগে অনলাইন; অফলাইন প্যাক ইন্টারনেট ছাড়া চলে। ভাষা বেছে নিন টুলবারের অনুবাদ বাটন থেকে।",
 "Offline translation pack installed": "অফলাইন অনুবাদ প্যাক ইনস্টল করা আছে", "Offline translation pack not installed (online translation only)": "অফলাইন অনুবাদ প্যাক নেই (শুধু অনলাইন অনুবাদ)",
 # typing
 "Unicode Bangla keyboard": "ইউনিকোড বাংলা কিবোর্ড", "Keyboard layout": "কিবোর্ড লেআউট", "Banglish: choose \"Banglish\" above, then type English letters. ami = আমি, bangla = বাংলা, kothay = কথায়. Small o is silent inside a word (kolom = কলম) and ো at the end (bhalo = ভালো); capital O always gives ো. Capitals: T ট, D ড, N ণ, S শ, R ড়. ng = ং, ^ = ঁ, ,, = ্ (hasanta). Space or a click ends the word; Backspace edits it.": "বাংলিশ: উপরে \"Banglish\" বেছে ইংরেজি অক্ষরে লিখুন। ami = আমি, bangla = বাংলা, kothay = কথায়। শব্দের মাঝে ছোট o নীরব (kolom = কলম), শেষে ো (bhalo = ভালো); বড় O সবসময় ো। বড় হাতের T ট, D ড, N ণ, S শ, R ড়। ng = ং, ^ = ঁ, ,, = ্ (হসন্ত)। স্পেস বা ক্লিকে শব্দ শেষ; Backspace দিয়ে ঠিক করুন।", "Unicode": "ইউনিকোড", "Banglish": "বাংলিশ", "Bangla and other languages": "বাংলা ও অন্য ভাষা", "Type ami, get আমি": "ami লিখলে আমি হবে", "App": "অ্যাপ", "Keyboard": "কিবোর্ড", "Layout": "লেআউট", "Keyboard map": "কিবোর্ড ম্যাপ", "Full key list": "সব কীর তালিকা", "Updates": "আপডেট", "What changed": "কী বদলেছে", "Installed version": "ইনস্টল করা ভার্সন", "Installed on": "ইনস্টলের তারিখ", "Last checked": "শেষ চেক", "never": "কখনো না", "Look for new versions automatically": "নতুন ভার্সন নিজে থেকে খুঁজুন", "A new version is installed before the app starts, so everyone always has the latest fixes.": "নতুন ভার্সন অ্যাপ চালুর আগেই ইনস্টল হয়, তাই সবাই সবসময় সর্বশেষ সংস্করণ পায়।", "Pick how you type Bangla. Switch between English, Unicode and Banglish from the toolbar's Language button.": "কীভাবে বাংলা লিখবেন বেছে নিন। টুলবারের Language বাটন থেকে English, Unicode ও Banglish বদলান।", "Every key and what it types. Big letter = the key, red = with Shift, grey = with Right Alt (AltGr).": "প্রতিটি কী কী লেখে। বড় অক্ষর = সাধারণ, লাল = Shift সহ, ধূসর = Right Alt (AltGr) সহ।", "Standard Bangla (Unicode)": "প্রচলিত বাংলা (ইউনিকোড)", "Banglish: type ami, get আমি": "বাংলিশ: ami লিখলে আমি হবে", "Bangla national layout (BDS 1738)": "বাংলা জাতীয় লেআউট (BDS 1738)",
 "Kar typing order": "কার টাইপের ক্রম", "Unicode order: type ি ে ৈ AFTER the consonant": "ইউনিকোড ক্রম: ি ে ৈ ব্যঞ্জনের পরে টাইপ করুন",
 "Show the keyboard chart (what each key types)": "কিবোর্ড চার্ট দেখান (কোন কী কী লেখে)", "Edit the key layout file (advanced: change single keys)": "কী লেআউট ফাইল এডিট (অ্যাডভান্সড: আলাদা কী বদলান)",
 "Type with your physical keyboard; Bangla appears in every app. Switch to Bangla with the Language button or the language hotkey.": "আপনার কিবোর্ডে টাইপ করুন; বাংলা সব অ্যাপে আসবে। ভাষা বাটন বা ভাষার হটকি দিয়ে বাংলায় যান।",
 # about
 "What it does": "যা করে", "Voice typing": "ভয়েস টাইপিং", "Unicode Bangla keyboard": "ইউনিকোড বাংলা কিবোর্ড", "Private": "গোপনীয়", "Always current": "সবসময় হালনাগাদ",
 "Hold Alt, speak, release. The text appears at your cursor in any app, in Bangla or English.": "Alt ধরে রাখুন, বলুন, ছাড়ুন। লেখা আপনার কার্সরে বসে যাবে, যেকোনো অ্যাপে, বাংলা বা ইংরেজিতে।",
 "Type Bangla on the keyboard. The result is real Unicode, so it works everywhere.": "কিবোর্ডে বাংলা লিখুন। ফলাফল আসল ইউনিকোড, তাই সব জায়গায় চলে।",
 "Translate your voice or any selected text between Bangla, English and many other languages.": "আপনার ভয়েস বা সিলেক্ট করা লেখা বাংলা, ইংরেজি ও আরও অনেক ভাষায় অনুবাদ করুন।",
 "Speech recognition runs on this computer. Your voice is not uploaded.": "ভয়েস চেনা এই কম্পিউটারেই হয়। আপনার ভয়েস আপলোড হয় না।", "Checks for new versions and asks before installing.": "নতুন সংস্করণ খোঁজে এবং ইনস্টলের আগে জিজ্ঞেস করে।",
 "Bangla and English": "বাংলা ও ইংরেজি", "Works offline": "অফলাইনেও চলে", "Developer": "ডেভেলপার", "Website": "ওয়েবসাইট", "Portfolio": "পোর্টফোলিও", "Email": "ইমেইল", "Legal": "আইনি", "Open-source licences": "ওপেন-সোর্স লাইসেন্স",
 "Open-source licences ": "ওপেন-সোর্স লাইসেন্স", "Order a custom website": "নিজের ওয়েবসাইট অর্ডার করুন",
 # dialogs
 "Allow the microphone": "মাইক্রোফোনের অনুমতি", "Continue": "চালিয়ে যান", "Open Windows microphone settings": "উইন্ডোজের মাইক্রোফোন সেটিংস খুলুন", "Choose your language": "আপনার ভাষা বেছে নিন",
 "Silent. Check Windows Sound settings.": "কোনো শব্দ নেই। উইন্ডোজ সাউন্ড সেটিংস দেখুন।", "The microphone works.": "মাইক্রোফোন ঠিক আছে।", "Could not open the microphone. Allow it in Windows settings.": "মাইক্রোফোন চালু করা গেল না। উইন্ডোজ সেটিংসে অনুমতি দিন।",
 "Update now": "এখনই আপডেট", "Later": "পরে", "Skip this version": "এই সংস্করণ বাদ দিন", "Close": "বন্ধ করুন",
 "Reset": "রিসেট", "Clear": "মুছুন", "Copy": "কপি", "Search": "খুঁজুন",
}
for _n, _b in (("Hindi", "হিন্দি"), ("Urdu", "উর্দু"), ("Arabic", "আরবি"), ("Tamil", "তামিল"), ("Telugu", "তেলুগু"), ("Marathi", "মারাঠি"), ("Gujarati", "গুজরাটি"), ("Kannada", "কন্নড়"), ("Malayalam", "মালয়ালম"),
               ("Punjabi", "পাঞ্জাবি"), ("Nepali", "নেপালি"), ("Sinhala", "সিংহলি"), ("Assamese", "অসমিয়া"), ("Odia", "ওড়িয়া"), ("French", "ফরাসি"), ("Spanish", "স্প্যানিশ"), ("German", "জার্মান"), ("Italian", "ইতালিয়ান"),
               ("Portuguese", "পর্তুগিজ"), ("Russian", "রুশ"), ("Chinese (Simplified)", "চীনা (সরলীকৃত)"), ("Chinese (Traditional)", "চীনা (প্রথাগত)"), ("Japanese", "জাপানি"), ("Korean", "কোরিয়ান"), ("Turkish", "তুর্কি"),
               ("Persian", "ফারসি"), ("Indonesian", "ইন্দোনেশিয়ান"), ("Malay", "মালয়"), ("Thai", "থাই"), ("Vietnamese", "ভিয়েতনামি"), ("Dutch", "ডাচ"), ("Polish", "পোলিশ"), ("Ukrainian", "ইউক্রেনিয়ান"), ("Greek", "গ্রিক"),
               ("Hebrew", "হিব্রু"), ("Swedish", "সুইডিশ"), ("Danish", "ডেনিশ"), ("Norwegian", "নরওয়েজিয়ান"), ("Finnish", "ফিনিশ"), ("Czech", "চেক"), ("Romanian", "রোমানিয়ান"), ("Hungarian", "হাঙ্গেরিয়ান"), ("Bulgarian", "বুলগেরিয়ান"),
               ("Serbian", "সার্বিয়ান"), ("Croatian", "ক্রোয়েশিয়ান"), ("Swahili", "সোয়াহিলি"), ("Amharic", "আমহারিক"), ("Filipino", "ফিলিপিনো"), ("Khmer", "খমের"), ("Lao", "লাও"), ("Burmese", "বর্মি"), ("Uzbek", "উজবেক"),
               ("Kazakh", "কাজাখ"), ("Pashto", "পশতু"), ("Sindhi", "সিন্ধি"), ("Hausa", "হাউসা"), ("Yoruba", "ইওরুবা"), ("Zulu", "জুলু"), ("Afrikaans", "আফ্রিকান্স")): BN[_n] = _b

PATTERNS = [   # (regex, Bangla template using {1} {2}...)
 (r"Hold (.+)", "{1} ধরে রাখুন"), (r"(\d+) seconds", "{1} সেকেন্ড"), (r"Downloading (\d+)%", "ডাউনলোড হচ্ছে {1}%"), (r"Model (\d+)%", "মডেল {1}%"),
 (r"Translated to (.+)", "{1} ভাষায় অনুবাদ হয়েছে"), (r"Version (.+)", "ভার্সন {1}"), (r"Settings$", "সেটিংস"),
 (r"Voice model downloading (\d+)%\. Typing and translation work meanwhile\.", "ভয়েস মডেল ডাউনলোড হচ্ছে {1}%। ততক্ষণ টাইপিং ও অনুবাদ চলবে।"),
 (r"You have version (.+)\. Bayannor Kontho looks for a new version on GitHub every time it starts \(and every 6 hours while it runs\)\.", "আপনার ভার্সন {1}। Bayannor Kontho প্রতিবার চালু হওয়ার সময় (এবং চলাকালীন প্রতি ৬ ঘণ্টায়) গিটহাবে নতুন সংস্করণ খোঁজে।"),
 (r"Downloading update (.+)… (\d+) / (\d+) MB", "আপডেট {1} ডাউনলোড হচ্ছে… {2} / {3} এমবি"), (r"Downloading update (.+)…", "আপডেট {1} ডাউনলোড হচ্ছে…"),
 (r"Cloud = Gemini API.*", "ক্লাউড = জেমিনি এপিআই (বানান ঠিক, আর কথার অর্থ বুঝে ? ও ।)। অফলাইন = সবকিছু এই কম্পিউটারেই, ইন্টারনেট লাগে না, তাই খুব দ্রুত। টুলবারের মোড বাটনেও বদলাতে পারেন।"),
 (r"Used in Cloud mode: add a free Google Gemini key\..*", "ক্লাউড মোডে ব্যবহার হয়: গুগলের ফ্রি জেমিনি কী যোগ করুন। অফলাইন মোডে কী লাগে না।"),
 (r"Start Bayannor Kontho when Windows starts", "উইন্ডোজ চালু হলে Bayannor Kontho চালু হোক"), (r"Powered by (.+)", "{1} দ্বারা পরিচালিত"),
 (r"To translate typed text: select it and press (.+)\. Works online, or offline after you download the pack in Settings\.", "লেখা অনুবাদ করতে: লেখাটি সিলেক্ট করে {1} চাপুন। অনলাইনে চলে, অথবা সেটিংস থেকে প্যাক নামালে অফলাইনেও।"),
 (r"Level ([\d.]+): the microphone works\.", "লেভেল {1}: মাইক্রোফোন ঠিক আছে।"),
 (r"Automatic = a connected headset.*", "অটোমেটিক = হেডসেট বা ব্লুটুথ হেডফোন লাগালে সেটিই ব্যবহার হয়; খুলে নিলে উইন্ডোজের ডিফল্ট মাইক্রোফোনে ফিরে যায়।"),
 (r"Models download in the background.*", "মডেল ব্যাকগ্রাউন্ডে ডাউনলোড হয়। তৈরি না হওয়া পর্যন্ত ইউনিকোড বাংলা টাইপ ও লেখা অনুবাদ চলবে; ডাউনলোড শেষ হলেই ভয়েস চালু হবে।"),
]
_PAT = [(re.compile(p + r"\Z", re.S), t) for p, t in PATTERNS]
_TAG = re.compile(r"(<[^>]+>)")

def _one(core):
    if core in BN: return BN[core]
    for rx, tpl in _PAT:
        m = rx.match(core)
        if m:
            out = tpl
            for i, g in enumerate(m.groups(), 1): out = out.replace("{%d}" % i, BN.get(g, g) if g in BN else g)
            return out
    return None

def t(s):
    """Translate one plain string or a rich-text (HTML) string. English is returned unchanged."""
    if lang != "bn" or not s: return s
    if "<" not in s:
        core = s.strip(); r = _one(core)
        return s.replace(core, r, 1) if r else s
    out = []
    for seg in _TAG.split(s):
        if seg.startswith("<") or not seg.strip(): out.append(seg); continue
        lead = seg[:len(seg) - len(seg.lstrip())]; core = seg.strip().replace("&nbsp;", " ").strip(); r = _one(core)
        out.append((lead + r) if r else seg)
    return "".join(out)

def localize(root):
    """Translate the texts of all widgets under root (labels, buttons, check boxes, combo items, tool tips, window title)."""
    if lang != "bn": return
    from PyQt6.QtWidgets import QWidget, QLabel, QAbstractButton, QComboBox, QLineEdit, QListWidget
    ws = [root] + root.findChildren(QWidget)
    for w in ws:
        if w.property("nolocalize"): continue
        try:
            if w.windowTitle(): w.setWindowTitle(t(w.windowTitle()))
            if w.toolTip(): w.setToolTip(t(w.toolTip()))
            if isinstance(w, QLabel) and w.text(): w.setText(t(w.text()))
            elif isinstance(w, QAbstractButton) and w.text(): w.setText(t(w.text()))
            elif isinstance(w, QComboBox):
                for i in range(w.count()): w.setItemText(i, t(w.itemText(i)))
            elif isinstance(w, QLineEdit) and w.placeholderText(): w.setPlaceholderText(t(w.placeholderText()))
            elif isinstance(w, QListWidget):
                for i in range(w.count()): w.item(i).setText(t(w.item(i).text()))
        except Exception: pass

BN.update({
 "Coming soon: under construction": "শীঘ্রই আসছে: তৈরির কাজ চলছে", "Show only icons": "শুধু আইকন দেখান", "A short bar of icons. Click an icon to open its list. Turn it off to see the words too.": "আইকনের ছোট বার। আইকনে ক্লিক করলে তার তালিকা খোলে। বন্ধ করলে লেখাও দেখা যাবে।", "Translate my voice": "আমার কণ্ঠ অনুবাদ করুন",
 "Coming soon": "শীঘ্রই আসছে", "Build under construction": "তৈরির কাজ চলছে", "This part is still being built. It will appear here as soon as it is ready.": "এই অংশটি এখনো তৈরি হচ্ছে। তৈরি হলেই এখানে চলে আসবে।", "Coming soon: this part is still being built": "শীঘ্রই আসছে: এই অংশটি এখনো তৈরি হচ্ছে",
 "Share anonymous usage numbers": "নামহীন ব্যবহারের সংখ্যা পাঠান", "Helps count how many people use the app. Only a random number, the app version and whether it is running are sent. Never your text, voice, keys or files.": "কতজন অ্যাপ ব্যবহার করছেন তা গুনতে সাহায্য করে। শুধু একটি এলোমেলো নম্বর, অ্যাপের সংস্করণ আর অ্যাপ চালু আছে কিনা পাঠানো হয়। আপনার লেখা, কণ্ঠ, কী বা ফাইল কখনোই নয়।",
 "Admin": "অ্যাডমিন", "Admin access": "অ্যাডমিন অ্যাক্সেস", "Numbers": "সংখ্যা", "Your server": "আপনার সার্ভার", "Features for everybody": "সবার জন্য ফিচার",
 "Translate selected text: select some text, then press this key. In a message box or any text field the text is replaced by its translation. On a web page or any other text you can only read, the Translate button appears above the small side tab; click it.": "লেখা অনুবাদ: কিছু টেক্সট সিলেক্ট করে এই কী চাপুন। মেসেজ বক্স বা যেকোনো লেখার ঘরে টেক্সটটি অনুবাদ দিয়ে বদলে যাবে। ওয়েব পেজ বা অন্য যেসব লেখা শুধু পড়া যায় সেখানে পাশের ছোট ট্যাবের উপরে অনুবাদ বাটন আসবে; সেটিতে ক্লিক করুন।",
 "Not set": "সেট করা নেই", "not saved yet": "এখনো সেভ হয়নি", "Save hotkeys": "হটকি সেভ করুন", "Clear": "মুছুন", "Saved. Your hotkeys work now.": "সেভ হয়েছে। আপনার হটকি এখন কাজ করবে।", "Two actions use the same keys. Change one of them.": "দুটি কাজে একই কী দেওয়া হয়েছে। একটি বদলান।",
 "No keys are set at first. Click a button, press the keys you want (for example Alt, F8 or Ctrl+Shift+L), then click Save. Esc cancels.": "শুরুতে কোনো কী সেট করা নেই। একটি বাটনে ক্লিক করে পছন্দের কী চাপুন (যেমন Alt, F8 বা Ctrl+Shift+L), তারপর সেভ চাপুন। Esc দিলে বাতিল।",
 "Nothing is set for you. You choose your own keys.": "আপনার জন্য কিছু আগে থেকে সেট করা নেই। নিজের কী নিজে বেছে নিন।", "Set your push-to-talk key first: Settings, Hotkeys, then Save": "আগে পুশ-টু-টক কী সেট করুন: সেটিংস, হটকি, তারপর সেভ",
 "Everything important in one place.": "সব দরকারি জিনিস এক জায়গায়।", "Gemini API and key": "ভয়েস মোড ও Gemini কী", "Downloads": "ডাউনলোড",
 "Pick Cloud or Offline and paste your free Gemini key. All the details are on the page Gemini API and Translate.": "ক্লাউড বা অফলাইন বেছে নিন এবং বিনামূল্যের Gemini কী পেস্ট করুন। সব বিস্তারিত জেমিনি এপিআই ও অনুবাদ পেজে আছে।",
 "The voice models and the offline translation pack download in the background. Details are on the pages Voice models and Gemini API and Translate.": "ভয়েস মডেল ও অফলাইন অনুবাদ প্যাক পেছনে ডাউনলোড হয়। বিস্তারিত ভয়েস মডেল এবং জেমিনি এপিআই ও অনুবাদ পেজে আছে।",
 "Bangla voice model (about 1.5 GB)": "বাংলা ভয়েস মডেল (প্রায় ১.৫ জিবি)", "English voice model (about 0.5 GB)": "ইংরেজি ভয়েস মডেল (প্রায় ০.৫ জিবি)", "English (about 0.5 GB)": "ইংরেজি (প্রায় ০.৫ জিবি)",
 "Download the offline translation pack (about 2.5 GB)": "অফলাইন অনুবাদ প্যাক ডাউনলোড (প্রায় ২.৫ জিবি)",
 "Select text anywhere: a Translate button appears above the side tab of the screen. Click it.": "যেকোনো জায়গায় টেক্সট সিলেক্ট করুন: স্ক্রিনের পাশের ট্যাবের কাছে একটি অনুবাদ বাটন আসবে। সেটিতে ক্লিক করুন।",
 "Type the consonant first, then the kar, just as Unicode stores it. Switch between English, Unicode and Banglish from the toolbar's Language button.": "আগে ব্যঞ্জন, তারপর কার, ঠিক ইউনিকোডে যেভাবে লেখা হয়। ইংরেজি, ইউনিকোড ও বাংলিশ টুলবারের ভাষা বাটন থেকে বদলান।",
 "How Bangla typing works.": "বাংলা টাইপিং যেভাবে কাজ করে।", "To translate typed text: select it, then click the Translate button that appears above the side tab.": "লেখা অনুবাদ করতে: সিলেক্ট করুন, তারপর পাশের ট্যাবের কাছে আসা অনুবাদ বাটনে ক্লিক করুন।",
 "Hotkeys and Typing": "হটকি ও টাইপিং", "Gemini API and Translate": "জেমিনি এপিআই ও অনুবাদ", "Voice commands": "ভয়েস কমান্ড", "Voice commands: every press is a command / back to typing": "ভয়েস কমান্ড: প্রতিবার কমান্ড / আবার টাইপিং",
 "Control the computer with your voice.": "নিজের কণ্ঠে কম্পিউটার চালান।",
 "Say what you want done: open or close an app, minimise or snap a window, screen off, lock, volume. Works in Bangla and English, offline, and uses no extra memory.": "যা করাতে চান বলুন: অ্যাপ খোলা বা বন্ধ, উইন্ডো মিনিমাইজ বা পাশে সাজানো, স্ক্রিন বন্ধ, লক, ভলিউম। বাংলা ও ইংরেজি দুটোতেই চলে, অফলাইনে, বাড়তি মেমরি লাগে না।",
 "Turn voice commands on": "ভয়েস কমান্ড চালু করুন", "Hold the push-to-talk key and say your name first, for example: কণ্ঠ, এক্সেল খোলো.": "পুশ-টু-টক কী চেপে আগে নিজের নাম বলুন, যেমন: কণ্ঠ, এক্সেল খোলো।",
 "Every voice press is a command (no name needed)": "প্রতিবার বলাই কমান্ড (নাম লাগবে না)", "Your name for it (you can write several, separated by commas)": "এর জন্য আপনার নাম (কমা দিয়ে একাধিক লেখা যায়)",
 "What you can say": "যা বলতে পারেন", "My own apps": "আমার নিজের অ্যাপ", "Add any program, file or web address under a name you say (Bangla or English).": "যেকোনো প্রোগ্রাম, ফাইল বা ওয়েব ঠিকানা আপনার বলা নামে যোগ করুন (বাংলা বা ইংরেজি)।",
 "Edit my apps list": "আমার অ্যাপের তালিকা সম্পাদনা", "Closing asks the app politely, so it can still ask you to save your work. Shut down and restart always ask you first and wait 10 seconds, so you can say no.": "বন্ধ করার সময় অ্যাপকে ভদ্রভাবে অনুরোধ করা হয়, তাই সে সেভ করতে বলতে পারে। পিসি বন্ধ ও রিস্টার্ট আগে আপনার অনুমতি নেয় এবং ১০ সেকেন্ড অপেক্ষা করে, তাই না বলে থামাতে পারবেন।",
 "Off until you switch it on. Then hold the push-to-talk key and say your name first, for example: কণ্ঠ, এক্সেল খোলো.": "যতক্ষণ চালু না করছেন ততক্ষণ বন্ধ। চালু করলে পুশ-টু-টক কী চেপে আগে নিজের নাম বলুন, যেমন: কণ্ঠ, এক্সেল খোলো।",
 "Not understood:": "বোঝা যায়নি:", "Change the language and translate again": "ভাষা বদলে আবার অনুবাদ করুন", "Turn on voice commands in Settings first": "আগে সেটিংসে ভয়েস কমান্ড চালু করুন", "Power (asks first: say yes or no)": "পিসি চালানো (আগে জিজ্ঞেস করে: হ্যাঁ বা না বলুন)",
 "Voice typing is paused while this is on.": "এটি চালু থাকলে ভয়েস টাইপিং বন্ধ থাকে।", "Quick switch:": "দ্রুত বদলাতে:", "Command not understood": "কমান্ড বোঝা যায়নি", "Command mode ON: what you say is a command": "কমান্ড মোড চালু: যা বলবেন তা কমান্ড", "Command mode OFF: voice types text again": "কমান্ড মোড বন্ধ: ভয়েস আবার টাইপ করবে",
 "Voice commands need Windows": "ভয়েস কমান্ডের জন্য Windows লাগবে", "Could not do that": "করা গেল না",

 "A new version is ready": "নতুন সংস্করণ প্রস্তুত", "You have": "আপনার আছে", "Bug fixes and improvements.": "বাগ ফিক্স ও উন্নতি।", "Update available": "আপডেট পাওয়া গেছে",
 "is available": "পাওয়া গেছে", "You have version": "আপনার সংস্করণ", "What's new": "নতুন কী আছে", "Not now": "এখন না", "Continuing in": "চালু হবে", "A new version is available": "নতুন সংস্করণ পাওয়া গেছে",
 "Bayannor Kontho will close and start again by itself after the update.": "আপডেটের পর Bayannor Kontho নিজে বন্ধ হয়ে আবার চালু হবে।", "Installing. Bayannor Kontho will restart in a moment.": "ইনস্টল হচ্ছে। Bayannor Kontho একটু পরে আবার চালু হবে।",
 "Update failed:": "আপডেট ব্যর্থ:", "Try again": "আবার চেষ্টা", "Cancel": "বাতিল", "Downloading…": "ডাউনলোড হচ্ছে…", "Find us online": "অনলাইনে আমাদের খুঁজুন", "About Possify": "পসিফাই সম্পর্কে",
 "PREFERENCES": "পছন্দ", "VOICE AND TYPING": "ভয়েস ও টাইপিং", "APP": "অ্যাপ", "Free": "ফ্রি", "Unicode and Banglish": "ইউনিকোড ও বাংলিশ", "Portfolio": "পোর্টফোলিও", "Website": "ওয়েবসাইট",
 "Ready in the tray every time you turn the PC on.": "পিসি চালু করলেই ট্রেতে প্রস্তুত থাকবে।", "Voice typing adds full stops, commas and capitals for you.": "ভয়েস টাইপিং নিজে দাড়ি, কমা ও বড় হাতের অক্ষর দেবে।",
 "Also plays the chime when an update arrives.": "আপডেট এলে একই সাউন্ডে জানাবে।", "The loading card with the logo when Bayannor Kontho opens.": "Bayannor Kontho খুললে লোগোসহ লোডিং কার্ড।", "Keeps your screen clear while you work.": "কাজের সময় স্ক্রিন পরিষ্কার রাখে।",
 "A pop-up with a sound appears the moment a new version is out.": "নতুন সংস্করণ এলেই সাউন্ডসহ পপ-আপ আসবে।", "Update failed. Try again from Settings, Updates.": "আপডেট হয়নি। সেটিংস > আপডেট থেকে আবার চেষ্টা করুন।",
})

BN.update({"Study pad": "স্টাডি প্যাড", "Study pad: translate by typing or pasting": "স্টাডি প্যাড: লিখে বা পেস্ট করে অনুবাদ", "Copy": "কপি", "Copied": "কপি হয়েছে", "Replace text": "লেখাটা বদলান", "Copy translation": "অনুবাদ কপি",
 "Clear": "মুছুন", "Paste": "পেস্ট", "Swap languages": "ভাষা অদলবদল", "Type or paste here…": "এখানে লিখুন বা পেস্ট করুন…", "The translation appears here.": "অনুবাদ এখানে আসবে।", "Auto-detect": "অটো",
 "Online": "অনলাইন", "Offline": "অফলাইন", "Gemini AI": "জেমিনি AI", "Selected text": "সিলেক্ট করা লেখা", "Select text anywhere and press the translate hotkey.": "যেকোনো জায়গায় লেখা সিলেক্ট করে ট্রান্সলেট হটকি চাপুন।",
 "When I translate selected text": "সিলেক্ট করা লেখা অনুবাদের সময়", "Automatic: replace in text boxes, show a card on web pages": "অটো: টেক্সট বক্সে বদলে দেবে, ওয়েবপেজে কার্ড দেখাবে",
 "Always show a card above the text": "সবসময় লেখার ওপরে কার্ড দেখান", "Always replace the selected text": "সবসময় সিলেক্ট করা লেখা বদলে দিন", "Open the Study pad": "স্টাডি প্যাড খুলুন"})

BN.update({"Translator": "ট্রান্সলেটর", "Translator pad": "ট্রান্সলেটর প্যাড", "Open the Translator pad": "ট্রান্সলেটর প্যাড খুলুন", "Translate": "অনুবাদ", "Minimize": "ছোট করুন",
 "Show a small Translate button when I right-click": "রাইট-ক্লিকে ছোট ট্রান্সলেট বাটন দেখান", "Select some text, right-click, then click Translate.": "লেখা সিলেক্ট করে রাইট-ক্লিক করুন, তারপর Translate চাপুন।"})

BN.update({
 "How to use Bayannor Kontho": "Bayannor Kontho ব্যবহারবিধি",
 "Earlier translations (click one to read it)": "আগের অনুবাদ (পড়তে ক্লিক করুন)",
 "Nothing yet. Your translations of selected text are saved here.": "এখনও কিছু নেই। সিলেক্ট করা লেখার অনুবাদ এখানে জমা থাকে।",
 "Copied": "কপি হয়েছে", "Replace text": "লেখা বদলান", "History": "ইতিহাস",
 "Toolbar width": "টুলবারের প্রস্থ", "Toolbar height": "টুলবারের উচ্চতা",
 "When I select text and let go of the mouse": "লেখা সিলেক্ট করে মাউস ছাড়লে",
 "Translation card width": "অনুবাদ কার্ডের প্রস্থ", "Translation card height": "অনুবাদ কার্ডের উচ্চতা", "Automatic": "অটো",
 "Download models automatically": "মডেল নিজে নিজে নামান",
 "Download the offline pack now (about 2.5 GB, non-commercial licence)": "অফলাইন প্যাক এখনই নামান (প্রায় ২.৫ জিবি, অবাণিজ্যিক লাইসেন্স)",
 "Offline translation pack installed. It works without internet.": "অফলাইন অনুবাদ প্যাক বসানো আছে। ইন্টারনেট ছাড়াই চলে।",
 "Offline translation pack not installed yet.": "অফলাইন অনুবাদ প্যাক এখনও বসানো হয়নি।",
})

BN.update({"Show the full key list": "সব কী-এর তালিকা দেখান", "Hide the full key list": "কী-এর তালিকা লুকান",
 "Choose how you type Bangla. Everything below follows your choice.": "কীভাবে বাংলা লিখবেন বাছুন। নিচের সবকিছু আপনার পছন্দ অনুযায়ী বদলায়।"})
BN.update({"Close": "বন্ধ করুন", "App language": "অ্যাপের ভাষা"})
BN.update({"Show only icons (or drag an end of the bar)": "শুধু আইকন দেখান (বা বারের এক মাথা টেনে ছোট করুন)", "Show the words": "লেখাগুলো দেখান", "Roll up to the top edge": "ওপরের কিনারায় গুটিয়ে নিন",
 "Show only icons on the toolbar": "টুলবারে শুধু আইকন দেখান", "Hides the words. You can also drag the left or right end of the toolbar.": "লেখাগুলো লুকিয়ে রাখে। টুলবারের বাম বা ডান মাথা টেনেও ছোট করা যায়।",
 "Drag it from anywhere to move it. Drag its left or right end inwards to shrink it to icons only. Right-click it for more options.": "যেকোনো জায়গা ধরে টেনে সরান। বাম বা ডান মাথা ভেতরের দিকে টানলে ছোট হয়ে শুধু আইকন থাকবে। আরও অপশনের জন্য রাইট-ক্লিক করুন।"})

BN.update({"Reph key after the consonant (Bijoy style)": "রেফ কী ব্যঞ্জনের পরে (বিজয় স্টাইল)",
 "ON: type the consonant first, then Shift+A, and র্ is placed in front of it (ম then Shift+A = র্ম). OFF: Shift+A types র্ right at the cursor.": "চালু: আগে ব্যঞ্জন, তারপর Shift+A চাপুন, র্ ব্যঞ্জনের আগে বসবে (ম তারপর Shift+A = র্ম)। বন্ধ: Shift+A কার্সরের জায়গাতেই র্ লেখে।"})

BN.update({"Can't type Bangla into this window": "এই উইন্ডোতে বাংলা টাইপ করা যাচ্ছে না",
 "it runs as administrator. Use a normal window, or start Bayannor Kontho as administrator.": "এটি অ্যাডমিন হিসেবে চলছে। সাধারণ উইন্ডো ব্যবহার করুন, বা বায়ান্নর কণ্ঠ অ্যাডমিন হিসেবে চালু করুন।",
 "Windows refused the typing here": "এখানে টাইপ করতে উইন্ডোজ বাধা দিল",
 "Click inside the text first, then type again. If it keeps happening, restart Bayannor Kontho.": "আগে লেখার জায়গায় ক্লিক করুন, তারপর আবার টাইপ করুন। বারবার হলে বায়ান্নর কণ্ঠ বন্ধ করে আবার চালু করুন।"})
