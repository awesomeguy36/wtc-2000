// WTC Rebuild room server: serves the browser version and relays up to 8 players per room. No accounts, nothing stored, no outside connections.
// node server.mjs [--lan] [--port 8123] [--open] [--quiet]     default: this computer only
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url"; import { randomInt } from "node:crypto"; import { exec } from "node:child_process"; import { WebSocketServer } from "ws";
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i < 0 ? d : process.argv[i + 1]; }, has = n => process.argv.includes("--" + n);
const HERE = path.dirname(fileURLToPath(import.meta.url)), PUB = path.join(HERE, "public"), MUSIC = path.resolve(arg("music", fs.existsSync(path.join(HERE, "..", "Music")) ? path.join(HERE, "..", "Music") : path.join(HERE, "Music")));
const PORT = +arg("port", 8123), LAN = has("lan"), MAX = 8, HZ = 15, V = 1;
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".wav": "audio/wav", ".ogg": "audio/ogg", ".flac": "audio/flac", ".css": "text/css", ".txt": "text/plain; charset=utf-8", ".bin": "application/octet-stream" };
const AUDIO = [".mp3", ".m4a", ".wav", ".ogg", ".flac"], local = q => /^(::1|::ffff:127\.|127\.)/.test(q.socket.remoteAddress || "");
const songs = (d = "") => { try { return fs.readdirSync(path.join(MUSIC, d)).filter(f => AUDIO.includes(path.extname(f).toLowerCase())).sort(); } catch { return []; } };
function send(q, r, root, rel) {
  const f = path.join(root, rel); if (!f.startsWith(root + path.sep)) { r.writeHead(403); return r.end(); }
  fs.stat(f, (e, s) => {
    if (e || !s.isFile()) { r.writeHead(404); return r.end("Not found"); }
    const h = { "Content-Type": MIME[path.extname(f).toLowerCase()] || "application/octet-stream", "Accept-Ranges": "bytes", "Cache-Control": "no-cache", "Last-Modified": s.mtime.toUTCString(), "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer" };
    if (q.headers["if-modified-since"] === h["Last-Modified"]) { r.writeHead(304, h); return r.end(); }
    const m = /^bytes=(\d*)-(\d*)$/.exec(q.headers.range || ""); let a = 0, b = s.size - 1, c = 200;
    if (m && (m[1] || m[2])) { a = m[1] ? +m[1] : Math.max(0, s.size - +m[2]); b = m[1] && m[2] ? Math.min(+m[2], b) : b; if (a > b) { r.writeHead(416, { "Content-Range": `bytes */${s.size}` }); return r.end(); } c = 206; h["Content-Range"] = `bytes ${a}-${b}/${s.size}`; }
    h["Content-Length"] = s.size ? b - a + 1 : 0; r.writeHead(c, h); if (q.method === "HEAD" || !s.size) return r.end(); const st = fs.createReadStream(f, { start: a, end: b }); st.on("error", () => r.destroy()); r.on("close", () => st.destroy()); st.pipe(r);
  });
}
// Only our own names: a web page cannot reach this server by pointing its own address here (DNS rebinding). Other names: --host name
const ownHost = h => { let n; try { n = new URL("http://" + h).hostname.replace(/^\[|\]$/g, ""); } catch { return false; } return ["localhost", "127.0.0.1", "::1", arg("host", "")].includes(n) || (LAN && Object.values(os.networkInterfaces()).flat().some(i => i.address === n)); };
const srv = http.createServer((q, r) => {
  if (!ownHost(q.headers.host)) { r.writeHead(403); return r.end(); }
  if (q.method !== "GET" && q.method !== "HEAD") { r.writeHead(405); return r.end(); }
  let p; try { p = decodeURIComponent(new URL(q.url, "http://x").pathname); } catch { r.writeHead(400); return r.end(); }
  if (p.includes("\0")) { r.writeHead(400); return r.end(); }
  if (p === "/api/info") { r.writeHead(200, { "Content-Type": "application/json" }); return r.end(JSON.stringify({ v: V, max: MAX, lan: LAN, addresses: LAN ? lanUrls() : [], songs: local(q) ? songs() : [], xmas: local(q) ? songs("Christmas") : [], roof: local(q) ? songs("Rooftop") : [] })); }
  if (p.startsWith("/music/")) { if (!local(q)) { r.writeHead(403); return r.end("Each player uses their own copy of the music."); } const n = p.slice(7), x = /^(Christmas|Rooftop)\//.exec(n)?.[1]; return (x ? songs(x).includes(n.slice(x.length + 1)) : songs().includes(n)) ? send(q, r, MUSIC, n) : (r.writeHead(404), r.end()); }
  send(q, r, PUB, p === "/" ? "index.html" : p.slice(1));
});
const lanUrls = () => Object.values(os.networkInterfaces()).flat().filter(i => i.family === "IPv4" && !i.internal).map(i => `http://${i.address}:${PORT}`);
// ---- rooms
const rooms = new Map(), ABC = "ABCDEFGHJKLMNPQRSTUVWXYZ", AV = ["Business_Male_01", "Business_Male_02", "Business_Male_03", "Business_Male_05", "Business_Female_01", "Business_Female_02", "Business_Female_03", "Business_Female_04"];
const clean = (s, n) => (typeof s === "string" ? s : "").replace(/[^\p{L}\p{N}\p{P}\p{Zs}\p{Emoji_Presentation}]/gu, "").replace(/[<>]/g, "").trim().slice(0, n), num = (v, m) => typeof v === "number" && Number.isFinite(v) ? Math.max(-m, Math.min(m, v)) : null, r3 = v => Math.round(v * 1000) / 1000;
const hour = v => typeof v === "number" && v >= 0 && v <= 24 ? r3(v) : null;
const season = d => ({ theme: d.theme === 0 ? 0 : 1, snow: d.theme !== 0 });
const pub = c => ({ id: c.id, name: c.name, avatar: c.avatar, p: c.p }), tell = (c, o) => { if (c.ws.readyState === 1 && c.ws.bufferedAmount < 1 << 18) c.ws.send(JSON.stringify(o)); }, all = (room, o, but) => { const s = JSON.stringify(o); for (const c of room.players.values()) if (c !== but && c.ws.readyState === 1) c.ws.send(s); };
function leave(c) { const m = c.room; if (!m) return; c.room = null; m.players.delete(c.id); all(m, { t: "exit", id: c.id }); if (!m.players.size) rooms.delete(m.code); }
function enter(c, m, d) {
  leave(c); let id = 1; while (m.players.has(id)) id++; c.id = id; c.name = clean(d.name, 16) || "Visitor " + id; { const used = [...m.players.values()].map(x => x.name.toLowerCase()), base = c.name; for (let k = 2; used.includes(c.name.toLowerCase()); k++) c.name = base.slice(0, 13) + " " + k; } c.avatar = AV.includes(d.avatar) ? d.avatar : AV[(id - 1) % 8]; c.p = null; c.room = m; m.players.set(id, c);
  tell(c, { t: "joined", room: m.code, id, time: Date.now(), max: MAX, tod: m.tod, theme: m.theme, snow: m.snow, players: [...m.players.values()].filter(x => x !== c).map(pub) }); all(m, { t: "enter", player: pub(c) }, c);
}
const wss = new WebSocketServer({ server: srv, path: "/ws", maxPayload: 2048, verifyClient: ({ req }) => { const h = req.headers.host, o = req.headers.origin; if (!ownHost(h)) return false; if (!o) return true; try { const x = new URL(o), y = new URL("http://" + h); return x.hostname === y.hostname && (!x.port || x.port === y.port); /* the Windows game leaves the port out */ } catch { return false; } } });
// Limits per address, so that one computer cannot fill the server or try out all room codes
const from = new Map(), who = q => { const ip = q.socket.remoteAddress || ""; if (!from.has(ip)) from.set(ip, { open: 0, bad: 0, at: Date.now() }); return from.get(ip); };
setInterval(() => { for (const [k, v] of from) { if (Date.now() - v.at > 6e4) { v.bad = 0; v.at = Date.now(); } if (!v.open && !v.bad) from.delete(k); } }, 5000).unref();
wss.on("connection", (ws, req) => {
  const ip = who(req); if (ip.open >= 16) return ws.close(1013, "busy"); ip.open++; ws.on("close", () => ip.open--);
  if (wss.clients.size > 128) return ws.close(1013, "busy");
  const c = { ws, room: null, budget: 60, last: Date.now(), alive: true }; ws.on("pong", () => c.alive = true); ws.c = c; tell(c, { t: "hello", v: V, max: MAX });
  ws.on("message", (raw, bin) => { try { take(raw, bin); } catch (e) { console.error("dropped a message:", e.message); ws.terminate(); } });
  const take = (raw, bin) => {
    const now = Date.now(); c.alive = true; c.budget = Math.min(60, c.budget + (now - c.last) * .04); c.last = now; if (--c.budget < 0) { if (c.budget < -200) ws.terminate(); return; }
    let d; try { d = bin ? null : JSON.parse(raw); } catch { return; } if (!d || typeof d !== "object") return;
    if (d.t === "create") { if (rooms.size >= 32) return tell(c, { t: "error", code: "busy", msg: "This server has no space for another room." }); let code; do code = Array.from({ length: 4 }, () => ABC[randomInt(ABC.length)]).join(""); while (rooms.has(code)); const m = { code, players: new Map(), tod: hour(d.tod) ?? 11, ...season(d) }; leave(c); rooms.set(code, m); enter(c, m, d); }
    else if (d.t === "join") { if (ip.bad >= 30) return tell(c, { t: "error", code: "wait", msg: "Too many wrong codes. Wait a minute and try again." }); const m = rooms.get(clean(d.room, 8).toUpperCase()); if (!m) ip.bad++; if (!m) return tell(c, { t: "error", code: "none", msg: "There is no room with that code." }); if (m === c.room) return; if (m.players.size >= MAX) return tell(c, { t: "error", code: "full", msg: "That room already has 8 players." }); enter(c, m, d); }
    else if (d.t === "leave") { leave(c); tell(c, { t: "left" }); }
    else if (!c.room) return;
    else if (d.t === "s" && Array.isArray(d.p) && d.p.length >= 6) { const q = [num(d.p[0], 3000), num(d.p[1], 3000), num(d.p[2], 1500), num(d.p[3], 1e4), num(d.p[4], 60), num(d.p[5], 9)]; if (q.every(v => v !== null)) { c.p = q.map(r3); c.dirty = true; } }
    else if (d.t === "tod") { const v = hour(d.v); if (v !== null) { c.room.tod = v; all(c.room, { t: "tod", id: c.id, v }, c); } }                 // everyone in a room shares the hour
    else if (d.t === "season") { Object.assign(c.room, season(d)); all(c.room, { t: "season", id: c.id, theme: c.room.theme, snow: c.room.snow }, c); }   // and the same theme and weather
    else if (d.t === "avatar" && AV.includes(d.avatar)) { c.avatar = d.avatar; all(c.room, { t: "avatar", id: c.id, avatar: c.avatar }); }
    else if (d.t === "chat") { const x = clean(d.text, 140); if (x && now - (c.chat || 0) > 700) { c.chat = now; all(c.room, { t: "chat", id: c.id, name: c.name, text: x }); } }
  };
  ws.on("close", n => { if (has("debug")) console.log(new Date().toISOString(), "closed", n, c.name, "alive", c.alive, "budget", c.budget | 0); leave(c); }); ws.on("error", () => ws.terminate());
});
setInterval(() => { for (const m of rooms.values()) { const s = []; for (const c of m.players.values()) if (c.p && c.dirty) { s.push([c.id, ...c.p]); c.dirty = false; } if (s.length) all(m, { t: "st", time: Date.now(), s }); } }, 1000 / HZ);
setInterval(() => { for (const ws of wss.clients) { if (ws.c && ws.c.alive === false) { if (++ws.c.miss > 2) { ws.terminate(); continue; } } else if (ws.c) ws.c.miss = 0; if (ws.c) ws.c.alive = false; ws.ping(); } }, 15000);
srv.on("error", e => { console.error(e.code === "EADDRINUSE" ? `Port ${PORT} is already in use. The server may already be running: http://localhost:${PORT}` : e.message); if (e.code === "EADDRINUSE" && has("open")) exec(`start http://localhost:${PORT}`); setTimeout(() => process.exit(1), 500); });
srv.listen(PORT, LAN ? "0.0.0.0" : "127.0.0.1", () => { if (!has("quiet")) { console.log(`World Trade Center, about 2000: room server is running.\n\n  On this computer:   http://localhost:${PORT}`); if (LAN) for (const u of lanUrls()) console.log(`  Home network:       ${u}`); console.log(`\nMusic folder: ${MUSIC}\nKeep this window open while you play. Close it to stop.`); } if (has("open")) exec(`start http://localhost:${PORT}`); });
