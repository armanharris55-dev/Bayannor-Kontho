// Bayannor Kontho: tiny server for (1) the anonymous usage count and (2) the "Coming soon" switches.
// Runs free on Cloudflare Workers + one KV namespace named KV. Secret: ADMIN_TOKEN (only you know it).
//   POST /ping   {id, v, ev}   from the app: ev = start | hb | uninstall   (no personal data, id is a random number made on the PC)
//   GET  /flags                the app downloads which features are public
//   POST /flags  {flags:{...}} admin only (Bearer ADMIN_TOKEN): publish / hide features
//   GET  /stats                admin only: installs, running now, last 24 h, uninstalls, versions
const ID = /^[0-9a-f]{32}$/, VER = /^[0-9A-Za-z.\-]{1,20}$/, FID = /^[a-z_]{1,40}$/;
const RUNNING = 7 * 60, DAY = 86400;                         // "running now" = sent something in the last 7 minutes (the app reports every 5)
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
        const b = await body(req, 512);
        if (!ID.test(b.id || "") || !VER.test(b.v || "") || !["start", "hb", "uninstall"].includes(b.ev)) return json({ ok: false }, 400);
        const key = "u:" + b.id, cur = (await env.KV.getWithMetadata(key)).metadata || null;
        if (b.ev === "hb" && cur && !cur.un && cur.v === b.v && now - cur.l < 240) return json({ ok: true });      // too soon, nothing to update
        const m = { f: cur ? cur.f : now, l: now, v: b.v, un: b.ev === "uninstall" ? now : 0 };                   // a later start clears "uninstalled" (reinstall)
        await env.KV.put(key, "1", { metadata: m });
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
        let installs = 0, running = 0, day = 0, gone = 0, cursor; const versions = {};
        do {
          const page = await env.KV.list({ prefix: "u:", cursor, limit: 1000 });
          for (const k of page.keys) {
            const m = k.metadata; if (!m) continue; installs++;
            if (m.un) { gone++; continue; }
            if (now - m.l < RUNNING) running++; if (now - m.l < DAY) day++;
            versions[m.v] = (versions[m.v] || 0) + 1;
          }
          cursor = page.list_complete ? undefined : page.cursor;
        } while (cursor);
        return json({ installs, running, last24h: day, uninstalled: gone, active: installs - gone, versions, at: now });
      }
      return json({ error: "not found" }, 404);
    } catch (e) { return json({ error: "bad request" }, 400); }
  },
};
