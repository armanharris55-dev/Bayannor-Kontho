// Bayannor Kontho: tiny server for (1) the anonymous usage count and (2) the "Coming soon" switches.
// Runs free on Cloudflare Workers + one KV namespace named KV. Secret: ADMIN_TOKEN (only you know it).
//   POST /ping   {id, v, ev, act}   from the app: ev = start | hb | exit | uninstall; act = how many times each feature was used (numbers only, never text)
//                                   the country / city come from Cloudflare (the IP address itself is never stored)
//   GET  /flags                the app downloads which features are public
//   POST /flags  {flags:{...}} admin only (Bearer ADMIN_TOKEN): publish / hide features
//   GET  /stats                admin only: installs, running now, last 24 h, uninstalls, versions, countries and the list of users
//   GET  /user?id=<32 hex>     admin only: one user in detail (feature counts, last 200 opens and exits)
//   /stats users also carry st (when the current session was opened) and d (the days it was active, last 60) for the admin's date-range filter
const ID = /^[0-9a-f]{32}$/, VER = /^[0-9A-Za-z.\-]{1,20}$/, FID = /^[a-z_]{1,40}$/, ACT = /^[a-z_]{1,20}$/;
const RUNNING = 7 * 60, DAY = 86400, KEEP_EVENTS = 200, KEEP_DAYS = 60;                         // "running now" = sent something in the last 7 minutes (the app reports every 5)
const json = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });

function same(a, b) {                                        // constant-time compare
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0;
}
function isAdmin(req, env) {
  const m = /^Bearer (.+)$/.exec(req.headers.get("authorization") || "");
  return !!(m && env.ADMIN_TOKEN && env.ADMIN_TOKEN.length >= 16 && same(m[1], env.ADMIN_TOKEN));
}
async function body(req, max = 4096) {
  const t = await req.text(); if (t.length > max) throw new Error("big"); return JSON.parse(t);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), now = Math.floor(Date.now() / 1000);
    try {
      if (url.pathname === "/ping" && req.method === "POST") {
        const b = await body(req, 1024);
        if (!ID.test(b.id || "") || !VER.test(b.v || "") || !["start", "hb", "exit", "uninstall"].includes(b.ev)) return json({ ok: false }, 400);
        const key = "u:" + b.id, got = await env.KV.getWithMetadata(key), cur = got.metadata || null, act = b.act && typeof b.act === "object" ? b.act : null;
        if (b.ev === "hb" && cur && !cur.un && cur.o === 1 && cur.v === b.v && now - cur.l < 240 && !act) return json({ ok: true });      // too soon, nothing to update
        let val = { a: {}, e: [] }; try { if (got.value) val = JSON.parse(got.value); } catch (e) {} if (!val.a) val.a = {}; if (!val.e) val.e = [];
        for (const [k, n] of Object.entries(act || {})) if (ACT.test(k) && Number.isInteger(n) && n > 0 && n <= 100000 && (val.a[k] || Object.keys(val.a).length < 24)) val.a[k] = (val.a[k] || 0) + n;
        if (b.ev === "start" || b.ev === "exit") val.e = val.e.concat([[now, b.ev]]).slice(-KEEP_EVENTS);
        const geo = req.cf || {}, open = b.ev === "exit" || b.ev === "uninstall" ? 0 : 1, gap = cur && cur.o === 1 && now - cur.l < 600 ? (now - cur.l) / 60 : 0;
        const today = Math.floor(now / DAY); let days = Array.isArray(cur && cur.d) ? cur.d.filter(x => Number.isInteger(x) && x > today - KEEP_DAYS) : [];      // the days (since 1970) this install was active, last 60: lets the admin ask "who came between date A and date B"
        if (b.ev !== "uninstall" && days[days.length - 1] !== today) days = days.concat([today]).slice(-KEEP_DAYS);
        const m = { f: cur ? cur.f : now, l: now, v: b.v, un: b.ev === "uninstall" ? now : 0, o: open, d: days, st: b.ev === "start" ? now : ((cur && cur.st) || 0),     // st = when the current / last session was opened                                       // a later start clears "uninstalled" (reinstall)
                    c: String(geo.country || (cur && cur.c) || "").slice(0, 2), ci: String(geo.city || (cur && cur.ci) || "").slice(0, 30),
                    s: ((cur && cur.s) || 0) + (b.ev === "start" ? 1 : 0), x: ((cur && cur.x) || 0) + (b.ev === "exit" ? 1 : 0), m: Math.round((((cur && cur.m) || 0) + gap) * 10) / 10 };
        await env.KV.put(key, JSON.stringify(val), { metadata: m });
        return json({ ok: true });
      }
      if (url.pathname === "/flags" && req.method === "GET") {
        const f = JSON.parse((await env.KV.get("flags")) || "{}");
        return json({ flags: f }, 200, { "cache-control": "public, max-age=300" });
      }
      if (url.pathname === "/flags" && req.method === "POST") {
        if (!isAdmin(req, env)) return json({ error: "no" }, 401);
        const b = await body(req), f = {};
        for (const [k, v] of Object.entries(b.flags || {})) { if (FID.test(k) && Object.keys(f).length < 60) f[k] = !!v; }
        await env.KV.put("flags", JSON.stringify(f)); return json({ ok: true, flags: f });
      }
      if (url.pathname === "/stats" && req.method === "GET") {
        if (!isAdmin(req, env)) return json({ error: "no" }, 401);
        let installs = 0, running = 0, day = 0, gone = 0, cursor; const versions = {}, countries = {}, users = [];
        let names = null; try { names = new Intl.DisplayNames(["en"], { type: "region" }); } catch (e) {}
        do {
          const page = await env.KV.list({ prefix: "u:", cursor, limit: 1000 });
          for (const k of page.keys) {
            const m = k.metadata; if (!m) continue; installs++;
            const live = !m.un && m.o === 1 && now - m.l < RUNNING;
            if (users.length < 2000) users.push({ id: k.name.slice(2), v: m.v, c: m.c || "", ci: m.ci || "", f: m.f, l: m.l, s: m.s || 0, x: m.x || 0, m: m.m || 0, un: m.un || 0, on: live ? 1 : 0, st: m.st || 0, d: m.d || [] });
            if (m.un) { gone++; continue; }
            if (live) running++; if (now - m.l < DAY) day++;
            versions[m.v] = (versions[m.v] || 0) + 1;
            const c = m.c || "??"; if (!countries[c]) { let n = c; try { if (names && c !== "??") n = names.of(c) || c; } catch (e) {} countries[c] = { n: 0, name: n }; } countries[c].n++;
          }
          cursor = page.list_complete ? undefined : page.cursor;
        } while (cursor);
        users.sort((a, b) => (b.on - a.on) || (b.l - a.l));
        return json({ installs, running, last24h: day, uninstalled: gone, active: installs - gone, versions, countries, users, at: now });
      }
      if (url.pathname === "/user" && req.method === "GET") {
        if (!isAdmin(req, env)) return json({ error: "no" }, 401);
        const id = url.searchParams.get("id") || ""; if (!ID.test(id)) return json({ error: "bad id" }, 400);
        const g = await env.KV.getWithMetadata("u:" + id); if (!g.metadata) return json({ error: "not found" }, 404);
        let val = {}; try { val = JSON.parse(g.value || "{}"); } catch (e) {}
        return json({ id, meta: g.metadata, acts: val.a || {}, events: val.e || [], at: now });
      }
      return json({ error: "not found" }, 404);
    } catch (e) { return json({ error: "bad request" }, 400); }
  },
};
