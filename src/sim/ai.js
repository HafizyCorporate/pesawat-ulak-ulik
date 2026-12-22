// Otak pilot AI: pilih lawan, kejar, hindari benda, tembak, kunci rudal, buang flare.
import { fwd, dist, BULLET_V } from './world.js';
import { LEVELS } from './data.js';
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const DIRS = []; for (const r of [0.35, 0.75, 1.25]) for (let i = 0; i < 8; i++) DIRS.push([Math.cos(i * Math.PI / 4) * r, Math.sin(i * Math.PI / 4) * r]);
export class Bot {
  constructor(world, plane, level = 'sedang') { this.w = world; this.p = plane; this.l = LEVELS[level]; plane.aimErr = this.l.err; this.t = world.rng() * 0.1; this.blind = 0; this.burst = 0; this.jink = 0; this.warn = 0; this.mt = 2; this.dir = null; this.stale = 0; this.ext = 0; }
  update(dt) {
    const { w, p, l } = this, s = w.sdf, R = w.rng; if (p.dead) { this.q = null; this.warn = 0; return; }
    const i = p.input, inc = w.incoming(p);
    if (inc) {
      if ((this.warn += dt) > l.react && inc.d < 17 && !this.tried) { this.tried = inc.m.id; if (R() < l.flare) w.dropFlare(p); }
      if (this.tried && this.tried !== inc.m.id) this.tried = null;
    } else { this.warn = 0; this.tried = null; }
    if (p.lastT > w.t - 0.1 && this.jink <= 0 && R() < 0.1) { this.jink = 0.9 + R() * 0.7; this.jx = R() < 0.5 ? -1 : 1; this.jy = R() - 0.4; } this.jink -= dt;
    if ((this.t -= dt) <= 0) {
      this.t = 0.09; let best = null, bs = 1e9; for (const q of w.enemies(p)) { const c = dist(p, q) - (q.id === this.q?.id ? 7 : 0) + (q.shield > 0 ? 15 : 0); if (c < bs) { bs = c; best = q; } } this.q = best;
      let d; const f = fwd(p);
      if (best) {
        const a = w.lead(p, best, BULLET_V), see = s.los(p, best); this.blind = see ? 0 : this.blind + 0.09; this.see = see;
        d = [a.x - p.x, a.y - p.y, a.z - p.z]; const L = Math.hypot(...d); if (this.blind > 0.7) d = [d[0], 17 - p.y + 5, d[2]];
        // berputar-putar tanpa peluang tembak: buka jarak lalu masuk lagi dari depan
        this.stale += 0.09; if (this.fired) this.stale = Math.max(0, this.stale - 0.5); if (this.stale > 4.5) { this.stale = -2; this.ext = 1.3 + R() * 1.2; this.wp = w.spawns[(R() * w.spawns.length) | 0]; }
        if ((this.ext -= 0.09) > 0) d = [this.wp.x - p.x, this.wp.y - p.y, this.wp.z - p.z];
        else if (L < 5 && f.x * d[0] + f.y * d[1] + f.z * d[2] < 0) d = [f.x * 9 + d[2] * 0.4, f.y + 2, f.z * 9 - d[0] * 0.4];   // terlalu dekat: buka jarak
      } else { if (!this.wp || dist(p, this.wp) < 6) this.wp = w.spawns[(R() * w.spawns.length) | 0]; d = [this.wp.x - p.x, this.wp.y - p.y, this.wp.z - p.z]; }
      if (p.hp < p.maxHp * 0.35) { let k = null, m = 26; for (const u of w.pickups) if (u.ready && dist(p, u) < m) { m = dist(p, u); k = u; } if (k && s.los(p, k)) d = [k.x - p.x, k.y - p.y, k.z - p.z]; }
      if (inc && inc.d < 14) { const m = inc.m; d = [m.dz * 10 + f.x * 4, 3, -m.dx * 10 + f.z * 4]; }
      let L = Math.hypot(...d) || 1; d = d.map((v) => v / L); if (d[1] > 0.8) d[1] = 0.8;
      // pilih arah paling lapang yang paling mendekati tujuan
      const look = 5 + p.speed * 0.62, test = (x, y, z) => s.cast(p.x, p.y, p.z, x, y, z, look, 0.95) / look; let bx = d, sc = -9; const yaw = Math.atan2(-f.x, -f.z), pit = Math.asin(clamp(f.y, -1, 1));
      const cand = [d, [f.x, f.y, f.z]]; for (const [a, b] of DIRS) { const P = clamp(pit + b, -1.2, 1.2), Y = yaw + a, c = Math.cos(P); cand.push([-Math.sin(Y) * c, Math.sin(P), -Math.cos(Y) * c]); }
      for (const c of cand) { const q = test(...c), g = c[0] * d[0] + c[1] * d[1] + c[2] * d[2], h = c[0] * f.x + c[1] * f.y + c[2] * f.z, v = g + (q < 0.98 ? -2.6 * (1 - q) - 0.35 : 0) + h * 0.35; if (v > sc) { sc = v; bx = c; } }
      this.dir = bx; this.free = test(f.x, f.y, f.z);
    }
    if (this.dir) { const d = this.dir, ey = wrap(Math.atan2(-d[0], -d[2]) - p.yaw), ep = Math.asin(clamp(d[1], -1, 1)) - p.pitch, danger = this.free < 0.6, k = danger ? 1 : l.turn; i.x = clamp(-ey * 2.6, -k, k); i.y = clamp(ep * 3, -k, k); if (this.jink > 0 && !danger) { i.x = clamp(i.x + this.jx, -k, k); i.y = clamp(i.y + this.jy, -k, k); } }
    const q = this.q; i.boost = !!(inc || (q && dist(p, q) > 24 && this.free > 0.95)); let fire = false; this.burst -= dt; i.slow = false;
    if (q && this.see) { const f = fwd(p), a = w.lead(p, q, BULLET_V), L = dist(p, a), c = ((a.x - p.x) * f.x + (a.y - p.y) * f.y + (a.z - p.z) * f.z) / L; i.slow = this.ext <= 0 && L < 16 && c < 0.75; if (L < 32 && c > 0.985) { if (this.burst <= -0.7 * (1.4 - l.burst)) this.burst = 0.35 + l.burst * 0.9; fire = this.burst > 0; } }
    i.fire = fire && !p.hot; this.fired = i.fire; this.mt -= dt; if (p.locks?.length && this.mt <= 0 && w.fireMissile(p)) this.mt = 3.5 + l.react * 4 + R() * 3;
  }
}
