# Bayannor Kontho test checklist (tick each on a real Windows PC)
Before anything: Settings > Microphone > **Test** must show a level above 0.03 (otherwise fix the Windows microphone first).

- [ ] Start: a small splash in the MIDDLE of the screen (not full screen) for a few seconds, then the toolbar appears and stays on top; only ONE Bayannor Kontho in Task Manager.
- [ ] First run: the toolbar is usable immediately; the mic cell shows `↓ NN%` while the voice model downloads; Unicode typing and selection-translate work during the download; voice works after it finishes.
- [ ] History (clock icon) lists dictations/translations; Copy result works.
- [ ] Drag the toolbar by pressing on ANY part of it (also the mic or language cell); a short click still works as a button.
- [ ] Language dropdown shows Unicode / English; choosing one updates the cell and the tray tooltip.
- [ ] **Bangla voice** (Unicode): Notepad, hold Alt, say "কেমন আছো", release -> "কেমন আছো।" appears, no broken conjuncts.
- [ ] **English voice**: switch to English, say "hello how are you" -> "Hello how are you." appears.
- [ ] **Bangla typing in Notepad**: Unicode mode, type `jktj` -> ক ত ক ... ; Shift+j = খ; `g` = ্ ; Right Alt + `s` = উ.
- [ ] Settings ▸ *Show the Bangla keyboard chart* matches what the keys really type; the keys you use most give the letters you expect (otherwise tell the developer which ones, or change them in the layout file).
- [ ] **Bangla typing in Chrome/Edge** (address bar and a Google Docs page): same keys give same letters, ligatures render.
- [ ] **WhatsApp Desktop**: Bangla typing and Bangla voice both appear in the message box.
- [ ] Ctrl+C, Ctrl+V, Ctrl+Z, Alt+Tab keep working in Unicode mode; English mode types normal English.
- [ ] Alt+Tab while holding Alt cancels (nothing typed). Esc during recording cancels.
- [ ] Ctrl+Shift+L switches language and shows a small bubble.
- [ ] **Translate voice**: Translate button, From Bangla -> To English, tick *Translate my voice*, say a Bangla sentence -> English text typed.
- [ ] **Translate typed text**: type Bangla in Notepad, select it, Ctrl+Shift+T -> replaced by English; try English -> Bangla too.
- [ ] Unplug the internet: translation still works after installing the offline pack (Settings > Translation).
- [ ] Focus an app "Run as administrator": Bayannor Kontho shows the "run as administrator" message instead of failing silently.
- [ ] Settings: change push-to-talk key (click, press e.g. F8) and use it; Start with Windows on/off; toolbar size; reset position.
- [ ] Collapse (chevron) -> small tab; click again expands; position is remembered after restart.
- [ ] Tray icon: Show, Settings, Quit all work.

## New in this version
- [ ] The toolbar is compact; the push-to-talk label (e.g. Ctrl+SPACE) is fully visible.
- [ ] Logo cell shows your logo; hover shows an arrow; click hides the toolbar to a small tab with an arrow; click the arrow brings it back.
- [ ] Settings: left buttons switch pages (General, Hotkeys, Microphone, Voice models, Translation, Unicode typing, About). About shows your logo, links, copyright.
- [ ] Kar typing (Unicode mode): `j` then `d` -> কি; `j`,`c`,`f` -> কো (one character); `j`,`d`,`g` -> কিগ (the ি stays after ক); Backspace removes one character. Settings, Typing, Unicode typing language: pick Hindi, type in Notepad -> Hindi letters; back to Bangla/English -> normal.
- [ ] Plug in a headset: Settings ▸ Microphone ▸ Test (or just dictate) uses the headset; unplug it: back to the Windows default microphone.

## Bayannor Kontho branding and effects
- [ ] The name is জুলাই 36 / Bayannor Kontho everywhere: splash, window titles, tray tooltip, Settings, About, installer, desktop shortcut, Start menu. No "Kotha" left.
- [ ] First launch: animated splash (floating letters, pulsing logo, shimmering bar, welcome word changing every second, ~4 s). Later launches: shorter splash. The toolbar fades in afterwards.
- [ ] Touch effects: a soft ripple where you click a toolbar cell, smooth hover colour, pressed colour, popups fade in and rise slightly, the REC dot pulses while recording.
- [ ] About: website, Instagram, Facebook, the red "Order a custom website" button and the developer portfolio button open the right pages. The small "Possify 360" link at the bottom-left of Settings opens the website.
- [ ] Auto-update still offers a newer GitHub release named Bayannor-Kontho-Windows-Setup-x64.exe (uninstall the old Kotha first; this is a new app id).

## v2.15 (keyboard, About, Admin)
- [ ] Notepad, Unicode mode: Right Alt + 1 2 3 5 6 0 types ৴ ৵ ৶ ৷ ৸ ৹, Right Alt + Shift + 4 types ৲.
- [ ] Reph: `j m Shift+A` gives কর্ম; `n Shift+S w Shift+A` gives সূর্য; Shift+A at the start of a word still gives র্. Settings, Typing, "Reph key after the consonant" OFF: `j Shift+A` gives কর্ again.
- [ ] Reph in Word, Chrome and WhatsApp: the cluster is replaced correctly (these apps erase one character per Backspace; tell the developer if one of them erases more).
- [ ] About: no orb in the green header, no coloured line on top of the boxes, all boxes square.
- [ ] Admin: sign in with the owner password (ID empty); create an ID; lock; sign in with that ID; it cannot create IDs. Users table shows Open for and Days in period; the period buttons filter the list.
- [ ] Automatic tests: `python tests/test_keyboard.py`, `python tests/test_admin.py`, `node admin_server/test_worker.mjs`.
