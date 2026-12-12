# July36 test checklist (tick each on a real Windows PC)
Before anything: Settings > Microphone > **Test** must show a level above 0.03 (otherwise fix the Windows microphone first).

- [ ] Start: a small splash in the MIDDLE of the screen (not full screen) for a few seconds, then the toolbar appears and stays on top; only ONE July36 in Task Manager.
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
- [ ] Focus an app "Run as administrator": July36 shows the "run as administrator" message instead of failing silently.
- [ ] Settings: change push-to-talk key (click, press e.g. F8) and use it; Start with Windows on/off; toolbar size; reset position.
- [ ] Collapse (chevron) -> small tab; click again expands; position is remembered after restart.
- [ ] Tray icon: Show, Settings, Quit all work.

## New in this version
- [ ] The toolbar is compact; the push-to-talk label (e.g. Ctrl+SPACE) is fully visible.
- [ ] Logo cell shows your logo; hover shows an arrow; click hides the toolbar to a small tab with an arrow; click the arrow brings it back.
- [ ] Settings: left buttons switch pages (General, Hotkeys, Microphone, Voice models, Translation, Unicode typing, About). About shows your logo, links, copyright.
- [ ] Kar typing (Unicode mode, Bijoy order): `d` then `j` -> কি; `c`,`j`,`h` -> কো; `d`,`j`,`g`,`k` -> ক্তি; Backspace right after `d` cancels it. Switch to "Unicode order" in Settings and check ক then `d` -> কি.
- [ ] Plug in a headset: Settings ▸ Microphone ▸ Test (or just dictate) uses the headset; unplug it: back to the Windows default microphone.

## July 36 branding and effects
- [ ] The name is জুলাই 36 / July 36 everywhere: splash, window titles, tray tooltip, Settings, About, installer, desktop shortcut, Start menu. No "Kotha" left.
- [ ] First launch: animated splash (floating letters, pulsing logo, shimmering bar, welcome word changing every second, ~4 s). Later launches: shorter splash. The toolbar fades in afterwards.
- [ ] Touch effects: a soft ripple where you click a toolbar cell, smooth hover colour, pressed colour, popups fade in and rise slightly, the REC dot pulses while recording.
- [ ] About: website, Instagram, Facebook, the red "Order a custom website" button and the developer portfolio button open the right pages. The small "Possify 360" link at the bottom-left of Settings opens the website.
- [ ] Auto-update still offers a newer GitHub release named July36-Windows-Setup-x64.exe (uninstall the old Kotha first; this is a new app id).

## v1.3 design checks
- [ ] First launch shows YOUR illustration (centred, rounded corners, not full screen) with the bar filling and the correct version in the footer strip.
- [ ] Toolbar is a clean white capsule with soft shadow; mic cell shows only the key (e.g. Alt); it widens with a green waveform while recording and shrinks back.
- [ ] Right-click the toolbar: menu opens; choose Auto-hide 4 seconds; stop touching it: after ~4 s it fades to a faint watermark (you can see the window behind it); a single click does nothing; ~6 s later it shrinks to the logo tab; double-click restores it.
- [ ] The right-end arrow collapses the toolbar to the logo tab; clicking the logo tab expands it.
- [ ] Settings: left buttons have line icons, labels are English only; About buttons have icons (globe, Instagram, Facebook, cart, user, shield). No emoji anywhere.
- [ ] Settings > General > Interface language = বাংলা switches the whole interface (toolbar, tray menu, Settings, messages) to Bangla and back.
- [ ] Popups (language list, translate panel, right-click menu) look consistent: rounded, soft shadow, fade in.
