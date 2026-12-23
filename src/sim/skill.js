// Jurus pesawat. Tiap fungsi dijalankan di semua HP; luka hanya dihitung di HP pemilik jurus (p.local).
import { fwd, dist, wrap } from './world.js';
const kw = (w, p, r) => { const o = []; for (const q of w.planes.values()) if (!q.dead && q.team === p.team && (q === p || dist(p, q) < r)) o.push(q); return o; };
export const SKILL = {
  /** rudal pengejar: n buah, sebar = bagi ke banyak lawan, any = tidak harus di depan */
  salvo(w, p, s, c) {
    const f = fwd(p), R = s.far ? 95 : 64; let L = c.q ? [c.q] : []; if (s.sebar) { L = w.sasaran(p).filter((q) => { const d = dist(p, q); return d < R && w.terlihat(p, q) && (s.any || ((q.x - p.x) * f.x + (q.y - p.y) * f.y + (q.z - p.z) * f.z) / d > -0.1); }).sort((a, b) => (a.unit ? 40 : 0) + dist(p, a) - (b.unit ? 40 : 0) - dist(p, b)).slice(0, 6); }
    const S = { kind: 'ir', speed: s.far ? 62 : 54, turn: 2.9, dmg: s.dmg, bld: s.bld, far: s.far, lock: 1 }; for (let i = 0; i < s.n; i++) w.later(i * 0.085, () => { if (!p.dead) w.addMissile({ id: c.id + i, owner: p.id, target: L.length ? L[i % L.length].id : null, lv: 1, side: i % 2 ? 1 : -1, local: p.local, s: S, up: 0.22 + (i % 3) * 0.12 }); });
  },
  roket(w, p, s, c) { for (let i = 0; i < s.n; i++) w.later(i * (s.n > 10 ? 0.075 : 0.06), () => { if (p.dead) return; const a = w.arah(p, 92, 0.022), b = i % 2 ? 1 : -1; w.peluru(p, { x: p.x + Math.cos(p.yaw) * b * 0.9 + a.x, y: p.y - 0.3 + a.y, z: p.z - Math.sin(p.yaw) * b * 0.9 + a.z, dx: a.x, dy: a.y, dz: a.z, v: 92, t: 0.72, dmg: s.dmg, r: s.r, k: 4, bld: 1.3, how: 'roket', roket: 1 }); }); },
  bom(w, p, s, c) {
    for (let i = 0; i < s.n; i++) w.later(i * 0.16, () => { if (p.dead) return; const f = fwd(p), g = 26, q = c.q && !c.q.dead ? c.q : null, h = Math.max(1, p.y - (q ? q.y : 0.5)), t = Math.sqrt(2 * h / g) + 0.15; let vx = f.x * p.speed * 0.8, vz = f.z * p.speed * 0.8;
      if (q) { const l = w.lead(p, q, dist(p, q) / t), j = s.n > 2 ? (i - (s.n - 1) / 2) * 1.5 : 0; vx = (l.x + f.x * j - p.x) / t; vz = (l.z + f.z * j - p.z) / t; const v = Math.hypot(vx, vz), m = 46; if (v > m) { vx *= m / v; vz *= m / v; } } w.boms.push({ x: p.x, y: p.y - 0.7, z: p.z, vx, vy: Math.min(0, f.y * p.speed * 0.4), vz, t: 0, o: p, s, g }); w.emit('bomlepas', { p }); });
  },
  perisai(w, p, s) { for (const q of s.r ? kw(w, p, s.r) : [p]) { q.st.per = Math.max(q.st.per, s.v * (1 + 0.06 * (p.lv - 1))); q.st.perT = s.t; } if (s.heal && p.local) p.hp = Math.min(p.maxHp, p.hp + p.maxHp * s.heal); },
  pulih(w, p, s) { for (const q of kw(w, p, s.r)) { if (q.local) q.hp = Math.min(q.maxHp, q.hp + s.v * (1 + 0.06 * (p.lv - 1))); w.emit('pulih', { p: q }); } },
  halimun(w, p, s) { p.st.hal = { t: s.t, sp: s.sp || 1, amb: s.amb }; p.seenT = 0; },
  kilat(w, p, s) { p.st.kilat = { t: s.t, sp: s.sp, hit: s.hit ? s.hit : 0, done: new Set() }; p.st.kebal = Math.max(p.st.kebal, s.t + 0.15); p.st.slow = 0; },
  emp(w, p, s) { w.emit('gelombang', { p, r: s.r, siren: s.siren }); if (!p.local) return; for (const q of w.sasaran(p)) if (dist(p, q) < s.r + q.hit * 0.5) w.deal(q, s.dmg, p, 'jurus', { efek: [s.siren ? 'slow' : 'jam', s.t] }); },
  sinar(w, p, s) { p.st.sinar = { t: s.t, dps: s.dps, len: s.len, n: 0 }; },
  rel(w, p, s) { const a = w.arah(p, 900, 0); w.kilatan(p, a, s.len, s.dmg, { pierce: 1, exec: s.exec, c: 'bfe6ff', besar: 1, s: 'rel' }, 'jurus'); },
  amuk(w, p, s) { p.st.amuk = { t: s.t, rate: s.rate, dmg: s.dmg, sp: s.sp, turn: s.turn, brrt: s.brrt }; p.hot = false; p.heat = 0; },
  asap(w, p, s) { const a = { x: p.x, y: Math.max(4, p.y), z: p.z, r: s.r, t: s.t, sem: 1 }; w.asap.push(a); w.emit('asap', { a }); },
  ranjau(w, p, s) { const f = fwd(p); for (let i = 0; i < s.n; i++) w.ranjau.push({ x: p.x - f.x * (3 + i * 3.4), y: p.y + (i % 2 ? 1.4 : -1), z: p.z - f.z * (3 + i * 3.4), t: 26, arm: 0.8, o: p, s }); },
  kawan(w, p, s) { w.kawan = w.kawan.filter((k) => k.o !== p); for (let i = 0; i < s.n; i++) w.kawan.push({ o: p, i, n: s.n, t: s.t, dmg: s.dmg, cd: i * 0.12, x: p.x, y: p.y, z: p.z, yaw: p.yaw }); },
  artileri(w, p, s, c) {
    const q = c.q; let x = c.pt.x, z = c.pt.z; for (let i = 0; i < s.n; i++) w.later(i * (s.n > 5 ? 0.17 : 0.3), () => { if (q && !q.dead) { x += (q.x - x) * 0.6; z += (q.z - z) * 0.6; } const a = w.rng() * 6.28, r = Math.sqrt(w.rng()) * s.r, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r, y = q && !q.dead && !q.unit ? q.y : null, H = w.sdf.H - 1, g = H - w.sdf.cast(X, H, Z, 0, -1, 0, H, 0.1); w.jatuh.push({ x: X, y: y ?? g, z: Z, t: s.jeda, T: s.jeda, r: 6, dmg: s.dmg, o: p }); });
  },
  radar(w, p, s) { w.tanda[p.team] = { t: w.t + s.t, amp: s.amp }; },
  /** kobra: melompat ke ekor lawan; tanpa lawan, berbalik arah */
  manuver(w, p, s, c) {
    p.st.kebal = Math.max(p.st.kebal, 0.7); if (!p.local) return; for (const m of w.missiles) if (m.target === p.id) m.target = null; const q = c.q && !c.q.unit && dist(p, c.q) < s.r ? c.q : null; w.emit('manuver', { p, x: p.x, y: p.y, z: p.z });
    if (q) { const f = fwd(q); for (const k of [9, 6.5, 4.5]) { const x = q.x - f.x * k, y = Math.max(2.5, q.y - f.y * k + 0.8), z = q.z - f.z * k; if (w.sdf.sample(x, y, z) > p.rad + 0.3) { Object.assign(p, { x, y, z, yaw: q.yaw, pitch: q.pitch * 0.6, speed: p.speedN, gt: q.id }); p.lompat = true; return; } } }
    p.yaw = wrap(p.yaw + Math.PI); p.pitch = 0.1; p.lompat = true;
  },
  suar(w, p, s) { p.st.suar = s.t; p.flareT = w.t; for (let i = 0; i < 3; i++) w.later(i * 0.22, () => p.dead || w.addFlares(p)); if (p.local) p.hp = Math.min(p.maxHp, p.hp + s.v); },
  hover(w, p, s) { p.st.hover = { t: s.t, amp: s.amp, arm: s.arm }; },
};
export function stepStatus(w, p, dt) {
  const S = p.st; for (const k of ['kebal', 'jam', 'slow', 'amb', 'suar']) if (S[k] > 0) S[k] -= dt; if (S.perT > 0 && (S.perT -= dt) <= 0) S.per = 0;
  if (S.amuk && (S.amuk.t -= dt) <= 0) S.amuk = null; if (S.hover && (S.hover.t -= dt) <= 0) S.hover = null; if (S.hal) { const a = S.hal.amb; if ((S.hal.t -= dt) <= 0) S.hal = null; else if (a) { S.amb = 2.5; S.ambK = a; } }
  if (S.kilat) { const K = S.kilat; if (K.hit && p.local) for (const q of w.sasaran(p)) if (!K.done.has(q) && dist(p, q) < q.hit + 2.2) { K.done.add(q); w.deal(q, K.hit, p, 'jurus'); w.emit('hit', { q, by: p, x: q.x, y: q.y, z: q.z }); } if ((K.t -= dt) <= 0) S.kilat = null; }
  if (S.sinar) { const s = S.sinar; if ((s.t -= dt) <= 0) S.sinar = null; else { const a = w.arah(p, 900, 0), L = w.sdf.cast(p.x, p.y, p.z, a.x, a.y, a.z, s.len, 0.1); s.dir = a; let end = L; p.seenT = w.t + 1; if ((s.n -= dt) <= 0) { s.n = 0.1; s.hit = null; for (const q of w.sasaran(p)) { const x = q.x - p.x, y = q.y - p.y, z = q.z - p.z, k = Math.max(0, Math.min(L, x * a.x + y * a.y + z * a.z)); if (Math.hypot(x - a.x * k, y - a.y * k, z - a.z * k) < q.hit + 0.6 && k < end) { end = k; s.hit = q; } } if (s.hit && p.local) w.deal(s.hit, s.dps * 0.1, p, 'jurus'); s.end = end; } s.end = Math.min(s.end ?? L, L); } }
  if (p.mod.aura && p.local === true) for (const q of w.planes.values()) if (q !== p && q.team === p.team && !q.dead && q.local && dist(p, q) < 24) q.hp = Math.min(q.maxHp, q.hp + p.mod.aura * dt);
}
export function stepEfek(w, dt) {
  let n = 0; for (const b of w.boms) { b.t += dt; b.vy -= b.g * dt; const v = Math.hypot(b.vx, b.vy, b.vz), L = v * dt, f = w.sdf.cast(b.x, b.y, b.z, b.vx / v, b.vy / v, b.vz / v, L, 0.25); b.x += b.vx / v * f; b.y += b.vy / v * f; b.z += b.vz / v * f; let end = f < L - 1e-6 || b.t > 5; if (!end) for (const q of w.sasaran(b.o)) if (dist(b, q) < q.hit + 0.9) { end = true; break; } if (end) w.ledak(b.x, b.y, b.z, b.s.r, b.s.dmg, b.o, 'bom', { bld: 1.15, besar: b.s.r > 5 }); else w.boms[n++] = b; } w.boms.length = n;
  n = 0; for (const j of w.jatuh) { if ((j.t -= dt) <= 0) w.ledak(j.x, j.y, j.z, j.r, j.dmg, j.o, 'artileri', { besar: 1, bld: 1.1 }); else w.jatuh[n++] = j; } w.jatuh.length = n;
  n = 0; for (const r of w.ranjau) { r.t -= dt; r.arm -= dt; let end = r.t <= 0; if (!end && r.arm <= 0) for (const q of w.enemies(r.o)) { const d = dist(r, q); if (d < 15 && d > 0.1) { r.x += (q.x - r.x) / d * 7 * dt; r.y += (q.y - r.y) / d * 7 * dt; r.z += (q.z - r.z) / d * 7 * dt; } if (d < q.hit + 1.6) { end = true; w.ledak(r.x, r.y, r.z, r.s.r, r.s.dmg, r.o, 'ranjau', { efek: ['slow', 1.4] }); break; } } if (!end) w.ranjau[n++] = r; } w.ranjau.length = n;
  n = 0; for (const k of w.kawan) { const p = k.o; if ((k.t -= dt) <= 0 || p.dead) continue; const a = w.t * 1.6 + k.i * 6.283 / k.n, c = Math.cos(p.yaw), s = Math.sin(p.yaw), sx = Math.cos(a) * 3.4, sy = 1 + Math.sin(a) * 1.3, tx = p.x + c * sx + s * 1.6, ty = p.y + sy, tz = p.z - s * sx + c * 1.6, e = 1 - Math.exp(-7 * dt); k.x += (tx - k.x) * e; k.y += (ty - k.y) * e; k.z += (tz - k.z) * e; k.yaw = p.yaw;
    if ((k.cd -= dt) <= 0) { k.cd = 0.34; let b = null, m = 42; for (const q of w.sasaran(p)) { const d = dist(k, q) + (q.unit ? 12 : 0); if (d < m && w.terlihat(p, q) && w.sdf.los(k, q, 0.1)) { m = d; b = q; } } if (b) { const l = w.lead(k, b, 125), d = dist(k, l) || 1; w.peluru(p, { x: k.x, y: k.y, z: k.z, dx: (l.x - k.x) / d, dy: (l.y - k.y) / d, dz: (l.z - k.z) / d, v: 125, t: 0.36, dmg: k.dmg, k: 0, how: 'kanon', kecil: 1 }); } } w.kawan[n++] = k; } w.kawan.length = n;
}
