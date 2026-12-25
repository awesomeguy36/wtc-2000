// Room connection: the same small JSON messages as the Windows version.
export class Net {
  constructor() { this.players = new Map(); this.offset = 0; this.room = null; this.on = {}; }
  now() { return Date.now() + this.offset; }
  open() { if (this.ws?.readyState === 1) return Promise.resolve(); return new Promise((ok, no) => { const w = this.ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`); w.onopen = ok; w.onerror = () => no(new Error("The room server is not answering.")); w.onclose = () => { const had = this.room; this.room = null; this.players.clear(); if (had) this.again(had); }; w.onmessage = e => this.msg(JSON.parse(e.data)); }); }
  say(o) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(o)); }
  async enter(o, back) { if (!back) this.retry = null; await this.open(); return new Promise((ok, no) => { this.wait = { ok, no }; this.say(o); setTimeout(() => no(new Error("No answer from the room server.")), 6000); }); }
  // after a dropped connection: ask for the same room again, for about half a minute
  async again(room) {
    const k = this.retry = {}; this.on.change?.(); this.on.note?.("Connection lost. Joining the room again...");
    for (let i = 0; i < 15; i++) { await new Promise(r => setTimeout(r, i ? 2000 : 500)); if (this.retry !== k) return; try { await this.enter({ t: "join", room, name: this.me?.().name, avatar: this.me?.().avatar, ...this.me?.() }, true); this.on.note?.(`Back in room ${room}.`); return; } catch (e) { if (/no room/.test(e.message)) break; } }
    if (this.retry === k) this.on.lost?.();
  }
  leave() { this.retry = null; this.say({ t: "leave" }); this.room = null; this.players.clear(); this.on.change?.(); }
  msg(d) {
    const P = this.players;
    if (d.t === "joined") { this.offset = d.time - Date.now(); this.room = d.room; this.id = d.id; P.clear(); for (const p of d.players) P.set(p.id, { ...p, buf: p.p ? [[d.time, ...p.p]] : [] }); if (typeof d.tod === "number") this.on.time?.(d.tod); if (typeof d.theme === "number") this.on.season?.(d.theme, !!d.snow); this.wait?.ok(d); this.on.change?.(); }
    else if (d.t === "error") { this.wait?.no(new Error(d.msg)); } else if (d.t === "enter") { P.set(d.player.id, { ...d.player, buf: [] }); this.on.change?.(); this.on.note?.(`${d.player.name} joined`); }
    else if (d.t === "exit") { const p = P.get(d.id); P.delete(d.id); this.on.change?.(); if (p) this.on.note?.(`${p.name} left`); } else if (d.t === "avatar") { const p = P.get(d.id); if (p) { p.avatar = d.avatar; this.on.change?.(); } }
    else if (d.t === "st") { for (const [id, ...q] of d.s) { const p = P.get(id); if (p) { p.buf.push([d.time, ...q]); if (p.buf.length > 20) p.buf.shift(); } } } else if (d.t === "tod") this.on.time?.(d.v); else if (d.t === "season") this.on.season?.(d.theme, !!d.snow); else if (d.t === "chat") this.on.chat?.(d);
  }
  // position 150 ms in the past, blended between the two updates around it
  sample(p) { const b = p.buf, t = this.now() - 150; if (!b.length) return null; let i = b.length - 1; while (i > 0 && b[i][0] > t) i--; const a = b[i], c = b[i + 1]; if (!c || a[0] > t) { const l = c ? a : b[b.length - 1]; return { p: l.slice(1, 4), yaw: l[4], v: t - l[0] > 400 ? 0 : l[5], mode: l[6] }; } const k = (t - a[0]) / Math.max(1, c[0] - a[0]), m = (x, y) => x + (y - x) * k; return { p: [m(a[1], c[1]), m(a[2], c[2]), m(a[3], c[3])], yaw: a[4] + ((c[4] - a[4] + 540) % 360 - 180) * k, v: m(a[5], c[5]), mode: c[6] }; }
}
