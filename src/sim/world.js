// Simulasi pertempuran. Tidak bergantung ke Three.js supaya bisa dites di Node.
// Hidung pesawat menghadap -Z saat yaw = 0. Tim A bermarkas di x negatif, tim B di x positif.
import { JETS, WEAPON, GUN, MISSILE, FLARE, ARMOR, ENGINE } from './data.js';
import { SKILL, stepStatus, stepEfek } from './skill.js';
import { Jalur } from './units.js';
export const RADIUS = 1.05, HIT_R = 1.55, RESPAWN = 3.5, MAXLV = 10, ULTI_LV = 3;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const wrap = (a) => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
export const fwd = (p) => { const c = Math.cos(p.pitch); return { x: -Math.sin(p.yaw) * c, y: Math.sin(p.pitch), z: -Math.cos(p.yaw) * c }; };
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const xpNeed = (lv) => 90 + 95 * lv;
const ST = () => ({ kebal: 0, jam: 0, slow: 0, amuk: null, hal: null, amb: 0, hover: null, suar: 0, sinar: null, kilat: null, per: 0, perT: 0 });

export class World {
  constructor({ sdf, mode, rng = Math.random, host = true, asap = [] }) {
    Object.assign(this, { sdf, mode, rng, host }); this.t = 0; this.planes = new Map(); this.units = new Map(); this.bullets = []; this.missiles = []; this.flares = []; this.boms = []; this.ranjau = []; this.jatuh = []; this.kawan = []; this.tunda = [];
    this.asap = asap.map((a) => ({ x: a[0], y: a[1], z: a[2], r: a[3], t: Infinity })); this.tanda = {}; this.cb = {}; this.seq = 1; this.prefix = 'l'; this.over = false; this.menang = null;
    this.spawns = this.findSpawns(); this.pickups = this.findPickups().map((p, i) => ({ ...p, id: i, ready: p.kind === 'obat', t: p.kind === 'obat' ? 0 : 25 })); this.jalur = mode?.jalur ? new Jalur(this) : null;
  }
  on(e, f) { (this.cb[e] ||= []).push(f); return this; }
  emit(e, d) { const l = this.cb[e]; if (l) for (const f of l) f(d); }
  later(t, f) { this.tunda.push({ t, f }); }
  findSpawns() {
    const s = this.sdf, o = [], X = s.hx * 0.74, Z = s.hz * 0.74; for (let i = 0; i < 9; i++) for (let k = 0; k < 7; k++) for (const y of [9, 15, 21]) { const x = X * (i / 4 - 1), z = Z * (k / 3 - 1); if (s.sample(x, y, z) > 4.4) o.push({ x, y, z }); }
    return o;
  }
  /** peti obat (selalu ada) dan peti kiriman (muncul berkala di persimpangan) */
  findPickups() {
    const s = this.sdf, naik = (x, y, z) => { while (s.sample(x, y, z) < 2.6 && y < s.H - 8) y += 0.8; return { x, y, z }; };
    return [[-40, -25], [40, 25], [-40, 25], [40, -25], [-62, 0], [62, 0]].map(([x, z]) => ({ ...naik(x, 5, z), kind: 'obat' })).concat([[0, -26], [0, 26]].map(([x, z]) => ({ ...naik(x, 6, z), kind: 'kiriman' })));
  }
  addPlane(o) {
    const id = JETS[o.jet] ? o.jet : 'elang', j = JETS[id], u = { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0, ...o.up }, k = ENGINE[u.engine].k, big = j.besar ? 1.6 : 1;
    const p = { id: o.id, name: o.name, jet: id, j, mod: j.ps.m, sk: j.sk, cd: [0, 0, 0], team: o.team ?? o.id, local: o.local !== false, bot: !!o.bot, acc: o.acc || {}, up: u, auto: o.auto ?? 0, assist: o.assist ?? 0, mudah: !!o.mudah, dmgK: o.dmgK ?? 1, gt: null, gtB: 0,
      stealth: j.ps.m.stealth || 1, rad: RADIUS * (big > 1 ? 1.5 : 1), hit: HIT_R * big, speedN: j.speed * k, speedB: j.boost * k, turn: j.turn * (1 + (k - 1) * 0.6), hp0: Math.round(j.hp * ARMOR[u.armor].hp), gun: WEAPON[o.gun] || WEAPON[j.gun], gunK: GUN[u.gun].dmg, msl: MISSILE[u.missile], flr: FLARE[u.flare],
      input: { x: 0, y: 0, boost: false, fire: false }, lv: 1, xp: 0, kills: 0, deaths: 0, assists: 0, dealt: 0, streak: 0, dead: true, respawn: 0, x: 0, y: 15, z: 0, yaw: 0, pitch: 0, roll: 0, vy: 0, vp: 0, speed: 0, st: ST(), zona: -1, seenT: 0, bantu: new Map() };
    p.maxHp = p.hp0; this.planes.set(p.id, p); if (p.local) this.spawn(p); return p;
  }
  removePlane(id) { this.planes.delete(id); this.kawan = this.kawan.filter((k) => k.o.id !== id); this.missiles = this.missiles.filter((m) => { if (m.owner === id) { this.emit('mend', { m, kind: 'gone', local: false }); return false; } return true; }); }
  get(id) { return this.planes.get(id) || this.units.get(id); }
  enemies(p) { const o = []; for (const q of this.planes.values()) if (q !== p && !q.dead && q.team !== p.team) o.push(q); return o; }
  /** semua sasaran yang bisa dilukai: pesawat, tank, menara, markas */
  sasaran(p) { const o = this.enemies(p); for (const u of this.units.values()) if (!u.dead && u.team !== p.team && !u.kebal) o.push(u); return o; }
  /** apakah q kelihatan oleh p: asap, mode hantu, dan pesawat siluman menyembunyikan */
  terlihat(p, q) {
    if (q.unit || q.team === p.team) return true; const T = this.tanda[p.team]; if (T && T.t > this.t) return true; const d = dist(p, q);
    if (q.st.hal && d > 7) return false; if (q.zona >= 0 && q.zona !== p.zona && d > 10 && q.seenT < this.t) return false; return !(q.mod.hide && d > 78 * q.mod.hide && q.seenT < this.t);
  }
  timLihat(team, q) { for (const p of this.planes.values()) if (p.team === team && !p.dead && this.terlihat(p, q) && dist(p, q) < 95 && this.sdf.los(p, q)) return true; for (const u of this.units.values()) if (u.team === team && !u.dead && dist(u, q) < 32 && q.zona < 0 && !q.st?.hal) return true; return false; }
  spawn(p, at) {
    let best = at;
    if (!best && this.mode?.teams && (p.team === 'A' || p.team === 'B')) { const s = p.team === 'A' ? -1 : 1, i = [...this.planes.values()].filter((q) => q.team === p.team).indexOf(p); best = { x: s * 87, y: 12 + (i % 2) * 5, z: (i - 2) * 7.5, yaw: s < 0 ? -Math.PI / 2 : Math.PI / 2 }; while (this.sdf.sample(best.x, best.y, best.z) < 2.4 && best.y < 32) best.y += 1.5; }
    if (!best) {
      let bs = -1; for (const s of this.spawns) { let m = 90; for (const q of this.planes.values()) if (q !== p && !q.dead) m = Math.min(m, dist(s, q)); m += this.rng() * 12; if (m > bs) { bs = m; best = s; } }
      best = { ...best, yaw: Math.atan2(best.x, best.z) };
    }
    Object.assign(p, { x: best.x, y: best.y, z: best.z, yaw: best.yaw, pitch: 0, roll: 0, vy: 0, vp: 0, speed: p.speedN, hp: p.maxHp, dead: false, respawn: 0, shield: 2.5, heat: 0, hot: false, gunCd: 0, energy: 1, ammoM: p.msl.n, ammoF: p.flr.n, relM: 0, relF: 0, lock: null, lockT: 0, locks: [], gt: null, gtB: 0, crashCd: 0, mslCd: 0, flrCd: 0, lastBy: null, lastT: -99, st: ST(), zona: -1, seenT: 0 }); p.bantu.clear();
    this.emit('spawn', { p });
  }
  step(dt) {
    this.t += dt; for (let i = 0; i < this.tunda.length; i++) if ((this.tunda[i].t -= dt) <= 0) { const f = this.tunda.splice(i--, 1)[0].f; f(); }
    for (const p of this.planes.values()) {
      if (p.dead) { if (p.local && !this.over && (p.respawn -= dt) <= 0) this.spawn(p); continue; }
      stepStatus(this, p, dt); if (p.local) this.fly(p, dt); else this.remote(p, dt); p.zona = -1; for (let i = 0; i < this.asap.length; i++) { const a = this.asap[i]; if (Math.hypot(p.x - a.x, (p.y - a.y) * 1.15, p.z - a.z) < a.r) { p.zona = i; break; } }
      if (p.auto) this.gunLock(p, dt); this.weapons(p, dt); if (p.local && !this.over) this.gainXp(p, 4.5 * dt);
    }
    for (const a of this.asap) a.t -= dt; if (this.asap.some((a) => a.t <= 0)) this.asap = this.asap.filter((a) => a.t > 0);
    this.stepBullets(dt); this.stepMissiles(dt); stepEfek(this, dt); this.jalur?.step(dt);
    for (const f of this.flares) { f.t -= dt; f.vy -= 4 * dt; const k = 1 - 1.4 * dt; f.vx *= k; f.vz *= k; f.x += f.vx * dt; f.y = Math.max(0.3, f.y + f.vy * dt); f.z += f.vz * dt; }
    if (this.flares.length && this.flares[0].t <= 0) this.flares = this.flares.filter((f) => f.t > 0);
    for (const k of this.pickups) {
      if (!k.ready) { if ((k.t -= dt) <= 0) { k.ready = true; if (k.kind === 'kiriman') this.emit('kiriman', { k }); } continue; }
      for (const p of this.planes.values()) if (p.local && !p.dead && (k.kind === 'kiriman' || p.hp < p.maxHp) && dist(p, k) < 3.4) { this.take(k.id, p); this.emit('pickup', { id: k.id, p, kind: k.kind, local: true }); break; }
    }
  }
  take(id, p) { const k = this.pickups[id]; if (!k) return; k.ready = false; k.t = k.kind === 'obat' ? 20 : 45; if (k.kind === 'kiriman' && this.jalur && p) this.jalur.bala[p.team] = 1; if (!p?.local) return; p.hp = Math.min(p.maxHp, p.hp + p.maxHp * (k.kind === 'obat' ? 0.35 : 0.5)); if (k.kind === 'kiriman') { p.cd[2] = 0; p.st.amuk = { t: 12, rate: 1.15, dmg: 1.3 }; this.gainXp(p, 120); } }
  gainXp(p, n) { if (p.lv >= MAXLV) return; p.xp += n; while (p.lv < MAXLV && p.xp >= xpNeed(p.lv)) { p.xp -= xpNeed(p.lv); this.setLv(p, p.lv + 1); this.emit('level', { p }); } }
  setLv(p, lv) { const m = p.maxHp; p.lv = lv; p.maxHp = Math.round(p.hp0 * (1 + 0.055 * (lv - 1))); if (!p.dead) p.hp += p.maxHp - m; }
  power(p) { return p.unit ? 1 : (1 + 0.06 * (p.lv - 1)) * p.dmgK; }
  fly(p, dt) {
    const s = this.sdf, i = p.input, S = p.st, A = S.amuk, jam = S.jam > 0; let ix = clamp(i.x, -1, 1), iy = clamp(i.y, -1, 1); const f = fwd(p);
    if (p.assist) {   // bantuan terbang: belokkan halus menjauhi benda di depan
      const L = 7 + p.speed * 0.8, free = this.bebas(p.x, p.y, p.z, f.x, f.y, f.z, L, p.rad + 0.35), H = this.halang;
      if (free < L) {
        const g = H ? [p.x - H.x, 1.5, p.z - H.z].map((v, i, a) => v / Math.hypot(...a)) : s.grad(p.x + f.x * free, p.y + f.y * free, p.z + f.z * free), w = Math.pow(1 - free / L, 0.7) * p.assist * (Math.abs(i.x) + Math.abs(i.y) > 0.5 ? 0.6 : 1), cy = Math.cos(p.yaw), sy = Math.sin(p.yaw);
        let r = g[0] * cy - g[2] * sy; if (Math.abs(r) + Math.abs(g[1]) < 0.25) r = p.dodge ||= this.rng() < 0.5 ? -1 : 1;
        ix = clamp(ix + r * w * 2.6, -1, 1); iy = clamp(iy + g[1] * w * 2.6, -1, 1);
      } else p.dodge = 0;
    }
    if (p.auto && p.gt && !p.bot) {   // auto lock: hidung ditarik ke sasaran; tuas pemain tetap menang
      const q = this.get(p.gt); if (q && !q.dead) { const l = this.lead(p, q, p.gun.v || 400), x = l.x - p.x, y = l.y - p.y, z = l.z - p.z, m = 0.72 * p.auto * (1 - 0.55 * Math.min(1, Math.hypot(i.x, i.y))); ix = clamp(ix - clamp(wrap(Math.atan2(-x, -z) - p.yaw) * 2.8, -m, m), -1, 1); iy = clamp(iy + clamp((Math.atan2(y, Math.hypot(x, z)) - p.pitch) * 3, -m, m), -1, 1); }
    }
    let T = p.turn * (A?.turn || 1) * (S.slow > 0 ? 0.7 : 1) * (S.hover ? 1.45 : 1); if (p.mod.hoverturn && p.speed < p.speedN * 0.8) T *= p.mod.hoverturn; const lim = p.mudah ? 0.82 : 1.25;
    const a = 1 - Math.exp(-8 * dt); p.vy += (-ix * T - p.vy) * a; p.vp += (iy * T * 0.8 - p.vp) * a;
    p.yaw = wrap(p.yaw + p.vy * dt); p.pitch = clamp(p.pitch + p.vp * dt, -lim, lim); if (Math.abs(iy) < 0.08) p.pitch *= Math.exp(-(p.mudah ? 1.5 : 0.6) * dt);
    p.roll += (clamp(p.vy / p.turn, -1.1, 1.1) * 1.05 - p.roll) * (1 - Math.exp(-6 * dt));
    const b = i.boost && p.energy > 0.02 && !p.tired && !S.hover; if (b) { p.energy = Math.max(0, p.energy - 0.27 * (p.mod.boost || 1) * dt); if (p.energy <= 0.02) p.tired = true; } else { p.energy = Math.min(1, p.energy + 0.2 * dt); if (p.energy > 0.25) p.tired = false; }
    p.boosting = b || !!S.kilat; let v = (b ? p.speedB : p.speedN) * (i.slow ? 0.62 : 1) * (A?.sp || 1) * (S.hal?.sp || 1) * (S.slow > 0 ? 0.55 : 1) * (S.hover ? 0.22 : 1) * (p.mod.lowspd && p.hp < p.maxHp * 0.4 ? p.mod.lowspd : 1) - Math.sin(p.pitch) * 3 - Math.abs(p.vy) * 1.3;
    if (S.kilat) { p.speed = S.kilat.sp; } else p.speed += (v - p.speed) * (1 - Math.exp(-(p.speed > v + 12 ? 4.5 : b ? 3.4 : 2) * dt));
    const g = fwd(p); p.x += g.x * p.speed * dt; p.y += g.y * p.speed * dt; p.z += g.z * p.speed * dt; p.crashCd -= dt; p.shield -= dt; if (p.y > s.H - 5) p.pitch -= dt * 0.9;
    let d = s.sample(p.x, p.y, p.z), n = null; if (d < p.rad) n = s.grad(p.x, p.y, p.z);
    for (const u of this.units.values()) if (!u.dead && u.kind !== 'tank') { const x = p.x - u.x, z = p.z - u.z, h = Math.hypot(x, z) || 1, e = h - u.w; if (e < p.rad && p.y < u.h && e < d) { d = e; n = [x / h, 0, z / h]; } }
    if (n) {
      const into = g.x * n[0] + g.y * n[1] + g.z * n[2]; p.x += n[0] * (p.rad - d + 0.02); p.y += n[1] * (p.rad - d + 0.02); p.z += n[2] * (p.rad - d + 0.02);
      p.x = clamp(p.x, -s.hx + 1.1, s.hx - 1.1); p.y = clamp(p.y, 0.9, s.H - 1.1); p.z = clamp(p.z, -s.hz + 1.1, s.hz - 1.1);
      if (into < 0) {
        const k = -1.3 * into, x = g.x + n[0] * k, y = g.y + n[1] * k, z = g.z + n[2] * k; if (Math.hypot(x, z) > 0.05) p.yaw = Math.atan2(-x, -z); p.pitch = clamp(Math.atan2(y, Math.hypot(x, z)), -lim, lim);
        if (p.crashCd <= 0 && into < -0.16) { p.crashCd = 0.7; p.speed *= 0.7; const dmg = (p.bot ? 0.02 : 0.03) * p.maxHp * (0.5 + 1.6 * -into); this.emit('crash', { p, n, dmg }); this.damage(p, dmg, null, 'nabrak'); }
      }
    }
  }
  remote(p, dt) {   // pesawat pemain lain: perkiraan posisi + koreksi halus dari jaringan
    const g = fwd(p); p.x += g.x * p.speed * dt; p.y += g.y * p.speed * dt; p.z += g.z * p.speed * dt; p.shield -= dt;
    const n = p.net; if (!n) return; n.age += dt; const c = Math.cos(n.pitch), h = { x: -Math.sin(n.yaw) * c, y: Math.sin(n.pitch), z: -Math.cos(n.yaw) * c }, a = 1 - Math.exp(-9 * dt), e = Math.min(n.age, 0.4) * n.speed;
    const tx = n.x + h.x * e, ty = n.y + h.y * e, tz = n.z + h.z * e; if (Math.hypot(tx - p.x, ty - p.y, tz - p.z) > 16) { p.x = tx; p.y = ty; p.z = tz; }
    p.x += (tx - p.x) * a; p.y += (ty - p.y) * a; p.z += (tz - p.z) * a; p.yaw = wrap(p.yaw + wrap(n.yaw - p.yaw) * a); p.pitch += (n.pitch - p.pitch) * a; p.roll += (n.roll - p.roll) * a; p.speed = n.speed;
  }
  /** sasaran terbaik dalam kerucut; pesawat didahulukan, lalu tank, lalu bangunan */
  aim(p, cone, range, skip, unit = true) {
    const f = fwd(p); let b = null, bs = 1e9;
    for (const q of unit ? this.sasaran(p) : this.enemies(p)) { const d = dist(p, q); if (d > range + (q.unit ? q.hit * 0.6 : 0) || skip?.includes(q.id) || !this.terlihat(p, q)) continue; const c = ((q.x - p.x) * f.x + (q.y - p.y) * f.y + (q.z - p.z) * f.z) / d, a = Math.acos(clamp(c, -1, 1)); if (a > cone + (q.unit ? 0 : d < 9 ? 0.25 : 0)) continue; const s = a * 48 + d + (q.unit ? (q.kind === 'tank' ? 16 : 24) : 0); if (s < bs) { bs = s; b = q; } }
    return b;
  }
  /** auto lock: kunci lawan yang terlihat di depan, tahan selama masih di depan dan tidak terhalang */
  gunLock(p, dt) {
    const F = fwd(p), R = p.gun.len * (p.mod.range || 1) * 1.12, A = 0.36 + 0.24 * p.auto, sees = (q, a, r) => { const d = dist(p, q); return d < r + (q.unit ? 3 : 0) && ((q.x - p.x) * F.x + (q.y - p.y) * F.y + (q.z - p.z) * F.z) / d > Math.cos(d < 12 ? a + 0.3 : a) && this.terlihat(p, q) && this.sdf.los(p, q, 0.1); };
    let q = p.gt && this.get(p.gt); if (q && (q.dead || q.kebal || !sees(q, A * 1.35, R * 1.12))) { if (q.dead || q.kebal || (p.gtB += dt) > 0.35) { p.gt = null; q = null; } } else p.gtB = 0; if (!q) p.gt = null;
    if ((p.gtS = (p.gtS || 0) - dt) > 0 && q) return; p.gtS = 0.12; const n = this.aim(p, A, R);
    if (n && n !== q && this.sdf.los(p, n, 0.1)) { const s = (k) => { const d = dist(p, k); return Math.acos(clamp(((k.x - p.x) * F.x + (k.y - p.y) * F.y + (k.z - p.z) * F.z) / d, -1, 1)) * 48 + d + (k.unit ? 20 : 0); }; if (!q || s(n) < s(q) - 12) { p.gt = n.id; p.gtB = 0; } }
  }
  lead(p, q, v) { const d = dist(p, q), t = d / v; if (!q.speed) return { x: q.x, y: q.y, z: q.z }; const g = fwd(q); return { x: q.x + g.x * q.speed * t, y: q.y + g.y * q.speed * t, z: q.z + g.z * q.speed * t }; }
  weapons(p, dt) {
    const G = p.gun, S = p.st, jam = S.jam > 0; p.gunCd -= dt; p.heat = Math.max(0, p.heat - 0.42 * dt * (p.input.fire && !p.hot ? 0.25 : 1)); if (p.hot && p.heat < 0.25) p.hot = false;
    if (p.input.fire && !p.hot && !jam && !(S.sinar)) while (p.gunCd <= 0) { p.gunCd = Math.max(p.gunCd, -dt) + 1 / (G.rate * (S.amuk?.rate || 1)); this.shoot(p); if ((p.heat += G.h * (S.amuk ? 0.45 : 1)) >= 1) { p.hot = true; break; } }
    if (p.mod.samping && p.local) this.samping(p, dt); if (!p.local) return; for (let i = 0; i < 3; i++) p.cd[i] = Math.max(0, p.cd[i] - dt);
    p.mslCd -= dt; p.flrCd -= dt; const m = p.msl, f = p.flr;
    if (p.ammoM < m.n && (p.relM += dt) > m.reload) { p.relM = 0; p.ammoM++; } if (p.ammoF < f.n && (p.relF += dt) > f.reload) { p.relF = 0; p.ammoF++; }
    // penguncian rudal: ikuti sasaran auto lock kalau ada, supaya cukup pikirkan satu lawan
    let q = p.lock && this.get(p.lock); const F = fwd(p), ok = (q) => { if (!q || q.dead || q.kebal || !this.terlihat(p, q)) return false; const d = dist(p, q); return d < m.range * 1.08 && ((q.x - p.x) * F.x + (q.y - p.y) * F.y + (q.z - p.z) * F.z) / d > Math.cos(m.cone * 1.3) && this.sdf.los(p, q, 0.1); };
    if ((p.gt && p.gt !== p.lock && ok(this.get(p.gt))) || !ok(q)) { q = p.gt && ok(this.get(p.gt)) ? this.get(p.gt) : this.aim(p, m.cone, m.range); if (q && !this.sdf.los(p, q, 0.1)) q = null; p.lockT = 0; p.lock = q ? q.id : null; }
    if (q) p.lockT = Math.min(1, p.lockT + dt * (p.mod.lock || 1) / (m.lock * (q.stealth || 1))); p.locks = [];
    if (p.lockT >= 1) { p.locks.push(p.lock); if (m.multi > 1) { const r = this.aim(p, m.cone, m.range, p.locks); if (r && this.sdf.los(p, r, 0.1)) p.locks.push(r.id); } }
  }
  samping(p, dt) {   // gunship: senjata samping otomatis
    if ((p.smp = (p.smp || 0) - dt) > 0 || p.st.jam > 0) return; p.smp = 0.42; let b = null, m = 40; for (const q of this.sasaran(p)) { const d = dist(p, q); if (d < m && this.terlihat(p, q) && this.sdf.los(p, q, 0.1)) { m = d; b = q; } }
    if (b) { const l = this.lead(p, b, 120), d = dist(p, l) || 1; this.peluru(p, { x: p.x, y: p.y - 0.8, z: p.z, dx: (l.x - p.x) / d, dy: (l.y - p.y) / d, dz: (l.z - p.z) / d, v: 120, t: 0.45, dmg: p.mod.samping, r: 1.6, k: 0, how: 'kanon' }); }
  }
  /** arah tembak: lurus dari hidung, dibelokkan ke sasaran yang terkunci */
  arah(p, v, spread) {
    const g = fwd(p); let x = g.x, y = g.y, z = g.z; const T = p.gt && this.get(p.gt), q = T && !T.dead ? T : this.aim(p, p.bot ? 0.13 : 0.17, p.gun.len);
    if (q) { const l = this.lead(p, q, v || 900), L = dist(p, l) || 1, k = T ? 0.84 + 0.16 * p.auto : 0.85; x += ((l.x - p.x) / L - x) * k; y += ((l.y - p.y) / L - y) * k; z += ((l.z - p.z) / L - z) * k; }
    const e = spread + (p.aimErr || 0); x += (this.rng() - 0.5) * 2 * e; y += (this.rng() - 0.5) * 2 * e; z += (this.rng() - 0.5) * 2 * e; const l = Math.hypot(x, y, z); return { x: x / l, y: y / l, z: z / l, q };
  }
  gunDmg(p) { const S = p.st; return p.gun.dmg * p.gunK * (S.amuk?.dmg || 1) * (S.hover?.amp || 1) * (S.amb > 0 ? S.ambK : 1); }
  shoot(p) {
    const G = p.gun, g = fwd(p), len = G.len * (p.mod.range || 1), dmg = this.gunDmg(p); p.seenT = this.t + 1.1; if (p.st.hal) p.st.hal = null;
    if (G.tembus) { const a = this.arah(p, 900, 0.002); this.kilatan(p, a, len, dmg, G); return; }
    for (let i = 0; i < (G.n || 1); i++) { const a = this.arah(p, G.v, G.sp); this.peluru(p, { x: p.x + g.x * 1.6, y: p.y + g.y * 1.6, z: p.z + g.z * 1.6, dx: a.x, dy: a.y, dz: a.z, v: G.v, t: len / G.v, dmg, r: G.r || 0, bld: G.bld || 1, k: G.k || 0, g: G.g || 0, turn: G.turn || 0, tgt: G.turn && a.q ? a.q.id : null, w: G, how: 'kanon', diam: i > 0 }); }
  }
  peluru(o, b) { b.o = o; if (b.g) { b.vy = b.dy * b.v + b.g * Math.min(0.35, b.tj ?? 0.16); } this.bullets.push(b); if (!b.diam) this.emit('shot', { p: o, b }); return b; }
  /** tembakan seketika: petir (meloncat) dan rel (menembus) */
  kilatan(p, a, len, dmg, G, how = 'kanon') {
    const from = { x: p.x + a.x * 1.5, y: p.y + a.y * 1.5, z: p.z + a.z * 1.5 }, L = this.sdf.cast(from.x, from.y, from.z, a.x, a.y, a.z, len, 0.1), kena = [];
    for (const q of this.sasaran(p)) { const x = q.x - from.x, y = q.y - from.y, z = q.z - from.z, k = clamp(x * a.x + y * a.y + z * a.z, 0, L), d = Math.hypot(x - a.x * k, y - a.y * k, z - a.z * k); if (d < q.hit + 0.25) kena.push([k, q]); } kena.sort((u, v) => u[0] - v[0]);
    let end = L; const jalan = [from]; if (!G.pierce) { if (kena.length) end = kena[0][0]; kena.length = Math.min(kena.length, 1); } jalan.push({ x: from.x + a.x * end, y: from.y + a.y * end, z: from.z + a.z * end });
    if (G.chain && kena.length) { let c = kena[0][1]; const sudah = [c]; for (let i = 0; i < G.chain; i++) { let b = null, m = 17; for (const q of this.sasaran(p)) { const d = dist(c, q); if (!sudah.includes(q) && d < m && this.sdf.los(c, q, 0.1)) { m = d; b = q; } } if (!b) break; sudah.push(b); kena.push([0, b, 0.65]); jalan.push({ x: b.x, y: b.y, z: b.z }); c = b; } }
    this.emit('garis', { p, jalan, G, how }); for (const [, q, k = 1] of kena) { this.emit('hit', { q, by: p, x: q.x, y: q.y, z: q.z }); if (p.local) this.deal(q, dmg * k * (G.exec && !q.unit && q.hp < q.maxHp * 0.4 ? 1 + G.exec : 1), p, how, G); } return kena.length;
  }
  stepBullets(dt) {
    const s = this.sdf; let w = 0; const T = [...this.planes.values(), ...this.units.values()];
    for (const b of this.bullets) {
      let alive = (b.t -= dt) > 0; const L = b.v * dt;
      if (alive) {
        if (b.tgt && b.turn) { const q = this.get(b.tgt); if (q && !q.dead) { let x = q.x - b.x, y = q.y - b.y, z = q.z - b.z; const l = Math.hypot(x, y, z) || 1, k = Math.min(1, b.turn * dt); b.dx += (x / l - b.dx) * k; b.dy += (y / l - b.dy) * k; b.dz += (z / l - b.dz) * k; const n = Math.hypot(b.dx, b.dy, b.dz) || 1; b.dx /= n; b.dy /= n; b.dz /= n; } }
        if (b.g) { b.vy -= b.g * dt; const h = Math.hypot(b.dx, b.dz) || 1e-3, n = Math.hypot(h * b.v, b.vy); b.dx = b.dx * b.v / n; b.dz = b.dz * b.v / n; b.dy = b.vy / n; }
        let kena = null, km = L; for (const q of T) {
          if (q.dead || q.team === b.o.team || q === b.o) continue; const rx = q.x - b.x, ry = q.y - b.y, rz = q.z - b.z, k = clamp(rx * b.dx + ry * b.dy + rz * b.dz, 0, L), d = Math.hypot(rx - b.dx * k, ry - b.dy * k, rz - b.dz * k); if (d < q.hit && k <= km) { kena = q; km = k; }
        }
        if (kena) { alive = false; const x = b.x + b.dx * km, y = b.y + b.dy * km, z = b.z + b.dz * km; this.emit('hit', { q: kena, by: b.o, x, y, z, b }); if (b.o.local) this.deal(kena, b.dmg, b.o, b.how, b); if (b.r) this.ledak(x, y, z, b.r, b.dmg * 0.5, b.o, b.how, b, kena); }
        if (alive) { const f = b.tembus ? L : s.cast(b.x, b.y, b.z, b.dx, b.dy, b.dz, L, 0.12); b.x += b.dx * f; b.y += b.dy * f; b.z += b.dz * f; if (f < L - 1e-6) { alive = false; if (b.r) this.ledak(b.x, b.y, b.z, b.r, b.dmg * 0.6, b.o, b.how, b); else this.emit('spark', { x: b.x, y: b.y, z: b.z, n: s.grad(b.x, b.y, b.z), b }); } }
      }
      if (alive) this.bullets[w++] = b;
    }
    this.bullets.length = w;
  }
  /** ledakan melukai semua lawan di dalam jari-jari r */
  ledak(x, y, z, r, dmg, by, how, o = {}, kecuali) {
    this.emit('ledak', { x, y, z, r, by, how, o }); if (!by.local) return; const c = { x, y, z };
    for (const q of this.sasaran(by)) { if (q === kecuali) continue; const d = dist(c, q) - q.hit * 0.7; if (d < r) this.deal(q, dmg * (1 - 0.5 * Math.max(0, d) / r), by, how, o); }
  }
  /** kerusakan dari penembak lokal; korban lokal langsung kena, korban jauh lewat jaringan */
  deal(q, dmg, by, how, o = {}) {
    if (q.dead || q.kebal || this.over || by.unit && q.st?.kebal > 0) return; const m = by.mod || {}; let crit = false; dmg *= this.power(by);
    if (!by.unit) {
      const T = this.tanda[by.team]; if (T && T.t > this.t && !q.unit) dmg *= T.amp; if (m.dmg) dmg *= m.dmg; if (m.lowdmg && by.hp < by.maxHp * 0.5) dmg *= m.lowdmg; if (m.boostdmg && by.boosting) dmg *= m.boostdmg; if (q.unit) dmg *= (m.bld || 1) * (o.bld || 1); if (how === 'rudal' && m.msl) dmg *= m.msl; if (m.crit && how === 'kanon' && this.rng() < m.crit) { dmg *= 1.7; crit = true; }
      by.dealt += dmg; if (m.steal && !by.dead) by.hp = Math.min(by.maxHp, by.hp + dmg * m.steal * (q.unit ? 0.4 : 1));
    }
    this.emit('dmg', { q, dmg, by, crit, how }); if (q.local) this.damage(q, dmg, by.id, how, o.efek); else this.emit('netdmg', { to: q.id, dmg, by: by.id, how, efek: o.efek });
  }
  damage(p, dmg, by, how, efek) {
    if (p.dead || this.over) return; if (p.unit) return this.jalur?.damage(p, dmg, by); const S = p.st, m = p.mod;
    if (how !== 'nabrak') { if (p.shield > 0 || S.kebal > 0) return this.emit('kebal', { p }); if (how === 'kanon' && m.dodge && this.rng() < m.dodge) return this.emit('meleset', { p }); dmg *= (m.arm || 1) * (S.hover?.arm || 1); if (efek) this.efek(p, efek); if (S.per > 0) { const a = Math.min(S.per, dmg); S.per -= a; dmg -= a; this.emit('perisai', { p, a }); } }
    p.hp -= dmg; if (by != null) { p.lastBy = by; p.lastT = this.t; p.lastHow = how; p.bantu.set(by, this.t); } this.emit('hurt', { p, dmg, by, how });
    if (p.hp <= 0) { const k = by ?? (this.t - p.lastT < 8 ? p.lastBy : null); this.kill(p, k, by == null && k != null ? p.lastHow : how); }
  }
  /** efek = [jenis, lama]: jam = senjata macet, slow = lambat */
  efek(p, [k, t]) { if (k === 'jam') { p.st.jam = Math.max(p.st.jam, t); p.st.slow = Math.max(p.st.slow, t); if (p.st.sinar) p.st.sinar = null; } if (k === 'slow') p.st.slow = Math.max(p.st.slow, t); this.emit('efek', { p, k, t }); }
  kill(p, by, how, daftar) {
    if (p.dead) return; p.dead = true; p.hp = 0; p.respawn = this.mode?.jalur ? 4 + p.lv * 0.7 : RESPAWN; p.deaths++; p.streak = 0; p.input.fire = false; const k = by != null ? this.get(by) : null; if (k && !k.unit && k !== p) { k.kills++; k.streak++; if (k.local) { this.gainXp(k, 100 + p.lv * 12); if (k.mod.killheal && !k.dead) k.hp = Math.min(k.maxHp, k.hp + k.maxHp * k.mod.killheal); } }
    const bantu = []; for (const [id, t] of daftar ? daftar.map((i) => [i, this.t]) : p.bantu) { const q = this.planes.get(id); if (q && q !== k && this.t - t < 9 && q.team !== p.team) { q.assists++; bantu.push(q); if (q.local) this.gainXp(q, 45); } }
    this.kawan = this.kawan.filter((d) => d.o !== p); this.emit('death', { p, by: k || null, how, bantu, local: p.local });
  }
  /** pakai jurus ke-i. Mengembalikan true kalau jadi. */
  cast(p, i) {
    const s = p.sk[i]; if (!s || p.dead || this.over || p.cd[i] > 0 || p.st.jam > 0 || (i === 2 && p.lv < ULTI_LV)) return false;
    const T = p.gt && this.get(p.gt), q = T && !T.dead ? T : this.aim(p, 0.85, s.far ? 95 : 62), f = fwd(p); let pt; if (q) { const l = this.lead(p, q, 60); pt = [l.x, l.y, l.z]; } else { const d = this.sdf.cast(p.x, p.y, p.z, f.x, f.y - 0.12, f.z, 34, 0.2); pt = [p.x + f.x * d, p.y + (f.y - 0.12) * d, p.z + f.z * d]; }
    p.cd[i] = s.cd * (p.mod.cdr || 1) * (1 - 0.018 * (p.lv - 1)); this.jalankan(p, i, q ? q.id : null, pt, this.seq++, true); return true;
  }
  jalankan(p, i, qid, pt, no, local) { const s = p.sk[i]; if (!s || !SKILL[s.k]) return; if (!['halimun', 'asap', 'perisai', 'pulih', 'kilat'].includes(s.k)) { p.st.hal = null; p.seenT = this.t + 1.2; } this.emit('skill', { p, i, s, q: qid, pt, no, local }); SKILL[s.k](this, p, s, { q: qid && this.get(qid), pt: { x: pt[0], y: pt[1], z: pt[2] }, id: `${p.id}_${no}_` }); }
  fireMissile(p) {
    if (p.dead || p.st.jam > 0 || !p.locks?.length || p.ammoM < 1 || p.mslCd > 0) return false; p.mslCd = 0.6; p.seenT = this.t + 1.2;
    for (const id of p.locks) { if (p.ammoM < 1) break; p.ammoM--; this.addMissile({ id: `${this.prefix}${this.seq++}`, owner: p.id, target: id, lv: p.up.missile, side: p.ammoM % 2 ? 1 : -1, local: true }); }
    p.lockT = 0; p.locks = []; return true;
  }
  addMissile({ id, owner, target, lv, side, local, s, up = 0 }) {
    const p = this.planes.get(owner); if (!p) return; const g = fwd(p), c = Math.cos(p.yaw), n = Math.sin(p.yaw);
    const m = { id, owner, target, lv, side, local, jurus: !!s, s: s || MISSILE[lv], x: p.x + c * side * 0.9, y: p.y - 0.3, z: p.z - n * side * 0.9, dx: g.x + c * side * up, dy: g.y + up * 0.8, dz: g.z - n * side * up, v: p.speed + 6, t: 0, seen: new Set() }; const l = Math.hypot(m.dx, m.dy, m.dz); m.dx /= l; m.dy /= l; m.dz /= l;
    this.missiles.push(m); this.emit('missile', { m, p }); return m;
  }
  dropFlare(p) { if (p.dead || p.ammoF < 1 || p.flrCd > 0) return false; p.ammoF--; p.flrCd = 0.6; this.addFlares(p); this.emit('flare', { p, local: true }); return true; }
  addFlares(p) {
    const g = fwd(p), c = Math.cos(p.yaw), s = Math.sin(p.yaw);
    for (let i = 0; i < 8; i++) { const k = (i % 2 ? 1 : -1) * (4 + i * 1.1); this.flares.push({ x: p.x - g.x * 1.6, y: p.y - 0.4, z: p.z - g.z * 1.6, vx: g.x * p.speed * 0.45 + c * k, vy: 1.6 - i * 0.5 + g.y * 4, vz: g.z * p.speed * 0.45 - s * k, t: 1.9 + i * 0.09, by: p.id, id: this.seq++ }); }
    p.flareT = this.t;
  }
  stepMissiles(dt) {
    let w = 0;
    for (const m of this.missiles) {
      m.t += dt; m.v += (m.s.speed - m.v) * (1 - Math.exp(-2.6 * dt)); let q = m.decoy ? this.flares.find((f) => f.id === m.decoy) : m.target != null ? this.get(m.target) : null, end = null;
      if (!m.decoy && q && !q.dead && !q.unit && m.local) {
        if (q.flareT > this.t - 1.6 && !m.seen.has(q.flareT) && dist(m, q) < 42) { m.seen.add(q.flareT); if (this.rng() < q.flr.chance) { const f = this.flares.filter((f) => f.by === q.id); if (f.length) { m.decoy = f[(this.rng() * f.length) | 0].id; this.emit('decoy', { m, q }); } } }
        if ((q.st.suar > 0 || (q.st.hal && dist(m, q) > 10)) && !m.lepas) { m.lepas = true; m.target = null; this.emit('decoy', { m, q }); } if (q.mod.slip && !m.slip) { m.slip = 1; if (this.rng() < q.mod.slip) m.s = { ...m.s, turn: m.s.turn * 0.35 }; }
      }
      if (q && !q.dead && m.t > 0.2) {
        const d = dist(m, q), l = m.decoy ? q : this.lead(m, q, m.v); let x = l.x - m.x, y = l.y - m.y, z = l.z - m.z; const L = Math.hypot(x, y, z) || 1; x /= L; y /= L; z /= L;
        const c = clamp(x * m.dx + y * m.dy + z * m.dz, -1, 1), a = Math.acos(c), k = a < 1e-3 ? 1 : Math.min(1, m.s.turn * dt / a);
        if (c < -0.25 && m.t > 0.9) m.target = null;   // terlewat: tidak bisa mengejar lagi
        m.dx += (x - m.dx) * k; m.dy += (y - m.dy) * k; m.dz += (z - m.dz) * k; const n = Math.hypot(m.dx, m.dy, m.dz) || 1; m.dx /= n; m.dy /= n; m.dz /= n;
        if (d < Math.max((q.hit || 1.2) + 0.5, m.v * dt * 0.8)) end = m.decoy ? 'decoy' : 'hit';
      }
      const L = m.v * dt, f = this.sdf.cast(m.x, m.y, m.z, m.dx, m.dy, m.dz, L, 0.2); m.x += m.dx * f; m.y += m.dy * f; m.z += m.dz * f;
      if (!end && f < L - 1e-6 && m.t > 0.12) end = 'wall'; if (!end && m.t > (m.s.far ? 4.6 : 3.4)) end = 'out';
      if (end && (m.local || m.t > 5.2)) { if (end === 'hit' && m.local) { const o = this.planes.get(m.owner); if (o) this.deal(q, m.s.dmg, o, 'rudal', m.s); } this.emit('mend', { m, kind: end, local: m.local }); continue; }
      this.missiles[w++] = m;
    }
    this.missiles.length = w;
  }
  endMissile(id, kind, x, y, z) { const i = this.missiles.findIndex((m) => m.id === id); if (i < 0) return; const m = this.missiles[i]; Object.assign(m, { x, y, z }); this.missiles.splice(i, 1); this.emit('mend', { m, kind, local: false }); }
  incoming(p) { let d = 1e9, r = null; for (const m of this.missiles) if (m.target === p.id && !m.decoy) { const e = dist(m, p); if (e < d) { d = e; r = m; } } return r ? { m: r, d } : null; }
  /** jarak bebas ke depan, termasuk menara dan markas. this.halang = bangunan yang menghalangi */
  bebas(x, y, z, dx, dy, dz, L, r) {
    let f = this.sdf.cast(x, y, z, dx, dy, dz, L, r); this.halang = null; const h = Math.hypot(dx, dz); if (h < 0.1) return f;
    for (const u of this.units.values()) { if (u.dead || u.kind === 'tank') continue; const R = u.w + r, ax = u.x - x, az = u.z - z, k = (ax * dx + az * dz) / h; if (k < 0 || k > L * h + R) continue; const e = Math.hypot(ax - dx / h * k, az - dz / h * k); if (e > R) continue; const t = Math.max(0, (k - Math.sqrt(R * R - e * e)) / h); if (t < f && y + dy * t < u.h + r) { f = t; this.halang = u; } }
    return f;
  }
  score(team) { let s = 0; for (const p of this.planes.values()) if (p.team === team) s += p.kills; return s; }
  board() { return [...this.planes.values()].sort((a, b) => b.kills * 2 + b.assists - a.kills * 2 - a.assists || a.deaths - b.deaths || b.dealt - a.dealt); }
}
