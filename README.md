# Bayannor Kontho — offline voice typing + Unicode Bangla keyboard (Windows)

Pick **Unicode (বাংলা)** or **English** once. Then speak (hold **Alt**) or type; the text appears at the cursor in any app.
A **Translate** button next to the language cell translates your voice, or any text you select.

## Run / build (Windows 10/11, x64)
1. Double-click **RUN_ME.bat** — installs Python 3.11 + Inno Setup if missing, builds everything and creates
   `installer\Bayannor-Kontho-Windows-Setup-x64.exe` (about 10-20 minutes the first time). The full log is `build_log.txt`.
2. Quick test without building an installer: after RUN_ME.bat has created `.venv`, double-click **run_app.bat**.
3. Optional (works offline from first launch): `.venv\Scripts\python.exe fetch_models.py` before building; the models in `.\models` are copied into the installer.
   Otherwise the Bangla model (~1.5 GB) downloads on first launch, with progress on the splash screen.
4. `assets\background.jpg` is the splash background: replace it with your own picture (same file name).

## Lean build (v22)
* No embedded Chromium any more (PyQt6-WebEngine removed: about 100 MB and a GPU process). The "how to get the Gemini key" video opens in the normal browser.
* Speech runs on the **CPU** by default (the graphics card is used only if you pick "GPU (CUDA)" in Settings), with at most 4 threads.
* The speech model is **released from RAM after 8 idle minutes** (`model_idle_min` in config.json, 0 = keep loaded) and reloads on the next use.
* The toolbar shadow is drawn once and reused; recording animation runs at 15 fps.
* Toolbar is square. The X on the bar hides it. A small tab on the **right screen edge** is always there: logo + arrow first, after 4 s only the arrow. Click the arrow = the toolbar opens; the SAME spot now shows an X, click it = the toolbar hides (no mouse travel). Drag the tab up/down to move it.
* The offline translation model is no longer loaded at start-up: it loads on first use (or when the Translate popup opens) and, like the speech model, is released after 10 idle minutes.
* `build_all.ps1` prints the biggest files left, so the size can be checked after every build.

## Installer size
* `RUN_ME.bat` builds a **lean** installer: the heavy `av` (28 MB) and `onnxruntime` (16 MB) packages are left out (a stub + a small silence-trimmer replace them), unused Qt files are deleted. Expected size: roughly **40-50 MB** (measured floor for Python + Qt + CTranslate2 + NumPy is ~40 MB, so a single <20 MB installer is not possible with this stack).
* **Tiny file for clients (a few MB):** upload `installer\Bayannor-Kontho-Windows-Setup-x64.exe` somewhere with a direct link (GitHub Release), then run
  `.\make_stub.ps1 -Url "<direct link>"` -> `installer\Bayannor-Kontho-Web-Setup.exe`. It downloads the full installer, verifies its SHA-256, and runs it.

## First start (no waiting)
Bayannor Kontho opens in a couple of seconds with a small centred splash. The voice model (Bangla ~1.5 GB) **downloads in the background**; progress shows in the mic cell (`↓ 42%`) and in Settings ▸ Speech models.
Until it finishes you can already **type Unicode Bangla** and **translate selected text**; voice starts working the moment the download completes. In Settings you choose which models to download.

## Cloud / Offline mode
The toolbar has a **Mode** button (click = switch; also Settings > Gemini AI > Mode).
* **Cloud**: voice typing and translation use the **Gemini API** (needs the free key). Gemini decides the punctuation from what is said: a question ends with `?` (not `।`), a statement with `।`, and commas where a reader pauses. If Gemini is unreachable the offline engines take over when they are installed.
* **Offline**: everything runs on this computer, the internet is never used, so it is as fast as possible.
* Old settings files: a saved Gemini key means Cloud, otherwise Offline.

## Updates at start-up
Every start Bayannor Kontho asks GitHub for a newer release while the start-up screen is showing. If there is one, it is downloaded right there (progress on the splash), verified (size, SHA-256, MZ header) and installed silently; the app restarts by itself. **Esc** on the splash skips it (you are asked later). No internet or any error: the app just starts. Turn off in Settings > General > Updates. While running, it re-checks every 6 hours.

## Name, logo, About links
* Display name: **Bayannor Kontho**. Technical name: `BayannorKontho` (exe; the data folder `%APPDATA%\Bayannor Kontho` keeps its old name so nobody re-downloads the models; `Bayannor-Kontho-Windows-Setup-x64.exe`). To rename again: `bayannor_kontho/__init__.py` (APP_NAME / BRAND) + the installer scripts.
* Logo: `assets\logo.png` (green badge, red disc, "36", paint drips; made by `python tools\make_logo.py`). Replace it with your own artwork any time.
* About page content and links (website, Instagram, Facebook, custom website order, developer portfolio) live in `assets\about.json`.
* Auto-update: push a git tag such as `v1.1`; GitHub Actions builds and attaches `Bayannor-Kontho-Windows-Setup-x64.exe` to the release; the app offers the update.

## Branding (your logo, About page)
* **Logo:** put your logo at `assets\logo.png` (square, transparent PNG, at least 256x256) BEFORE building. It is shown in the toolbar (hover = arrow to hide the toolbar), in Settings, in About, as the tray icon and as the app icon. Without it a default mark is used.
* **About page:** edit `assets\about.json` (company text, your bio, portfolio / website / email, policy links, copyright). Empty fields are hidden.

## Using it
| Action | How |
|---|---|
| Voice | Hold **Alt**, speak, release. Text is pasted at the cursor (clipboard is restored). Alt+Tab etc. still work (they cancel the recording). **Esc** while recording cancels. |
| Headset | Plug in a headset / Bluetooth headphones: Bayannor Kontho uses its microphone immediately; unplug it and Bayannor Kontho returns to the Windows default (Settings ▸ Microphone). |
| Unicode Bangla typing | Language = Unicode. Keys give Bangla letters (Bangla national layout, BDS 1738). Shift = 2nd layer, **Right Alt** (AltGr) = 3rd/4th layer (independent vowels ই উ ও, ZWNJ/ZWJ…). Ctrl/Alt/Win shortcuts are untouched. |
| English | Language = English: the keyboard hook is off, voice = English. |
| Switch language | Dropdown, or **Ctrl+Shift+L** |
| Translate voice | Translate button → pick From / To → tick *Translate my voice*. |
| Translate typed text | Select the text, press **Ctrl+Shift+T**: the selection is replaced by the translation. |
| Bangla keyboard chart | Settings ▸ *Show the Bangla keyboard chart*: what every key types (normal / Shift / Right Alt). Different from the layout you know? Settings ▸ *Edit key layout file* and change single keys; no rebuild needed. |
| History (clock icon) | Everything you dictated/translated (also in the tray menu). Copy result / original. |
| Move the toolbar | Press and drag it from **anywhere**; a plain click still presses the buttons. |
| Make the toolbar narrower / wider | Put the cursor on the **left or right end** of the bar (the cursor turns into ↔), then drag. Narrow enough and the words hide, leaving **icons only** (hover an icon for its name). Double-click an end, or right-click > *Show only icons*, to switch quickly. |
| Settings (gear) | Hotkeys (click, then press the keys), microphone + **Test** button (shows the level), model size, CPU/GPU, start with Windows, toolbar size, translation pack, permissions status. |

## Translation
* **Online** (used first when the internet works): Google's public web translate endpoint (unofficial, no key). If Google changes or blocks it, offline mode still works.
* **Offline**: NLLB-200 distilled 600M (CTranslate2), ~2.5 GB, downloaded from Settings > Translation. **Licence: CC-BY-NC 4.0 (non-commercial).** Do not ship it inside a commercial product without checking the licence.
* Voice translation uses Whisper to recognise the *From* language, so it must be a language Whisper supports (Odia/Zulu are not).

## Project layout
`main.py` entry · `bayannor_kontho/ui` toolbar, splash, settings · `bayannor_kontho/audio` microphone · `bayannor_kontho/stt` faster-whisper ·
`bayannor_kontho/keyboard` hook, Bangla layout, text injection · `bayannor_kontho/translate` · `bayannor_kontho/settings` config · `assets/`.
Config + log: `%APPDATA%\Bayannor Kontho\config.json`, `log.txt` (models already downloaded by the earlier test build, folder `%APPDATA%\Katha`, are re-used).

## Known limits
* Elevated (Administrator) windows block injected keys: Bayannor Kontho shows a message; run Bayannor Kontho as administrator to type there.
* Unicode injection works in browsers, WhatsApp, Office, VS Code, Notepad. Some old terminals ignore Unicode input; voice uses paste (Ctrl+V), which they accept.
* Kar order: type the consonant first, then the kar, exactly as Unicode stores it (ে + া becomes ো by itself). Unicode typing also works for other languages: Settings, Typing, *Unicode typing language* (they use the Windows keyboard layout).

## Licences (important before selling)
* **PyQt6 is GPL v3 / commercial.** A closed-source commercial product needs a Riverbank commercial licence, or the UI must be moved to PySide6 (LGPL).
* The offline translation pack (NLLB-200) is **non-commercial**. Check the licence of the Bangla speech model too.
