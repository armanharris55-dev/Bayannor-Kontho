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
// ---- per-user details: country, opens, exits, minutes, what they used, who is open now ----
const ping = async (n, ev, extra = {}, cf = { country: "BD", city: "Dhaka" }) => { const r = new Request("https://x.test/ping", { method: "POST", body: JSON.stringify({ id: id(n), v: "2.13", ev, ...extra }) }); Object.defineProperty(r, "cf", { value: cf }); return (await w.fetch(r, env)).status; };
t("ping with feature counts", await ping(10, "start", { act: { translate: 3, voice: 2 } }) === 200);
await ping(10, "hb", { act: { translate: 2, "bad name!": 5, big: 999999 } }); await ping(11, "start", {}, { country: "IN", city: "Kolkata" });
[s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN); const u10 = st.users.find(u => u.id === id(10)), u11 = st.users.find(u => u.id === id(11));
t("country and city come from Cloudflare", u10.c === "BD" && u10.ci === "Dhaka" && u11.c === "IN");
t("opens counted, running now flag", u10.s === 1 && u10.x === 0 && u10.on === 1);
t("countries are listed", st.countries.BD && st.countries.BD.n >= 1 && st.countries.IN.n === 1);
await ping(10, "exit"); [s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN);
t("after exit: not running now, exit counted", st.users.find(u => u.id === id(10)).on === 0 && st.users.find(u => u.id === id(10)).x === 1);
let [us, ud] = await call("/user?id=" + id(10), "GET", null, env.ADMIN_TOKEN);
t("user detail: feature counts add up, bad names and huge numbers dropped", us === 200 && ud.acts.translate === 5 && ud.acts.voice === 2 && !("big" in ud.acts) && Object.keys(ud.acts).length === 2);
t("user detail: opens and exits listed", ud.events.length === 2 && ud.events[0][1] === "start" && ud.events[1][1] === "exit");
t("user detail needs the token", (await call("/user?id=" + id(10)))[0] === 401 && (await call("/user?id=zzz", "GET", null, env.ADMIN_TOKEN))[0] === 400);

// ---- v2.15: open-since, active days, 200 events
const DAYS = 86400, nowd = Math.floor(Date.now() / 1000 / DAYS);
await call("/ping", "POST", { id: id(7), v: "2.14", ev: "start" }); [s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN);
let u7 = st.users.find(u => u.id === id(7));
t("a start records when the session was opened (st) and today as an active day", u7.st > 0 && JSON.stringify(u7.d) === JSON.stringify([nowd]));
const e7 = env.KV.m.get("u:" + id(7)); e7.md.d = [nowd - 90, nowd - 3, nowd - 1, "x"]; e7.md.l -= 300; await call("/ping", "POST", { id: id(7), v: "2.14", ev: "hb" });
[s, st] = await call("/stats", "GET", null, env.ADMIN_TOKEN); u7 = st.users.find(u => u.id === id(7));
t("old days (older than 60) and junk are dropped, today is added", JSON.stringify(u7.d) === JSON.stringify([nowd - 3, nowd - 1, nowd]));
for (let i = 0; i < 230; i++) await call("/ping", "POST", { id: id(8), v: "2.14", ev: i % 2 ? "exit" : "start" });
const [, ud8] = await call("/user?id=" + id(8), "GET", null, env.ADMIN_TOKEN);
t("the last 200 opens and exits are kept", ud8.events.length === 200);
t("metadata stays far below the 1024 byte KV limit", JSON.stringify(env.KV.m.get("u:" + id(7)).md).length < 600);
console.log(ok ? "ALL GOOD" : "SOMETHING FAILED"); process.exit(ok ? 0 : 1);
