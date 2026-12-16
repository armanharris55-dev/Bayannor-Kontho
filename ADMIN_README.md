# Admin (private) — read this once

The admin version is a **separate installer on your own PC**: `Bayannor-Kontho-Admin-Windows-Setup-x64.exe`.
It is NOT built by GitHub and must never be uploaded or sent to anybody. Users cannot find it, and the public app has no admin code path at all.

## 1. Build it (on your PC)
    powershell -ExecutionPolicy Bypass -File .\build_admin.ps1
The first time it asks for a password (only a salted hash is stored, in `july36/_admin_build.py`, which is git-ignored).
The zip you got already contains that file with the password you chose. To change the password: delete `july36/_admin_build.py`, run `build_admin.ps1` again.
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
