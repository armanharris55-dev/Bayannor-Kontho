# Security and resource audit (v23)

Checked: static scan (bandit, pyflakes), manual read of updater, downloads, config, logging, keyboard hook, installer and CI.

## Fixed
| Finding | Risk | Fix |
|---|---|---|
| `log.txt` stored every dictated / translated sentence in plain text | privacy (passwords, private text) | the log now keeps only length and timing; it rotates at 300 KB |
| Gemini API key stored as readable text in `%APPDATA%\July36\config.json` | key theft by other software | encrypted with Windows DPAPI (only this Windows user on this PC can open it); falls back to the old way if DPAPI fails |
| Updater accepted a release without a checksum | tampered update | an update without a SHA-256 is refused; the file is hashed again right before it is started |
| `JULY36_UPDATE_TEST` environment variable could point the updater at any address | fake update server | works only when running from source, never in the installed app |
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
* **Fixed actions only.** The code (`july36/commands.py`, standard library + ctypes) can open an app from the Start Menu or the user's own `apps.json`, send a normal close request to a window, minimise / maximise / snap a window, turn the screen off, lock, change volume, press media keys, and start Windows' own shutdown / restart / sleep / sign-out. It never runs free text as a command, never uses a shell with spoken words, and never kills a process.
* **Risky actions ask first.** Shut down, restart, sleep and sign out wait for "yes" (12 s). Shut down and restart then wait 10 s and can be stopped by saying "no" (`shutdown /a`).
* **Privacy.** The recognised sentence is never written to the log or the history; when a command is not understood it is shown in the bubble only.
* **Resources.** No extra library, no extra model, no GPU. Idle cost is zero: the module is plain text matching that runs once per spoken sentence.
