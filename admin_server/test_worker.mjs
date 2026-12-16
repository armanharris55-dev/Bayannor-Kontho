// node admin_server/test_worker.mjs   (a fake KV in memory, no network)
import w from "./worker.js";
class KV { constructor(){ this.m = new Map(); }
  async put(k, v, o = {}) { this.m.set(k, { v, md: o.metadata ?? null }); }
  async get(k) { return this.m.has(k) ? this.m.get(k).v : null; }
  async getWithMetadata(k) { const e = this.m.get(k); return { value: e ? e.v : null, metadata: e ? e.md : null }; }
  async list({ prefix, cursor, limit }) { const all = [...this.m.entries()].filter(([k]) => k.startsWith(prefix)).map(([name, e]) => ({ name, metadata: e.md }));
    const s = cursor ? +cursor : 0, keys = all.slice(s, s + limit), done = s + limit >= all.length; return { keys, list_complete: done, cursor: String(s + limit) }; } }
const env = { KV: new KV(), ADMIN_TOKEN: "t".repeat(32) };
const call = async (path, method = "GET", body, token) => { const r = await w.fetch(new Request("https://x.test" + path, { method, body: body ? JSON.stringify(body) : undefined, headers: token ? { authorization: "Bearer " + token } : {} }), env); return [r.status, await r.json()]; };
const id = n => n.toString(16).padStart(32, "0"); let ok = true; const t = (name, cond) => { console.log((cond ? "PASS " : "FAIL ") + name); ok &&= cond; };
t("ping start", (await call("/ping", "POST", { id: id(1), v: "2.9.22", ev: "start" }))[0] === 200);
t("ping with a bad id is refused", (await call("/ping", "POST", { id: "abc", v: "1", ev: "start" }))[0] === 400);
t("ping with an unknown event is refused", (await call("/ping", "POST", { id: id(2), v: "1", ev: "hack" }))[0] === 400);
await call("/ping", "POST", { id: id(2), v: "2.9.22", ev: "start" }); await call("/ping", "POST", { id: id(3), v: "2.9.21", ev: "start" });
await call("/ping", "POST", { id: id(4), v: "2.9.22", ev: "start" }); await call("/ping", "POST", { id: id(4), v: "2.9.22", ev: "uninstall" });
t("stats without a token is refused", (await call("/stats"))[0] === 401);
t("stats with a wrong token is refused", (await call("/stats", "GET", null, "x".repeat(32)))[0] === 401);
let [s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN);
t("stats numbers: 4 installs, 1 uninstalled, 3 running", s === 200 && st.installs === 4 && st.uninstalled === 1 && st.running === 3 && st.active === 3);
t("versions counted without the uninstalled one", st.versions["2.9.22"] === 2 && st.versions["2.9.21"] === 1);
await call("/ping", "POST", { id: id(4), v: "2.9.22", ev: "start" }); [s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN);
t("a reinstall clears 'uninstalled'", st.uninstalled === 0 && st.running === 4);
const old = env.KV.m.get("u:" + id(3)); old.md.l -= 3600; [s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN);
t("one hour silent = not running now, still active today", st.running === 3 && st.last24h === 4);
t("flags are empty at first and public", JSON.stringify(await call("/flags")) === JSON.stringify([200, { flags: {} }]));
t("publishing flags needs the token", (await call("/flags", "POST", { flags: { voice_commands: true } }))[0] === 401);
[s, st] = await call("/flags", "POST", { flags: { voice_commands: true, history: false, "bad id!": true } }, env.ADMIN_TOKEN);
t("flags published, bad ids dropped", s === 200 && JSON.stringify(st.flags) === JSON.stringify({ voice_commands: true, history: false }));
t("the app now sees the flags", JSON.stringify((await call("/flags"))[1].flags) === JSON.stringify({ voice_commands: true, history: false }));
t("no token configured on the server = nobody is admin", (await w.fetch(new Request("https://x.test/stats", { headers: { authorization: "Bearer anything-at-all-123456" } }), { KV: env.KV })).status === 401);
t("unknown path", (await call("/nope"))[0] === 404);
console.log(ok ? "ALL GOOD" : "SOMETHING FAILED"); process.exit(ok ? 0 : 1);
