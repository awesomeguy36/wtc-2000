// Crowd and players. Models and movements: Microsoft Rocketbox (MIT licence, public/people/LICENSE_Rocketbox.md).
import * as THREE from "three"; import * as SK from "three/addons/utils/SkeletonUtils.js"; import { roomLit } from "./materials.js"; import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
export const AVATARS = ["Business_Male_01", "Business_Male_02", "Business_Male_03", "Business_Male_05", "Business_Female_01", "Business_Female_02", "Business_Female_03", "Business_Female_04"];
export const clips = {}, info = {}; const tpl = {};
export async function loadClips(gl) {
  Object.assign(info, await (await fetch("people/anims.json")).json());
  await Promise.all(Object.keys(info).map(async n => {
    const g = await gl.loadAsync(`people/${n}.glb`), c = g.animations[0]; c.name = n; c.tracks = c.tracks.filter(t => !t.name.endsWith(".scale") && !/Footsteps|Helper/.test(t.name)); const d = info[n], moves = Math.abs(d.root1[1] - d.root0[1]) > .2; c.optimize(); c.resetDuration();
    const t = c.tracks.find(t => t.name === "Bip01.position"); if (t && moves) { const v = t.values, T = t.times, e = T.length - 1, a = [v[0], v[2]], b = [v[e * 3], v[e * 3 + 2]]; for (let i = 0; i <= e; i++) { const k = T[i] / T[e]; v[i * 3] -= (b[0] - a[0]) * k; v[i * 3 + 2] -= (b[1] - a[1]) * k; } }  // walk on the spot: the game moves the figure
    d.speed = moves ? Math.abs(d.root1[1] - d.root0[1]) / (d.frames / d.fps) : 0; clips[n] = c; }));
}
function tune(o, sh) { o.traverse(m => { if (!m.isMesh) return; m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.layers.enable(2); const q = m.material; if (q.transparent || q.alphaTest || /opacity|glasses/.test(q.name)) { q.transparent = false; q.depthWrite = true; q.alphaTest = .42; q.side = THREE.DoubleSide; } q.metalness = 0; q.envMapIntensity = .85; roomLit(q); }); }
// distant figures: body, head and hair share one picture, so each person is a single draw
function atlas(L) {
  const S = 512, c = document.createElement("canvas"); c.width = c.height = S * 2; const x = c.getContext("2d"), gs = []; L.forEach((m, i) => { const ox = i % 2, oy = i >> 1, im = m.material.map.image; x.drawImage(im, ox * S, oy * S, S, S); const g = m.geometry.clone(), u = g.attributes.uv, n = new Float32Array(u.count * 2); for (let k = 0; k < u.count; k++) { const w = v => Math.min(.998, Math.max(.002, v - (v > 1.0001 || v < -.0001 ? Math.floor(v) : 0))); n[k * 2] = (ox + w(u.getX(k))) / 2; n[k * 2 + 1] = (oy + w(u.getY(k))) / 2; } const q = new THREE.BufferGeometry(); q.setIndex(g.index); for (const a of ["position", "normal", "skinIndex", "skinWeight"]) q.setAttribute(a, g.attributes[a]); q.setAttribute("uv", new THREE.BufferAttribute(n, 2)); gs.push(q); });
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; return [mergeGeometries(gs), roomLit(new THREE.MeshStandardMaterial({ map: t, alphaTest: .42, side: THREE.DoubleSide, roughness: .8, envMapIntensity: .85 }))];
}
export async function template(gl, a) {
  return tpl[a] ??= (async () => {
    const [hi, lo] = await Promise.all([gl.loadAsync(`people/${a}.glb`), gl.loadAsync(`people/${a}_lo.glb`)]); tune(hi.scene); tune(lo.scene); const root = hi.scene, bones = {}; root.traverse(o => { if (o.isBone) bones[o.name] = o; }); let host; root.traverse(o => { if (o.isSkinnedMesh) { o.userData.hi = 1; host ??= o.parent; } });
    const L = []; lo.scene.traverse(o => { if (o.isSkinnedMesh) L.push(o); }); { const m = L[0], [ag, am] = atlas(L), s = new THREE.SkinnedMesh(ag, am); s.bind(new THREE.Skeleton(m.skeleton.bones.map(b => bones[b.name]), m.skeleton.boneInverses), m.bindMatrix); s.castShadow = s.receiveShadow = true; s.frustumCulled = false; s.layers.enable(2); s.userData.lo = 1; s.position.copy(m.position); s.quaternion.copy(m.quaternion); s.scale.copy(m.scale); host.add(s); }
    return root; })();
}
export class Figure {
  constructor(t, avatar) { this.root = new THREE.Group(); this.body = SK.clone(t); this.root.add(this.body); this.avatar = avatar; this.sex = avatar.includes("Female") ? "f" : "m"; this.hi = []; this.lo = []; this.body.traverse(o => { if (o.isSkinnedMesh) (o.userData.lo ? this.lo : this.hi).push(o); }); this.mixer = new THREE.AnimationMixer(this.body); this.root.updateMatrixWorld = () => { }; this.detail(false); }
  detail(h) { if (this.isHi === h) return; this.isHi = h; for (const m of this.hi) m.visible = h; for (const m of this.lo) m.visible = !h; }
  place(x, y, z, yaw) { this.root.position.set(x, z, -y); this.root.rotation.y = (yaw + 90) * Math.PI / 180; }
  sync() { this.root.updateMatrix(); this.root.matrixWorld.copy(this.root.matrix); this.body.updateMatrixWorld(true); }   // skipped by the engine's own pass: only posed figures cost time
  solo(n) { this.act = this.mixer.clipAction(clips[n]); this.act.play(); this.dur = clips[n].duration; return this; }
  pose(t) { this.act.time = ((t % this.dur) + this.dur) % this.dur; this.mixer.update(0); this.sync(); }
  gait() { this.g = ["idle_neutral_01", "walk_neutral", "run_neutral"].map(n => { const a = this.mixer.clipAction(clips[`${this.sex}_${n}`]); a.play(); a.weight = 0; a.setEffectiveWeight(0); return a; }); this.w = 0; return this; }
  walk(v, dt, dir = 1) { const s = this.sex, vw = info[`${s}_walk_neutral`].speed, vr = info[`${s}_run_neutral`].speed; this.w += (v - this.w) * Math.min(1, dt * 8); const u = this.w, run = THREE.MathUtils.clamp((u - vw * 1.3) / (vr - vw * 1.3), 0, 1), wk = THREE.MathUtils.clamp(u / .7, 0, 1) * (1 - run); this.g[0].setEffectiveWeight(Math.max(0, 1 - wk - run)); this.g[1].setEffectiveWeight(wk); this.g[2].setEffectiveWeight(run); this.g[1].setEffectiveTimeScale(dir * Math.max(.4, Math.min(u, vw * 1.6) / vw)); this.g[2].setEffectiveTimeScale(Math.max(.6, u / vr)); this.mixer.update(dt); this.sync(); }
}
export class Crowd {
  constructor(list) { this.list = list; this.f = []; this.group = new THREE.Group(); this.n = 0; this.tick = 0; }
  async load(gl, step) {
    const A = [...new Set(this.list.map(o => o.a))]; let k = 0; const T = {}; await Promise.all(A.map(async a => { T[a] = await template(gl, a); step?.(++k / A.length); }));
    for (const o of this.list) { const g = new Figure(T[o.a], o.a).solo(o.anim); g.o = o; if (o.path) { o.cum = [0]; const p = o.path; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; o.cum.push(o.cum[i] + Math.hypot(q[0] - p[i][0], q[1] - p[i][1])); } o.len = o.cum[p.length]; } else g.place(o.x, o.y, o.z, o.yaw); g.pose(o.t); g.rate = o.rate || 1; this.group.add(g.root); this.f.push(g); }
  }
  at(o, T) { let s = (o.off + o.speed * T) % o.len; if (s < 0) s += o.len; let a = 0, b = o.cum.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (o.cum[m] <= s) a = m; else b = m; } const p = o.path[a % o.path.length], q = o.path[(a + 1) % o.path.length], k = (s - o.cum[a]) / Math.max(1e-6, o.cum[a + 1] - o.cum[a]); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, this.dir(p, q, o.path[(a + 2) % o.path.length], k)]; }
  // looks into the coming bend, so nobody turns on the spot
  dir(p, q, r, k) { const a = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, b = Math.hypot(r[0] - q[0], r[1] - q[1]) || 1; return Math.atan2((q[1] - p[1]) / a * (1 - k) + (r[1] - q[1]) / b * k, (q[0] - p[0]) / a * (1 - k) + (r[0] - q[0]) / b * k) * 180 / Math.PI; }
  update(T, cam, fr, far, dt) {
    this.tick++; const sp = new THREE.Sphere(new THREE.Vector3(), 1.4); let i = 0;
    for (const g of this.f) { const o = g.o; i++; if (o.g === "summer" && this.theme) { g.root.visible = false; g.first = true; continue; }
      if (o.path && (!g.root.visible || (this.tick + i) % (g.far ? 3 : 1) === 0)) { const [x, y, h] = this.at(o, T); g.yaw ??= h; g.yaw += ((h - g.yaw + 540) % 360 - 180) * Math.min(1, dt * 5); g.place(x, y, o.z, g.yaw); }
      sp.center.copy(g.root.position); sp.center.y += .9; const d = cam.position.distanceTo(sp.center); g.far = d > 40; if ((o.z > 100 && o.z < 415 || cam.position.y > 100 && cam.position.y < 415) && Math.abs(o.z + 1.6 - cam.position.y) > 7) { g.root.visible = false; g.first = true; continue; } const vis = d < far && (d < 3 || fr.intersectsSphere(sp)); g.root.visible = vis || d < 14; if (!g.root.visible) { g.first = true; continue; } g.detail(d < 11); const ev = d < 16 ? 1 : d < 36 ? 2 : d < 70 ? 4 : 7; if (g.first || (this.tick + i) % ev === 0) { g.pose(T * g.rate + o.t); g.first = false; } }
  }
  blockers() { return this.list.filter(o => !o.path && !(o.g === "summer" && this.theme)).map(o => [o.x, o.y, o.z]); }
}
