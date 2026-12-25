// Now and then somebody near you says something. Lines by WTC Helper: invented small talk, computer voices.
export class Voices {
  constructor(people, sound) { this.sound = sound; this.L = []; this.buf = {}; this.t = 4; this.pa = 25; this.who = people.filter(o => o.say).map(o => ({ x: o.x, y: o.z + (o.k === "sit" ? 1.18 : 1.63), z: -o.y, f: o.a.includes("Female") ? "f" : "m", w: o.say, g: o.g, last: -99 })); fetch("snd/voice/voices.json").then(r => r.json()).then(l => this.L = l.map(x => ({ ...x, last: -999 }))).catch(() => { }); }
  pick(w, f, snow) { const T = performance.now() / 1000; let b = null, best = -1e9; for (const l of this.L) { const ok = l.p === w || (snow && ((/^(plaza|lobby)$/.test(w) && l.p === "winter") || (w === "vendor" && l.p === "chestnut"))); if (!ok || (f && l.s !== f)) continue; const s = Math.min(T - l.last, 900) + Math.random() * 300; if (s > best) { best = s; b = l; } } return b; }
  async speak(l, p, near, gain) { l.last = performance.now() / 1000; const C = this.sound.ctx; if (!C) return; try { const b = this.buf[l.f] ??= await C.decodeAudioData(await (await fetch(`snd/voice/${l.f}.wav`)).arrayBuffer()); this.sound.at(b, p, near, near > 5 ? 60 : 22, gain); this.said = (this.said || 0) + 1; this.lastLine = l.f; } catch { } }
  // free(a, b): nothing solid between two points
  step(dt, cam, o, free) {
    const c = cam.position, T = performance.now() / 1000; if (!this.L.length || !this.sound.ctx) return;
    if ((this.pa -= dt) < 0) { if (this.who.some(p => /^(lobby|deck)/.test(p.w) && Math.abs(p.y - c.y) < 7 && Math.hypot(p.x - c.x, p.z - c.z) < 40)) { this.pa = 110 + Math.random() * 110; const l = this.pick("pa"); if (l) this.speak(l, { x: c.x + 3, y: c.y + 5, z: c.z + 2 }, 15, .55); } else this.pa = 6; }
    if (!o.crowd || (this.t -= dt) > 0) return; this.t = .7; const R = this.who.filter(p => T - p.last > 45 && !(p.g === "summer" && o.theme) && Math.hypot(p.x - c.x, p.y - c.y, p.z - c.z) < 10.5).sort(() => Math.random() - .5);
    for (const p of R) { if (!free(c, p)) continue; const l = this.pick(p.w, p.f, o.snow); if (!l) continue; p.last = T; this.speak(l, p, 1.8, 1.5); this.t = l.d + 2.5 + Math.random() * 4.5; break; }
  }
}
