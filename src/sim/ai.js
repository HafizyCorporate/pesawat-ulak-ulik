// Otak pilot AI: pilih tugas (jaga jalur, serang menara, berburu, mundur), hindari benda, tembak, pakai jurus.
import { fwd, dist } from './world.js';
import { LEVELS } from './data.js';
import { LANE } from './units.js';
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), TIK = 0.11;
const DIRS = []; for (const r of [0.35, 0.75, 1.25]) for (let i = 0; i < 8; i++) DIRS.push([Math.cos(i * Math.PI / 4) * r, Math.sin(i * Math.PI / 4) * r]);
export class Bot {
  constructor(world, plane, level = 'sedang', no = 0) {
    this.w = world; this.p = plane; this.l = LEVELS[level]; plane.aimErr = this.l.err; if (!plane.mentor) plane.dmgK = this.l.dmg; this.t = world.rng() * TIK; this.lane = no % 3; this.no = no; this.tj = world.rng() * 0.5;
    Object.assign(this, { blind: 0, burst: 0, jink: 0, warn: 0, mt: 2, dir: null, stale: 0, ext: 0, pulang: false, q: null });
  }
  update(dt) {
    const { w, p, l } = this, R = w.rng; if (p.dead) { this.q = null; this.warn = 0; this.pulang = false; if (w.jalur && R() < dt * 0.05) this.lane = (R() * 3) | 0; return; }
    const i = p.input, inc = w.incoming(p); this.inc = inc;
    if (inc) { if ((this.warn += dt) > l.react && inc.d < 30 && this.tried !== inc.m.id) { this.tried = inc.m.id; if (R() < l.flare) w.dropFlare(p); } } else { this.warn = 0; this.tried = null; }
    if (p.lastT > w.t - 0.1 && this.jink <= 0 && R() < 0.08) { this.jink = 0.8 + R() * 0.7; this.jx = R() < 0.5 ? -1 : 1; this.jy = R() - 0.4; } this.jink -= dt;
    if ((this.t -= dt) <= 0) { this.t += TIK; this.pikir(); }
    if (this.dir) { const d = this.dir, ey = wrap(Math.atan2(-d[0], -d[2]) - p.yaw), ep = Math.asin(clamp(d[1], -1, 1)) - p.pitch, bahaya = this.free < 0.6, k = bahaya ? 1 : l.turn; i.x = clamp(-ey * 2.6, -k, k); i.y = clamp(ep * 3, -k, k); if (this.jink > 0 && !bahaya) { i.x = clamp(i.x + this.jx * 0.8, -k, k); i.y = clamp(i.y + this.jy * 0.8, -k, k); } }
    const q = this.q; let fire = false; this.burst -= dt; i.slow = false; this.c = 0;
    if (q && !q.dead) {
      const a = w.lead(p, q, p.gun.v || 900), f = fwd(p), L = dist(p, a) || 1, c = ((a.x - p.x) * f.x + (a.y - p.y) * f.y + (a.z - p.z) * f.z) / L; this.c = c; this.L = L;
      if (this.see) { i.slow = this.ext <= 0 && ((L < 20 && c < 0.75) || (q.unit && L < 30)); if (L < p.gun.len * 0.94 && c > (q.unit ? 0.95 : 0.975)) { if (this.burst <= -0.8 * (1.35 - l.burst)) this.burst = 0.4 + l.burst; fire = this.burst > 0; } }
    }
    i.boost = !!((this.pulang && p.energy > 0.2) || inc || (this.jauh > 34 && this.free > 0.95 && p.energy > 0.3)); i.fire = fire && !p.hot; this.fired = i.fire; this.mt -= dt;
    if (p.locks?.length && this.mt <= 0 && w.fireMissile(p)) this.mt = 4 + l.react * 5 + R() * 4; if ((this.tj -= dt) <= 0) { this.tj = 0.35 + (1 - l.skill) * 0.9; this.jurus(); }
  }
  pikir() {
    const { w, p } = this, s = w.sdf, R = w.rng, f = fwd(p), J = w.jalur, sisi = p.team === 'A' ? 1 : -1; let best = null, bs = 1e9;
    for (const q of w.enemies(p)) { const d = dist(p, q); if (d > (J ? 62 : 200) || !w.terlihat(p, q)) continue; const c = d - (q === this.q ? 9 : 0) + (q.shield > 0 ? 25 : 0) - (1 - q.hp / q.maxHp) * 14 + (J ? Math.abs(q.z - LANE[this.lane]) * 0.35 : 0); if (c < bs) { bs = c; best = q; } }
    // jalur: posisi garis depan, menara lawan yang mengancam, dan target bangunan
    let pos = null, awas = null; if (J) {
      let depan = -76; for (const u of w.units.values()) if (!u.dead && u.kind === 'tank' && u.team === p.team && u.lane === this.lane && !u.belok) depan = Math.max(depan, u.x * sisi);
      let ub = null, um = best ? bs - 6 : 1e9; for (const u of w.units.values()) if (!u.dead && u.team !== p.team && !u.kebal) {
        const d = dist(p, u), tanah = depan * sisi; if (u.kind !== 'tank') { const kawal = Math.abs(tanah - u.x) < 28 && (u.kind === 'markas' || u.lane === this.lane) || this.timDekat(u); if (d < 34 && !kawal) awas = u; if (!kawal) continue; } const c = d + (u.kind === 'tank' ? 10 : -8) + (u.kind === 'markas' ? 0 : Math.abs(u.z - LANE[this.lane]) * 0.6); if (d < 75 && c < um) { um = c; ub = u; } }
      if (ub) best = ub; pos = { x: clamp(depan - 9, -72, 78) * sisi, y: 11, z: LANE[this.lane] };
    }
    this.q = best; let d, tuju = best || pos; const segar = p.hp / p.maxHp; if (J) { if (segar < 0.27) this.pulang = true; else if (segar > 0.85) this.pulang = false; }
    if (best) {
      const a = w.lead(p, best, p.gun.v || 900), see = s.los(p, best, 0.1); this.see = see; this.blind = see ? 0 : this.blind + TIK; d = [a.x - p.x, a.y - p.y, a.z - p.z]; const L = Math.hypot(...d); if (this.blind > 0.7) d = [d[0], 20 - p.y, d[2]];
      this.stale += TIK; if (this.fired) this.stale = Math.max(0, this.stale - 0.5); if (this.stale > 5) { this.stale = -2; this.ext = 1.3 + R() * 1.2; this.wp = this.titik(best); }
      if ((this.ext -= TIK) > 0 && this.wp) d = [this.wp.x - p.x, this.wp.y - p.y, this.wp.z - p.z]; else if (L < (best.unit ? 13 : 7)) d = [f.x * 9 + d[2] * 0.6, f.y + (best.unit ? 5 : 1), f.z * 9 - d[0] * 0.6]; else if (best.unit && L > 22 && this.blind < 0.7) d[1] += 5;
    } else { this.see = false; if (pos) d = [pos.x - p.x + Math.sin(w.t * 0.7 + this.no) * 12, pos.y - p.y, pos.z - p.z + Math.cos(w.t * 0.6 + this.no) * 8]; else { if (!this.wp || dist(p, this.wp) < 8) this.wp = w.spawns[(R() * w.spawns.length) | 0]; d = [this.wp.x - p.x, this.wp.y - p.y, this.wp.z - p.z]; } }
    if (awas && !this.pulang) { d = [-sisi * 30, 4, (p.z - awas.z) * 1.2]; this.ext = 0; }
    if (segar < 0.55 || !best) { let k = null, m = segar < 0.55 ? 38 : 24; for (const u of w.pickups) if (u.ready && (u.kind === 'kiriman' || segar < 0.8) && dist(p, u) < m) { m = dist(p, u); k = u; } if (k) { d = [k.x - p.x, k.y - p.y, k.z - p.z]; if (!s.los(p, k, 0.8)) d[1] += 6; } else if (this.pulang) { let a = null, n = 30; for (const z of w.asap) { const e = dist(p, z); if (e < n && z.x * sisi < p.x * sisi + 6) { n = e; a = z; } } const T = segar < 0.18 && a && n > 4 ? a : { x: -sisi * 90, y: 12, z: 0 }; d = [T.x - p.x, T.y - p.y, T.z - p.z]; } }
    if (this.inc && this.inc.d < 18) { const m = this.inc.m; d = [m.dz * 10 + f.x * 4, 3, -m.dx * 10 + f.z * 4]; }
    let L = Math.hypot(...d) || 1; this.jauh = tuju ? L : 0; d = d.map((v) => v / L); d[1] = clamp(d[1], -0.75, 0.75);
    const look = 7 + p.speed * 0.75, test = (x, y, z) => w.bebas(p.x, p.y, p.z, x, y, z, look, p.rad + 0.5) / look; let bx = d, sc = -9; const yaw = Math.atan2(-f.x, -f.z), pit = Math.asin(clamp(f.y, -1, 1));
    const nilai = (c) => { const q = test(...c), g = c[0] * d[0] + c[1] * d[1] + c[2] * d[2], h = c[0] * f.x + c[1] * f.y + c[2] * f.z; return g + (q < 0.98 ? -2.6 * (1 - q) - 0.35 : 0) + h * 0.35; };
    this.free = test(f.x, f.y, f.z); if (test(...d) > 0.98) bx = d; else for (const c of [d, [f.x, f.y, f.z], ...DIRS.map(([a, b]) => { const P = clamp(pit + b, -1.15, 1.15), Y = yaw + a, c = Math.cos(P); return [-Math.sin(Y) * c, Math.sin(P), -Math.cos(Y) * c]; })]) { const v = nilai(c); if (v > sc) { sc = v; bx = c; } }
    this.dir = bx;
  }
  timDekat(u) { let n = 0; for (const p of this.w.planes.values()) if (p.team === this.p.team && !p.dead && p !== this.p && p.hp > p.maxHp * 0.4 && dist(p, u) < 36) n++; return n >= 2 && this.p.hp > this.p.maxHp * 0.55; }
  titik(q) { const w = this.w; let b = null, m = 1e9; for (let i = 0; i < 6; i++) { const s = w.spawns[(w.rng() * w.spawns.length) | 0], d = Math.abs(dist(s, q) - 30) + dist(s, this.p) * 0.3; if (d < m) { m = d; b = s; } } return b; }
  jurus() {
    const { w, p, l, q, see, c, L } = this; if (w.rng() > l.skill) return; const hp = p.hp / p.maxHp, luka = w.t - p.lastT < 1.2, adu = q && see && L < p.gun.len, kejar = q && !q.unit;
    const dekat = (r) => { let n = 0; for (const e of w.sasaran(p)) if (dist(p, e) < r) n += e.unit ? 0.5 : 1; return n; }, teman = (r) => { for (const e of w.planes.values()) if (e.team === p.team && !e.dead && e !== p && e.hp < e.maxHp * 0.6 && dist(p, e) < r) return true; return false; };
    for (const i of [2, 0, 1]) {
      if (p.cd[i] > 0 || (i === 2 && p.lv < 3)) continue; const s = p.sk[i]; if (i === 2 && q?.kind === 'tank' && w.rng() < 0.85) continue; let ok = false;
      switch (s.k) {
        case 'salvo': ok = q && see && L < 55 && c > 0.6; break; case 'roket': ok = adu && c > 0.95 && L < 48; break; case 'bom': ok = q && L < 26 && p.y > q.y - 2 && c > 0.4; break; case 'perisai': ok = (luka && hp < 0.7) || (s.r && teman(s.r)); break;
        case 'pulih': ok = hp < 0.65 || teman(s.r); break; case 'halimun': ok = (luka && hp < 0.5) || (kejar && L > 22 && L < 48); break; case 'kilat': ok = this.free > 0.98 && ((this.pulang && luka) || (kejar && c > 0.93 && L > 16 && L < 50)); break; case 'emp': ok = dekat(s.r * 0.85) >= 1; break;
        case 'sinar': case 'rel': ok = q && see && L < s.len * 0.92 && c > 0.97; break; case 'amuk': ok = adu && c > 0.93 && (kejar || w.rng() < 0.4); break; case 'asap': ok = luka && hp < 0.6; break; case 'ranjau': ok = luka || (kejar && L < 22 && c < 0); break; case 'kawan': ok = q && L < 42; break;
        case 'artileri': ok = q && L < 52; break; case 'radar': ok = kejar && L < 60; break; case 'manuver': ok = (luka && c < 0.3 && kejar && L < s.r) || (this.pulang && luka) || !!(this.inc && this.inc.d < 12); break; case 'suar': ok = !!(this.inc && this.inc.d < 24) || (luka && hp < 0.5); break; case 'hover': ok = adu && c > 0.93 && L < 38; break;
      }
      if (ok && w.cast(p, i)) return;
    }
  }
}
