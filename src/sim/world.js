// Simulasi pertempuran. Tidak bergantung ke Three.js supaya bisa dites di Node.
// Satuan: 1 = 10 cm. Hidung pesawat menghadap -Z saat yaw = 0.
import { JETS, GUN, MISSILE, FLARE, ARMOR, ENGINE } from './data.js';
export const RADIUS = 0.55, HIT_R = 0.78, BULLET_V = 78, RESPAWN = 3;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const wrap = (a) => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
export const fwd = (p) => { const c = Math.cos(p.pitch); return { x: -Math.sin(p.yaw) * c, y: Math.sin(p.pitch), z: -Math.cos(p.yaw) * c }; };
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);

export class World {
  constructor({ sdf, mode, rng = Math.random }) {
    this.sdf = sdf; this.mode = mode; this.rng = rng; this.t = 0; this.planes = new Map(); this.bullets = []; this.missiles = []; this.flares = [];
    this.cb = {}; this.seq = 1; this.prefix = 'l'; this.spawns = this.findSpawns(); this.over = false;
    this.pickups = this.findPickups().map((p, i) => ({ ...p, id: i, ready: true, t: 0 }));
  }
  on(e, f) { (this.cb[e] ||= []).push(f); return this; }
  emit(e, d) { const l = this.cb[e]; if (l) for (const f of l) f(d); }
  findSpawns() {
    const s = this.sdf, o = [], X = s.hx * 0.786, Z = s.hz * 0.765; for (let i = 0; i < 7; i++) for (let k = 0; k < 6; k++) for (const y of [12, 18]) { const x = X * (i / 3 - 1), z = Z * (k / 2.5 - 1); if (s.sample(x, y, z) > 3.4) o.push({ x, y, z }); }
    return o;
  }
  findPickups() {   // titik lapang yang rendah: memancing pemain terbang di antara mainan
    const s = this.sdf; return [[-0.24, 5, -0.35], [0.43, 5, 0.3], [-0.43, 7, 0.41], [0, 20, 0]].map(([a, y, b]) => { const x = a * s.hx, z = b * s.hz; while (s.sample(x, y, z) < 1.8 && y < s.H - 5) y += 0.7; return { x, y, z }; });
  }
  addPlane(o) {
    const j = JETS[o.jet] || JETS.elang, u = { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0, ...o.up }, k = ENGINE[u.engine].k;
    const p = { id: o.id, name: o.name, jet: o.jet, gunK: j.gunK || 1, auto: o.auto ?? 0, gt: null, gtB: 0, team: o.team ?? o.id, local: o.local !== false, bot: !!o.bot, acc: o.acc || {}, up: u, stealth: j.stealth || 1,
      speedN: j.speed * k, speedB: j.boost * k, turn: j.turn * (1 + (k - 1) * 0.6) * (o.turnK || 1), maxHp: Math.round(j.hp * ARMOR[u.armor].hp),
      gun: GUN[u.gun], msl: MISSILE[u.missile], flr: FLARE[u.flare], input: { x: 0, y: 0, boost: false, fire: false }, assist: o.assist ?? 0,
      kills: 0, deaths: 0, dealt: 0, dead: true, respawn: 0, x: 0, y: 15, z: 0, yaw: 0, pitch: 0, roll: 0, vy: 0, vp: 0, speed: 0 };
    this.planes.set(p.id, p); if (p.local) this.spawn(p); return p;
  }
  removePlane(id) { this.planes.delete(id); this.missiles = this.missiles.filter((m) => { if (m.owner === id) { this.emit('mend', { m, kind: 'gone', local: false }); return false; } return true; }); }
  enemies(p) { const o = []; for (const q of this.planes.values()) if (q !== p && !q.dead && q.team !== p.team) o.push(q); return o; }
  spawn(p, at) {
    let best = at;
    if (!best) {
      let bs = -1; for (const s of this.spawns) { let m = 60; for (const q of this.planes.values()) if (q !== p && !q.dead) m = Math.min(m, dist(s, q)); m += this.rng() * 8; if (m > bs) { bs = m; best = s; } }
      best = { ...best, yaw: Math.atan2(best.x, best.z) };
    }
    Object.assign(p, { x: best.x, y: best.y, z: best.z, yaw: best.yaw, pitch: 0, roll: 0, vy: 0, vp: 0, speed: p.speedN, hp: p.maxHp, dead: false, respawn: 0, shield: 2, heat: 0, hot: false, gunCd: 0, energy: 1, ammoM: p.msl.n, ammoF: p.flr.n, relM: 0, relF: 0, lock: null, lockT: 0, locks: [], gt: null, gtB: 0, crashCd: 0, mslCd: 0, flrCd: 0, lastBy: null, lastT: -99 });
    this.emit('spawn', { p });
  }
  step(dt) {
    this.t += dt;
    for (const p of this.planes.values()) {
      if (p.dead) { if (p.local && !this.over && (p.respawn -= dt) <= 0) this.spawn(p); continue; }
      if (p.local) this.fly(p, dt); else this.remote(p, dt);
      if (p.auto) this.gunLock(p, dt); this.weapons(p, dt);
    }
    this.stepBullets(dt); this.stepMissiles(dt);
    for (const f of this.flares) { f.t -= dt; f.vy -= 3.5 * dt; const k = 1 - 1.6 * dt; f.vx *= k; f.vz *= k; f.x += f.vx * dt; f.y = Math.max(0.2, f.y + f.vy * dt); f.z += f.vz * dt; }
    if (this.flares.length && this.flares[0].t <= 0) this.flares = this.flares.filter((f) => f.t > 0);
    for (const k of this.pickups) {
      if (!k.ready) { if ((k.t -= dt) <= 0) k.ready = true; continue; }
      for (const p of this.planes.values()) if (p.local && !p.dead && p.hp < p.maxHp && dist(p, k) < 1.9) { this.take(k.id, p); this.emit('pickup', { id: k.id, p, local: true }); break; }
    }
  }
  take(id, p) { const k = this.pickups[id]; if (!k) return; k.ready = false; k.t = 16; if (p?.local) p.hp = Math.min(p.maxHp, p.hp + 45); }
  fly(p, dt) {
    const s = this.sdf, i = p.input; let ix = clamp(i.x, -1, 1), iy = clamp(i.y, -1, 1); const f = fwd(p);
    if (p.assist) {   // bantuan terbang: belokkan halus menjauhi benda di depan
      const L = 4 + p.speed * 0.72, free = s.cast(p.x, p.y, p.z, f.x, f.y, f.z, L, 0.8);
      if (free < L) {
        const g = s.grad(p.x + f.x * free, p.y + f.y * free, p.z + f.z * free), w = Math.pow(1 - free / L, 0.75) * p.assist * (Math.abs(i.x) + Math.abs(i.y) > 0.5 ? 0.55 : 1), cy = Math.cos(p.yaw), sy = Math.sin(p.yaw);
        let r = g[0] * cy - g[2] * sy; if (Math.abs(r) + Math.abs(g[1]) < 0.25) r = p.dodge ||= this.rng() < 0.5 ? -1 : 1;
        ix = clamp(ix + r * w * 2.4, -1, 1); iy = clamp(iy + g[1] * w * 2.4, -1, 1);
      } else p.dodge = 0;
    }
    if (p.auto && p.gt && !p.bot) {   // auto lock: hidung ditarik pelan ke sasaran; tuas pemain tetap menang
      const q = this.planes.get(p.gt); if (q) { const l = this.lead(p, q, BULLET_V), x = l.x - p.x, y = l.y - p.y, z = l.z - p.z, m = 0.62 * p.auto * (1 - 0.6 * Math.min(1, Math.hypot(i.x, i.y))); ix = clamp(ix - clamp(wrap(Math.atan2(-x, -z) - p.yaw) * 2.6, -m, m), -1, 1); iy = clamp(iy + clamp((Math.atan2(y, Math.hypot(x, z)) - p.pitch) * 2.8, -m, m), -1, 1); }
    }
    const a = 1 - Math.exp(-7 * dt); p.vy += (-ix * p.turn - p.vy) * a; p.vp += (iy * p.turn * 0.82 - p.vp) * a;
    p.yaw = wrap(p.yaw + p.vy * dt); p.pitch = clamp(p.pitch + p.vp * dt, -1.25, 1.25);
    if (Math.abs(iy) < 0.08) p.pitch *= Math.exp(-0.55 * dt);
    p.roll += (clamp(p.vy / p.turn, -1, 1) * 1.18 - p.roll) * (1 - Math.exp(-6 * dt));
    const b = i.boost && p.energy > 0.02 && !p.tired; if (b) { p.energy = Math.max(0, p.energy - 0.3 * dt); if (p.energy <= 0.02) p.tired = true; } else { p.energy = Math.min(1, p.energy + 0.17 * dt); if (p.energy > 0.25) p.tired = false; }
    p.boosting = b; const v = (b ? p.speedB : p.speedN) * (i.slow ? 0.72 : 1) - Math.sin(p.pitch) * 2.2 - Math.abs(p.vy) * 1.1; p.speed += (v - p.speed) * (1 - Math.exp(-(b ? 3 : 1.6) * dt));
    const g = fwd(p); p.x += g.x * p.speed * dt; p.y += g.y * p.speed * dt; p.z += g.z * p.speed * dt; p.crashCd -= dt; p.shield -= dt;
    const d = s.sample(p.x, p.y, p.z);
    if (d < RADIUS) {
      const n = s.grad(p.x, p.y, p.z), into = g.x * n[0] + g.y * n[1] + g.z * n[2]; p.x += n[0] * (RADIUS - d + 0.02); p.y += n[1] * (RADIUS - d + 0.02); p.z += n[2] * (RADIUS - d + 0.02);
      p.x = clamp(p.x, -s.hx + 0.6, s.hx - 0.6); p.y = clamp(p.y, 0.5, s.H - 0.6); p.z = clamp(p.z, -s.hz + 0.6, s.hz - 0.6);
      if (into < 0) {
        const k = -1.25 * into, x = g.x + n[0] * k, y = g.y + n[1] * k, z = g.z + n[2] * k; if (Math.hypot(x, z) > 0.05) p.yaw = Math.atan2(-x, -z); p.pitch = clamp(Math.atan2(y, Math.hypot(x, z)), -1.1, 1.1);
        if (p.crashCd <= 0 && into < -0.12) { p.crashCd = 0.6; p.speed *= 0.65; const dmg = 5 + 17 * -into * (p.bot ? 0.45 : 0.8); this.emit('crash', { p, n, dmg }); this.damage(p, dmg, null, 'nabrak'); }
      }
    }
  }
  remote(p, dt) {   // pesawat pemain lain: perkiraan posisi + koreksi halus dari jaringan
    const g = fwd(p); p.x += g.x * p.speed * dt; p.y += g.y * p.speed * dt; p.z += g.z * p.speed * dt; p.shield -= dt;
    const n = p.net; if (!n) return; n.age += dt; const h = { x: -Math.sin(n.yaw) * Math.cos(n.pitch), y: Math.sin(n.pitch), z: -Math.cos(n.yaw) * Math.cos(n.pitch) }, a = 1 - Math.exp(-9 * dt), e = Math.min(n.age, 0.4) * n.speed;
    const tx = n.x + h.x * e, ty = n.y + h.y * e, tz = n.z + h.z * e; if (Math.hypot(tx - p.x, ty - p.y, tz - p.z) > 9) { p.x = tx; p.y = ty; p.z = tz; }
    p.x += (tx - p.x) * a; p.y += (ty - p.y) * a; p.z += (tz - p.z) * a; p.yaw = wrap(p.yaw + wrap(n.yaw - p.yaw) * a); p.pitch += (n.pitch - p.pitch) * a; p.roll += (n.roll - p.roll) * a; p.speed = n.speed;
  }
  /** sasaran terbaik dalam kerucut */
  aim(p, cone, range, skip) {
    const f = fwd(p); let b = null, bs = 1e9;
    for (const q of this.enemies(p)) { const d = dist(p, q); if (d > range || skip?.includes(q.id)) continue; const c = ((q.x - p.x) * f.x + (q.y - p.y) * f.y + (q.z - p.z) * f.z) / d, a = Math.acos(clamp(c, -1, 1)); if (a > cone) continue; const s = a * 30 + d; if (s < bs) { bs = s; b = q; } }
    return b;
  }
  /** auto lock kanon: kunci lawan yang terlihat di depan, tahan selama masih di depan dan tidak terhalang */
  gunLock(p, dt) {
    const F = fwd(p), R = 44, A = 0.3 + 0.18 * p.auto, sees = (q, a, r) => { const d = dist(p, q); return d < r && ((q.x - p.x) * F.x + (q.y - p.y) * F.y + (q.z - p.z) * F.z) / d > Math.cos(d < 7 ? a + 0.25 : a) && this.sdf.los(p, q); };
    let q = p.gt && this.planes.get(p.gt); if (q && (q.dead || !sees(q, A * 1.3, R * 1.1))) { if (q.dead || (p.gtB += dt) > 0.3) { p.gt = null; q = null; } } else p.gtB = 0;
    const n = this.aim(p, A, R); if (n && n !== q && this.sdf.los(p, n)) { const s = (k) => { const d = dist(p, k); return Math.acos(clamp(((k.x - p.x) * F.x + (k.y - p.y) * F.y + (k.z - p.z) * F.z) / d, -1, 1)) * 30 + d; }; if (!q || s(n) < s(q) - 9) { p.gt = n.id; p.gtB = 0; } }
  }
  lead(p, q, v) { const d = dist(p, q), t = d / v, g = fwd(q); return { x: q.x + g.x * q.speed * t, y: q.y + g.y * q.speed * t, z: q.z + g.z * q.speed * t }; }
  weapons(p, dt) {
    p.gunCd -= dt; p.heat = Math.max(0, p.heat - p.gun.cool * dt * (p.input.fire && !p.hot ? 0.25 : 1)); if (p.hot && p.heat < 0.25) p.hot = false;
    if (p.input.fire && !p.hot) while (p.gunCd <= 0) { p.gunCd = Math.max(p.gunCd, -dt) + 1 / p.gun.rate; this.shoot(p); if ((p.heat += 0.026) >= 1) { p.hot = true; break; } }
    if (!p.local) return;
    p.mslCd -= dt; p.flrCd -= dt; const m = p.msl, f = p.flr;
    if (p.ammoM < m.n && (p.relM += dt) > m.reload) { p.relM = 0; p.ammoM++; } if (p.ammoF < f.n && (p.relF += dt) > f.reload) { p.relF = 0; p.ammoF++; }
    // penguncian
    if (!m.n) return; let q = p.lock && this.planes.get(p.lock); const F = fwd(p);
    const ok = (q) => { if (!q || q.dead) return false; const d = dist(p, q); return d < m.range * 1.08 && ((q.x - p.x) * F.x + (q.y - p.y) * F.y + (q.z - p.z) * F.z) / d > Math.cos(m.cone * 1.25) && this.sdf.los(p, q); };
    if (!ok(q)) { q = this.aim(p, m.cone, m.range); if (q && !this.sdf.los(p, q)) q = null; p.lockT = 0; p.lock = q ? q.id : null; }
    if (q) p.lockT = Math.min(1, p.lockT + dt / (m.lock * q.stealth)); p.locks = [];
    if (p.lockT >= 1) { p.locks.push(p.lock); if (m.multi > 1) { const r = this.aim(p, m.cone, m.range, p.locks); if (r && this.sdf.los(p, r)) p.locks.push(r.id); } }
  }
  shoot(p) {
    const g = fwd(p); let x = g.x, y = g.y, z = g.z; const T = p.auto && p.gt ? this.planes.get(p.gt) : null, q = T && !T.dead ? T : this.aim(p, p.bot ? 0.13 : 0.15, 36);
    if (q) { const l = this.lead(p, q, BULLET_V), L = dist(p, l), k = T ? 0.8 + 0.18 * p.auto : p.bot ? 0.9 : 0.8; x += ((l.x - p.x) / L - x) * k; y += ((l.y - p.y) / L - y) * k; z += ((l.z - p.z) / L - z) * k; }
    const e = 0.011 + (p.aimErr || 0); x += (this.rng() - 0.5) * 2 * e; y += (this.rng() - 0.5) * 2 * e; z += (this.rng() - 0.5) * 2 * e; const l = Math.hypot(x, y, z);
    const b = { x: p.x + g.x * 0.8, y: p.y + g.y * 0.8, z: p.z + g.z * 0.8, dx: x / l, dy: y / l, dz: z / l, t: 0.62, o: p }; this.bullets.push(b); this.emit('shot', { p, b });
  }
  stepBullets(dt) {
    const s = this.sdf, L = BULLET_V * dt; let w = 0;
    for (const b of this.bullets) {
      let alive = (b.t -= dt) > 0;
      if (alive) {
        for (const q of this.planes.values()) {
          if (q === b.o || q.dead || q.team === b.o.team) continue;
          const rx = q.x - b.x, ry = q.y - b.y, rz = q.z - b.z, k = clamp(rx * b.dx + ry * b.dy + rz * b.dz, 0, L), d = Math.hypot(rx - b.dx * k, ry - b.dy * k, rz - b.dz * k);
          if (d < HIT_R) { alive = false; this.emit('hit', { q, by: b.o, x: b.x + b.dx * k, y: b.y + b.dy * k, z: b.z + b.dz * k }); if (b.o.local) this.deal(q, b.o.gun.dmg * b.o.gunK, b.o, 'kanon'); break; }
        }
        if (alive) { const f = s.cast(b.x, b.y, b.z, b.dx, b.dy, b.dz, L, 0.22); b.x += b.dx * f; b.y += b.dy * f; b.z += b.dz * f; if (f < L - 1e-6) { alive = false; this.emit('spark', { x: b.x, y: b.y, z: b.z, n: s.grad(b.x, b.y, b.z) }); } }
      }
      if (alive) this.bullets[w++] = b;
    }
    this.bullets.length = w;
  }
  /** kerusakan dari penembak lokal; korban lokal langsung kena, korban jauh lewat jaringan */
  deal(q, dmg, by, how) { by.dealt += dmg; if (q.local) this.damage(q, dmg, by.id, how); else this.emit('netdmg', { to: q.id, dmg, by: by.id, how }); }
  damage(p, dmg, by, how) {
    if (p.dead || (p.shield > 0 && how !== 'nabrak') || this.over) return; p.hp -= dmg; if (by != null) { p.lastBy = by; p.lastT = this.t; p.lastHow = how; } this.emit('hurt', { p, dmg, by });
    if (p.hp <= 0) { const k = by ?? (this.t - p.lastT < 8 ? p.lastBy : null); this.kill(p, k, by == null && k != null ? p.lastHow : how); }
  }
  kill(p, by, how) {
    if (p.dead) return; p.dead = true; p.hp = 0; p.respawn = RESPAWN; p.deaths++; p.input.fire = false; const k = by != null && this.planes.get(by); if (k && k !== p) k.kills++;
    this.emit('death', { p, by: k || null, how, local: p.local });
  }
  fireMissile(p) {
    if (p.dead || !p.locks?.length || p.ammoM < 1 || p.mslCd > 0) return false; p.mslCd = 0.7;
    for (const id of p.locks) { if (p.ammoM < 1) break; p.ammoM--; this.addMissile({ id: `${this.prefix}${this.seq++}`, owner: p.id, target: id, lv: p.up.missile, side: p.ammoM % 2 ? 1 : -1, local: true }); }
    p.lockT = 0; p.locks = []; return true;
  }
  addMissile({ id, owner, target, lv, side, local }) {
    const p = this.planes.get(owner); if (!p) return; const g = fwd(p), c = Math.cos(p.yaw), s = Math.sin(p.yaw);
    const m = { id, owner, target, lv, side, local, s: MISSILE[lv], x: p.x + c * side * 0.35, y: p.y - 0.18, z: p.z - s * side * 0.35, dx: g.x, dy: g.y, dz: g.z, v: p.speed + 3, t: 0, seen: new Set() };
    this.missiles.push(m); this.emit('missile', { m, p }); return m;
  }
  dropFlare(p) {
    if (p.dead || p.ammoF < 1 || p.flrCd > 0) return false; p.ammoF--; p.flrCd = 0.6; this.addFlares(p); this.emit('flare', { p, local: true }); return true;
  }
  addFlares(p) {
    const g = fwd(p), c = Math.cos(p.yaw), s = Math.sin(p.yaw);
    for (let i = 0; i < 6; i++) { const k = (i % 2 ? 1 : -1) * (2.5 + i * 0.7); this.flares.push({ x: p.x - g.x, y: p.y - 0.2, z: p.z - g.z, vx: g.x * p.speed * 0.45 + c * k, vy: 0.8 - i * 0.35 + g.y * 3, vz: g.z * p.speed * 0.45 - s * k, t: 1.9 + i * 0.09, by: p.id, id: this.seq++ }); }
    p.flareT = this.t;
  }
  stepMissiles(dt) {
    let w = 0;
    for (const m of this.missiles) {
      m.t += dt; m.v += (m.s.speed - m.v) * (1 - Math.exp(-3 * dt)); let q = m.decoy ? this.flares.find((f) => f.id === m.decoy) : this.planes.get(m.target), end = null;
      if (!m.decoy && q && !q.dead && m.local && q.flareT > this.t - 1.6 && !m.seen.has(q.flareT) && dist(m, q) < 26) { m.seen.add(q.flareT); if (this.rng() < q.flr.chance) { const f = this.flares.filter((f) => f.by === q.id); if (f.length) { m.decoy = f[(this.rng() * f.length) | 0].id; this.emit('decoy', { m, q }); } } }
      if (q && !q.dead && m.t > 0.18) {
        const d = dist(m, q), l = m.decoy ? q : this.lead(m, q, m.v); let x = l.x - m.x, y = l.y - m.y, z = l.z - m.z; const L = Math.hypot(x, y, z) || 1; x /= L; y /= L; z /= L;
        const c = clamp(x * m.dx + y * m.dy + z * m.dz, -1, 1), a = Math.acos(c), k = a < 1e-3 ? 1 : Math.min(1, m.s.turn * dt / a);
        if (c < -0.25 && m.t > 0.6) m.target = null;   // terlewat: tidak bisa mengejar lagi
        m.dx += (x - m.dx) * k; m.dy += (y - m.dy) * k; m.dz += (z - m.dz) * k; const n = Math.hypot(m.dx, m.dy, m.dz) || 1; m.dx /= n; m.dy /= n; m.dz /= n;
        if (d < Math.max(1.0, m.v * dt * 0.8)) end = m.decoy ? 'decoy' : 'hit';
      }
      const L = m.v * dt, f = this.sdf.cast(m.x, m.y, m.z, m.dx, m.dy, m.dz, L, 0.24); m.x += m.dx * f; m.y += m.dy * f; m.z += m.dz * f;
      if (!end && f < L - 1e-6 && m.t > 0.1) end = 'wall'; if (!end && m.t > 4.6) end = 'out';
      if (end && (m.local || m.t > 5.2)) { if (end === 'hit' && m.local) { const o = this.planes.get(m.owner); if (o) this.deal(q, m.s.dmg, o, 'rudal'); } this.emit('mend', { m, kind: end, local: m.local }); continue; }
      this.missiles[w++] = m;
    }
    this.missiles.length = w;
  }
  endMissile(id, kind, x, y, z) { const i = this.missiles.findIndex((m) => m.id === id); if (i < 0) return; const m = this.missiles[i]; Object.assign(m, { x, y, z }); this.missiles.splice(i, 1); this.emit('mend', { m, kind, local: false }); }
  incoming(p) { let d = 1e9, r = null; for (const m of this.missiles) if (m.target === p.id && !m.decoy) { const e = dist(m, p); if (e < d) { d = e; r = m; } } return r ? { m: r, d } : null; }
  score(team) { let s = 0; for (const p of this.planes.values()) if (p.team === team) s += p.kills; return s; }
  board() { return [...this.planes.values()].sort((a, b) => b.kills - a.kills || a.deaths - b.deaths || b.dealt - a.dealt); }
}
