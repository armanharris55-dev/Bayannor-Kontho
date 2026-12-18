# Security and resource audit (v23)

Checked: static scan (bandit, pyflakes), manual read of updater, downloads, config, logging, keyboard hook, installer and CI.

## Fixed
| Finding | Risk | Fix |
|---|---|---|
| `log.txt` stored every dictated / translated sentence in plain text | privacy (passwords, private text) | the log now keeps only length and timing; it rotates at 300 KB |
| Gemini API key stored as readable text in `%APPDATA%\Bayannor Kontho\config.json` | key theft by other software | encrypted with Windows DPAPI (only this Windows user on this PC can open it); falls back to the old way if DPAPI fails |
| Updater accepted a release without a checksum | tampered update | an update without a SHA-256 is refused; the file is hashed again right before it is started |
| `BAYANNOR_UPDATE_TEST` environment variable could point the updater at any address | fake update server | works only when running from source, never in the installed app |
| Downloads did not insist on HTTPS | downgrade | updater and model downloader refuse non-HTTPS addresses |
| Offline translator (~600 MB RAM) loaded at every start | memory | loads on first use, released after 10 idle minutes |
| Speech model used the GPU whenever one existed | GPU load, VRAM, battery | CPU by default; GPU only if chosen in Settings; at most 4 threads |
| Silent 2.5 GB pack download on small disks | disk full | automatic download only when 8 GB or more is free; Settings can still start it |
| Embedded Chromium (WebEngine) | size (~100 MB), GPU process, big attack surface | removed |

## Left as it is (know about it)
* **No code signing**: Windows SmartScreen may warn on first run. A code-signing certificate removes that.
* **Low-level keyboard hook** (needed for the Bangla keyboard): some antivirus tools are suspicious of any keyboard hook. It sends nothing anywhere and writes nothing to disk; it is active only in Unicode mode.
* **History** (`history.json`, last 300 items) is plain text on this PC. The History window (clock icon) has a clear button.
* **Windows clipboard history (Win+V)** may keep pasted text, because dictated text is pasted through the clipboard.
* **Online translate** sends the selected text to Google's public endpoint when "online translation" is on; **Cloud mode** sends audio/text to Google Gemini. Offline mode never uses the internet.
* **Model downloads** come from fixed Hugging Face repositories over HTTPS, checked by size only.
* **GitHub Actions** use version tags (`@v4`); pin them to commit hashes if you want a stricter build chain.


## Voice commands (v2.9.4)
* **Off by default.** Nothing is listened for or acted on until the user switches "Voice commands" on in Settings.
* **No always-listening microphone.** Commands use the same push-to-talk key as typing: the microphone is open only while the key is held.
* **Fixed actions only.** The code (`bayannor_kontho/commands.py`, standard library + ctypes) can open an app from the Start Menu or the user's own `apps.json`, send a normal close request to a window, minimise / maximise / snap a window, turn the screen off, lock, change volume, press media keys, and start Windows' own shutdown / restart / sleep / sign-out. It never runs free text as a command, never uses a shell with spoken words, and never kills a process.
* **Risky actions ask first.** Shut down, restart, sleep and sign out wait for "yes" (12 s). Shut down and restart then wait 10 s and can be stopped by saying "no" (`shutdown /a`).
* **Privacy.** The recognised sentence is never written to the log or the history; when a command is not understood it is shown in the bubble only.
* **Resources.** No extra library, no extra model, no GPU. Idle cost is zero: the module is plain text matching that runs once per spoken sentence.


## Admin build and anonymous usage numbers (v2.9.22)
* **Admin is a separate private installer** (`Bayannor-Kontho-Admin-Windows-Setup-x64.exe`), built only on the owner's PC with `build_admin.ps1`. It is not built by GitHub Actions and not uploaded. The public build excludes `bayannor_kontho/_admin_build.py` (git-ignored, and moved away during a public build), so the public app has no admin switch at all: `admin.IS_ADMIN_BUILD` is False and `admin.unlocked()` can never be True.
* **The password is stored only as a salted PBKDF2-SHA256 hash** (200,000 rounds) in `_admin_build.py`; five wrong tries lock the screen for a minute. It only guards the admin screen of that build. Everything that matters (publishing the "Coming soon" switches, reading the numbers) is protected by the server's `ADMIN_TOKEN` (long random secret on the server, kept encrypted with Windows DPAPI on the admin PC), which is not in the public app.
* **Usage numbers** (`bayannor_kontho/cloud.py`, `admin_server/worker.js`): sends only a random install number, the app version, and start / still-running / uninstall. No text, audio, key presses, names, files or keys. Nothing is sent until `assets/server.json` has a server address. The user can switch it off in Settings, General, App; then even the uninstaller sends nothing. The admin build never reports.
* **"Coming soon" switches** are downloaded as a small list of feature ids with true/false and kept for offline use. They only show or hide screens; they are not a security control.

## Usage details (v2.14)
The app now also reports: when it closes, and how many times each feature was used (names are fixed in cloud.py, ACTS; values are plain counts). The server adds the country and city from the Cloudflare connection and does not keep the IP address. Settings, General, App has the switch to turn all of it off, and the switch text lists exactly what is sent.
