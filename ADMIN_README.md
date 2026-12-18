# Admin (private) — read this once

The admin version is a **separate installer on your own PC**: `Bayannor-Kontho-Admin-Windows-Setup-x64.exe`.
It is NOT built by GitHub and must never be uploaded or sent to anybody. Users cannot find it, and the public app has no admin code path at all.

## 1. Build it (on your PC)
    powershell -ExecutionPolicy Bypass -File .\build_admin.ps1
The first time it asks for a password (only a salted hash is stored, in `bayannor_kontho/_admin_build.py`, which is git-ignored).
The zip you got already contains that file with the password you chose. To change the password: delete `bayannor_kontho/_admin_build.py`, run `build_admin.ps1` again.
It installs next to the public app (own name, own folder, own shortcut) and never updates itself: install each new admin build by hand.

## 2. Use it
Settings -> **Admin** (last item, red ADMIN tag) -> type the password -> Unlock.
- While unlocked, every feature is open on your PC (test mode).
- **Lock again** shows the app exactly as your users see it.
- **Features for everybody**: switch a feature ON = everybody can use it, OFF = users see "Coming soon / Build under construction". Press **Publish to everybody**; users get it within the hour, no new download.
- **Numbers**: downloads (GitHub, updates included), installed ever, running now, active in 24 h, uninstalled, versions in use.

## 3. Turn on the numbers + switches (one time, free)
1. Create a free Cloudflare account, then in a terminal in `admin_server/`:
       npx wrangler kv namespace create KV        (copy the id into wrangler.toml)
       npx wrangler secret put ADMIN_TOKEN        (type a long random text, 32+ characters: this is your admin token)
       npx wrangler deploy                        (prints your address, https://bayannor-kontho-stats.<you>.workers.dev)
2. Put that address into `assets/server.json`  ->  { "api_url": "https://..." }  and publish a new version (so users' apps know where to report).
3. In the admin app: Admin -> Your server -> paste the address and the same ADMIN_TOKEN.
Until step 2 the public app sends nothing at all. After it, the app sends only: a random install number, the app version, and "start / still running / uninstall".
Tell your users in your privacy text. Users can switch it off in Settings, General, App (then nothing is sent, not even when uninstalling).

## Honest limits
- The password only protects the admin screen of your own build. Anything that matters (publishing switches, reading numbers) is protected by the **server's ADMIN_TOKEN**, which is not in the public app.
- A password made from your own name is easy to guess. Use a long one if anybody else can touch your PC.
- "Running now" = reported in the last 7 minutes. Uninstalls are counted only when the user left sharing on and was online.


## Get the admin installer from GitHub (private)

The admin installer can be built on GitHub, so you can download it from any computer. It is kept in a **draft release**: only people who can push to the repository can see a draft, so nobody else can download it. **Never click "Publish release" on it**, because then everybody could.

One-time setup (on the PC that has `bayannor_kontho\_admin_build.py`):

1. In PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("C:\Users\arman\Desktop\bayannor_kontho\bayannor_kontho\_admin_build.py")) | Set-Clipboard`
2. On GitHub: the repository, Settings, Secrets and variables, Actions, New repository secret. Name: `ADMIN_BUILD_B64`. Value: paste. Save.

Each time you want a new admin installer: GitHub, Actions, **Admin build (private)**, Run workflow. After about 10 to 20 minutes open Releases: a draft called "PRIVATE admin build" holds `Bayannor-Kontho-Admin-Windows-Setup-x64.exe`. Download it and delete old drafts.

## Users (v2.14, extended in v2.15)

Admin window, card **Users**: one row per install with Status (active now / offline / uninstalled), a short user code, version (check = newest, warning = not updated yet), country and city, how many times the app was opened and closed, time used, last seen and first seen. Pick a row to see which features that user used (numbers only) and the last opens and closes. The list refreshes itself every 30 seconds. The filter shows only "Active now", "Not updated yet", and so on.

**You must deploy the new `admin_server/worker.js` once** (Cloudflare dashboard, Workers, your worker, Edit code, paste, Deploy). Old apps keep working; they show country, opens and last seen. Feature counts and "closed" come from v2.14 and newer.

What is stored per user: random install number, version, country and city (from the Cloudflare connection; the IP address is not stored), counters, and the last 40 opens/closes. Never stored: text, audio, key presses, files, the Gemini key. Users can switch it off in Settings, General, App.

### New in v2.15
- **Open for**: for everybody who has the app open right now, when this session was opened and how long it has been open (`since 14:05 · 35 min`).
- **Period filter**: choose From and To dates (or the Today / 7 days / 30 days buttons) and tick *Only people who opened the app in this period*. The column **Days in period** counts the days each person opened the app inside it. The user detail then lists their opens and closes inside the period, with how long each session lasted.
- **Location** is still the country and city that Cloudflare derives from the connection (no GPS, the IP address is not stored).
- **Admin IDs**: the owner (the build password, ID left empty) can create extra logins (ID + password) for helpers, remove them, and see the last logins. IDs live only on the PC that has the admin app and only salted hashes are stored. They open the same admin window; only the owner can create or remove IDs.
- **Deploy `admin_server/worker.js` again** (Cloudflare dashboard, Workers, your worker, Edit code, paste, Deploy). Until you do, the new columns stay empty for the days history; opens and exits work as before. Old users appear in a period by their last-seen day.
- Server keeps per user: the last 200 opens/closes, the days active (last 60 days) and when the current session started. Nothing else was added to what the app sends, so your privacy text stays correct as long as it says: app version, country and city, when the app opens and closes, and how often features are used.
