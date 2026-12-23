// Perang jalur: gelombang tank, menara, dan markas. Dihitung di HP tuan rumah; HP lain mengikuti.
import { dist, fwd, wrap } from './world.js';
export const LANE = [-50, 0, 50], GEL = 24, JT = 25, JM = 25;
const T_HP = 420, SUDUT = 82;
export class Jalur {
  constructor(w) {
    this.w = w; this.gel = 0; this.tg = 5; this.bala = { A: 0, B: 0 }; this.seq = 1;
    for (const s of [-1, 1]) { const team = s < 0 ? 'A' : 'B'; LANE.forEach((z, l) => { for (const [n, x, hp] of [['l', 34, 2100], ['d', 64, 2500]]) this.unit({ id: `m${team}${l}${n}`, kind: 'menara', team, lane: l, dalam: n === 'd', x: s * x, y: 4.3, z: z + (s < 0 ? 5.8 : -5.8), hit: 2.7, w: 2.1, h: 7.6, hp, dmg: 62, range: JM, cdM: 0.95 }); }); this.unit({ id: `k${team}`, kind: 'markas', team, x: s * 95, y: 3.2, z: 0, hit: 5.4, w: 5.2, h: 6, hp: 4600, dmg: 75, range: JM, cdM: 0.8 }); }
    this.aturKebal();
  }
  unit(o) { const u = { unit: true, maxHp: o.hp, dead: false, yaw: o.team === 'A' ? -Math.PI / 2 : Math.PI / 2, pitch: 0, speed: 0, ay: 0, ap: 0, cd: 1 + (this.seq++ % 7) * 0.13, tgt: null, local: this.w.host, lv: 1, dmgK: 1, kills: 0, panas: 0, ...o }; u.ay = u.yaw; this.w.units.set(u.id, u); return u; }
  /** menara dalam kebal sampai menara luar di jalurnya jatuh; markas kebal sampai satu menara dalam jatuh */
  aturKebal() { const U = this.w.units; for (const t of 'AB') { let buka = false; for (let l = 0; l < 3; l++) { const a = U.get(`m${t}${l}l`), b = U.get(`m${t}${l}d`); b.kebal = !a.dead; if (b.dead) buka = true; } U.get('k' + t).kebal = !buka; } }
  /** waktu habis: menara terbanyak, lalu nyawa bangunan, lalu jatuhan */
  unggul() { const n = (t) => { let k = 0; for (const u of this.w.units.values()) if (u.team === t && u.kind !== 'tank' && !u.dead) k += 1 + u.hp / u.maxHp * 0.9; return k; }, a = n('A'), b = n('B'); if (Math.abs(a - b) > 0.02) return a > b ? 'A' : 'B'; const d = this.w.score('A') - this.w.score('B'); return d ? (d > 0 ? 'A' : 'B') : null; }
  menara(team) { let n = 0; for (const u of this.w.units.values()) if (u.kind === 'menara' && u.team === team && !u.dead) n++; return n; }
  tank(team, l, i, kuat) { const s = team === 'A' ? -1 : 1, k = 1 + this.gel * 0.05; return this.unit({ id: `t${this.gel}${team}${l}${i}`, kind: 'tank', team, lane: l, kuat, x: s * (SUDUT - i * 4), y: 0.9, z: LANE[l] + (i % 2 ? 1.2 : -1.2) * (kuat ? 0 : 1), hit: kuat ? 2.2 : 1.7, hp: Math.round(T_HP * k * (kuat ? 2.6 : 1)), dmg: (kuat ? 78 : 40) * (1 + this.gel * 0.03), range: 17, cdM: 1.7 }); }
  gelombang() { this.gel++; const U = this.w.units; for (const t of 'AB') for (let l = 0; l < 3; l++) { const lawan = U.get(`m${t === 'A' ? 'B' : 'A'}${l}d`), s = lawan.dead; for (let i = 0; i < 3; i++) this.tank(t, l, i, i === 0 && (s || this.gel % 4 === 0 || this.bala?.[t] > 0)); if (this.bala) this.bala[t]--; } this.w.emit('gelombang2', { n: this.gel }); }
  step(dt) {
    const w = this.w, U = w.units; if (w.over) return; if (w.host && (this.tg -= dt) <= 0) { this.tg = GEL; this.gelombang(); }
    const hidup = [...U.values()].filter((u) => !u.dead);
    for (const u of hidup) {
      u.cd -= dt; u.kena -= dt; if ((u.tc = (u.tc || 0) - dt) <= 0) { u.tc = 0.25; this.pilih(u, hidup); } const q = u.tgt && w.get(u.tgt); const ada = q && !q.dead;
      if (u.kind === 'tank') this.jalan(u, hidup, ada && q.unit, dt);
      if (ada) { const l = w.lead(u, q, 90), dx = l.x - u.x, dy = l.y - (u.y + 0.6), dz = l.z - u.z, a = Math.atan2(-dx, -dz), e = wrap(a - u.ay), k = 1 - Math.exp(-7 * dt); u.ay = wrap(u.ay + e * k); u.ap += (Math.atan2(dy, Math.hypot(dx, dz)) - u.ap) * k; if (u.cd <= 0 && Math.abs(e) < 0.3) { u.cd = u.cdM; this.tembak(u, q, l); } } else { u.ay = wrap(u.ay + wrap(u.yaw - u.ay) * Math.min(1, dt * 2)); u.ap *= 1 - Math.min(1, dt * 2); u.panas = 0; }
    }
    for (const p of w.planes.values()) if (p.local && !p.dead && p.hp < p.maxHp) { const k = U.get('k' + p.team); if (k && !k.dead && Math.hypot(p.x - k.x, p.z - k.z) < 22) p.hp = Math.min(p.maxHp, p.hp + p.maxHp * 0.11 * dt); }
    for (const u of hidup) if (u.kind === 'tank' && u.dead && (u.bk = (u.bk || 0) + dt) > 4) U.delete(u.id);
    for (const u of U.values()) if (u.dead && u.kind === 'tank' && (u.bk = (u.bk || 0) + dt) > 4) U.delete(u.id);
  }
  pilih(u, L) {
    const w = this.w; let b = null, m = 1e9; for (const q of L) if (q.team !== u.team && !q.dead && !q.kebal) { const d = Math.hypot(q.x - u.x, q.z - u.z) - (q.kind === 'tank' ? 0 : 3) ; if (d < (u.kind === 'tank' ? u.range : JT) && d < m) { m = d; b = q; } }
    if (!b || u.kind !== 'tank') { let mp = u.kind === 'tank' ? 15 : u.range, bp = null; for (const q of w.planes.values()) if (!q.dead && q.team !== u.team && q.shield <= 0 && !q.st.hal && !(q.zona >= 0 && q.seenT < w.t)) { const d = dist(u, q); if (d < mp && w.sdf.los({ x: u.x, y: u.y + 1.5, z: u.z }, q, 0.1)) { mp = d; bp = q; } } if (bp && (!b || bp.pukul === u.team && w.t - bp.pukulT < 3)) b = bp; }
    if (u.tgt !== (b?.id ?? null)) u.panas = 0; u.tgt = b ? b.id : null;
  }
  jalan(u, L, henti, dt) {
    const s = u.team === 'A' ? 1 : -1, w = this.w; let tx = s * SUDUT, tz = LANE[u.lane] + (u.id.at(-1) % 2 ? 1.2 : -1.2) * (u.kuat ? 0 : 1); if (Math.abs(u.x - s * SUDUT) < 3 || u.belok) { u.belok = true; tx = s * 84; tz = 0; }
    const dx = tx - u.x, dz = tz - u.z, d = Math.hypot(dx, dz); let v = henti || d < 2 ? 0 : 4.6; const yaw = Math.atan2(-dx, -dz); if (v) for (const q of L) if (q !== u && q.kind === 'tank' && q.team === u.team && !q.dead) { const ax = q.x - u.x, az = q.z - u.z, e = Math.hypot(ax, az); if (e < 3.6 && (ax * dx + az * dz) > e * d * 0.7) { v = 0; break; } }
    u.speed += (v - u.speed) * Math.min(1, dt * 3); if (d > 0.5) { u.yaw = wrap(u.yaw + wrap(yaw - u.yaw) * Math.min(1, dt * 2.5)); u.x += dx / d * u.speed * dt; u.z += dz / d * u.speed * dt; } if ((u.tn = (u.tn || 0) - dt) <= 0) { u.tn = 0.15; u.gy = 4 - w.sdf.cast(u.x, 4, u.z, 0, -1, 0, 6, 0.1); } u.y += ((u.gy ?? 0) + 0.85 - u.y) * Math.min(1, dt * 6);
  }
  tembak(u, q, l) {
    const w = this.w, c = Math.cos(u.ap), dx = -Math.sin(u.ay) * c, dy = Math.sin(u.ap), dz = -Math.cos(u.ay) * c, k = u.kind === 'tank' ? 2.6 : u.kind === 'menara' ? 2.4 : 4, y = u.y + (u.kind === 'tank' ? 0.25 : u.kind === 'menara' ? 1.6 : 2.4), x0 = u.x + dx * k, z0 = u.z + dz * k, y0 = y + dy * k, d = Math.hypot(l.x - x0, l.y - y0, l.z - z0) || 1;
    u.panas = q.unit ? 0 : Math.min(5, u.panas + 1); const dmg = u.dmg * (q.unit ? (u.kind === 'tank' ? (q.kind === 'tank' ? 1 : 1.9) : 1.15) : u.kind === 'tank' ? 0.55 : 1 + 0.14 * (u.panas - 1)); w.peluru(u, { x: x0, y: y0, z: z0, dx: (l.x - x0) / d, dy: (l.y - y0) / d, dz: (l.z - z0) / d, v: 88, t: 0.55, dmg, k: 0, turn: q.unit ? 0 : u.kind === 'tank' ? 0 : 2.6, tgt: q.id, tembus: q.unit, how: 'menara', w: { big: u.kind === 'tank' ? 1.4 : 2, s: u.kind === 'tank' ? 'tank' : 'menara' } });
  }
  damage(u, dmg, by) {
    if (u.dead || u.kebal || !this.w.host) return; const k = by != null && this.w.get(by); if (k && !k.unit) { k.pukul = u.team; k.pukulT = this.w.t; }
    if (u.kind !== 'tank') { dmg *= this.rapuh(); if (k && !k.unit && !this.dikawal(u)) { dmg *= 0.4; this.w.emit('lindung', { u, by: k }); } } u.hp -= dmg; u.kena = 0.2; this.w.emit('unithurt', { u, dmg, by: k }); if (u.hp <= 0) this.mati(u, by);
  }
  /** bangunan makin rapuh setelah menit ketiga, supaya pertandingan pasti selesai */
  rapuh() { return 1 + Math.max(0, this.w.t - 110) / 85; }
  /** ada tank penyerang di dekat bangunan? tanpa itu pelindungnya masih kuat */
  dikawal(u) { if (this.w.t > 330) return true; for (const q of this.w.units.values()) if (q.kind === 'tank' && !q.dead && q.team !== u.team && Math.abs(q.x - u.x) + Math.abs(q.z - u.z) < 34) return true; return false; }
  mati(u, by) {
    if (u.dead) return; const w = this.w; u.dead = true; u.hp = 0; u.speed = 0; const k = by != null ? w.get(by) : null, xp = u.kind === 'tank' ? 26 : 140;
    for (const p of w.planes.values()) if (p.local && p.team !== u.team && !p.dead) { const d = dist(p, u); if (p === k) w.gainXp(p, xp); else if (d < 46 || u.kind !== 'tank') w.gainXp(p, xp * 0.6); }
    if (k && !k.unit) { k.tank = (k.tank || 0) + (u.kind === 'tank'); k.bangunan = (k.bangunan || 0) + (u.kind !== 'tank'); } this.aturKebal(); if (u.kind === 'markas') w.menang = u.team === 'A' ? 'B' : 'A'; w.emit('unitmati', { u, by: k, local: w.host });
  }
  // ===== jaringan =====
  pack() { const o = []; for (const u of this.w.units.values()) if (!u.dead) o.push([u.id, Math.round(u.x * 10) / 10, Math.round(u.z * 10) / 10, Math.max(1, Math.round(u.hp)), u.kind === 'tank' ? (u.kuat ? 2 : 1) : 0]); return { g: this.gel, u: o }; }
  apply(d) {
    if (this.w.host || !Array.isArray(d?.u)) return; this.gel = d.g | 0; const ada = new Set();
    for (const a of d.u.slice(0, 120)) { if (!Array.isArray(a) || !Number.isFinite(a[1]) || !Number.isFinite(a[2]) || !Number.isFinite(a[3])) continue; let u = this.w.units.get(a[0]); if (!u && a[4]) { const m = /^t(\d+)([AB])([0-2])(\d)$/.exec(a[0]); if (!m) continue; u = this.tank(m[2], +m[3], +m[4], a[4] === 2); this.w.units.delete(u.id); u.id = a[0]; u.x = a[1]; u.z = a[2]; this.w.units.set(u.id, u); } if (!u || u.dead) continue; ada.add(u.id); u.hp = a[3]; u.maxHp = Math.max(u.maxHp, u.hp); if (u.kind === 'tank') { u.x += (a[1] - u.x) * 0.35; u.z += (a[2] - u.z) * 0.35; } }
    for (const u of this.w.units.values()) if (!u.dead && !ada.has(u.id) && u.kind === 'tank') u.dead = true;
  }
}
