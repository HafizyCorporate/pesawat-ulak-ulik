// Otak nahkoda AI: pilih tugas (kawal konvoi, serang benteng, berburu, mundur), atur jarak dan sudut lambung, hindari torpedo, pakai jurus.
import { maju, jrk, kulit, wrap, arahKe, clamp } from './dunia.js';
import { LEVELS } from './data.js';
import { LANE } from './armada.js';
const TIK = 0.2;
export class Nahkoda {
  constructor(world, p, level = 'sedang', no = 0) { this.w = world; this.p = p; this.l = LEVELS[level]; p.aimErr = this.l.err; if (!p.mentor) p.dmgK = this.l.dmg; this.t = world.rng() * TIK; this.lane = no % 3; this.no = no; this.tj = world.rng(); Object.assign(this, { q: null, pulang: false, jalur: null, tr: 0, sisi: world.rng() < 0.5 ? -1 : 1, ts: 0, elak: 0, sadar: 0, warn: 0, macet: 0 }); }
  update(dt) {
    const { w, p, l } = this, R = w.rng, i = p.input; if (p.dead) { this.q = null; this.pulang = false; this.jalur = null; if (w.armada && R() < dt * 0.05) this.lane = (R() * 3) | 0; return; }
    const inc = w.datang(p); this.inc = inc; if (inc) { if ((this.warn += dt) > l.react * 0.6 && inc.d < 26 && this.tried !== inc.m.id) { this.tried = inc.m.id; if (R() < l.flare) w.lepasUmpan(p); } } else { this.warn = 0; this.tried = null; }
    const T = w.torpedoKe(p); if (T) { this.sadar += dt; if (this.sadar > l.react && this.elak <= 0) { this.elak = 1.6; const f = maju(p.yaw), k = f.x * T.t.dz - f.z * T.t.dx; this.eh = arahKe(T.t.dx * (f.x * T.t.dx + f.z * T.t.dz < 0 ? -1 : 1) + T.t.dz * 0.15 * Math.sign(k || 1), T.t.dz * (f.x * T.t.dx + f.z * T.t.dz < 0 ? -1 : 1) - T.t.dx * 0.15 * Math.sign(k || 1)); } } else this.sadar = 0; this.elak -= dt;
    if ((this.t -= dt) <= 0) { this.t += TIK; this.pikir(); }
    if (this.tuju) { const r = this.arah(); i.h = this.elak > 0 ? this.eh : r[0]; i.g = this.elak > 0 ? 1 : r[1]; } else i.g = 0; i.boost = !!(p.energy > 0.35 && (this.elak > 0 || (this.pulang && w.t - p.lastT < 4) || (this.jauh > 40 && !this.pulang && p.energy > 0.8)));
    const q = p.gt && w.get(p.gt); i.fire = !!q && !this.tahan; if (p.terkunci && R() < dt * (0.4 + l.skill)) w.lepasRudal(p); if ((this.tj -= dt) <= 0) { this.tj = 0.5 + (1 - l.skill) * 1.3; this.jurus(q); }
    // tersangkut: cari jalan baru
    if (i.g > 0.4 && p.speed < 0.8) { if ((this.macet += dt) > 2.5) { this.macet = 0; this.jalur = null; this.sisi *= -1; this.elak = 1.5; const [nx, nz] = w.laut.normal(p.x, p.z); this.eh = arahKe(nx + (R() - 0.5), nz + (R() - 0.5)); } } else this.macet = 0;
  }
  /** arah kemudi: ikuti titik jalan, geser kalau ada kapal di depan */
  arah() {
    const { w, p } = this, J = this.jalur; let tx = this.tuju.x, tz = this.tuju.z, akhir = true; if (J?.length) { while (J.length > 1 && Math.hypot(J[0][0] - p.x, J[0][1] - p.z) < 4 + p.pj * 0.3) J.shift(); [tx, tz] = J[0]; akhir = J.length === 1; } const dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz); let h = arahKe(dx, dz); if (akhir && d < (this.henti ?? 3)) return this.hadap != null ? [this.hadap, 0.3] : [p.yaw, 0];
    const f = maju(h); for (const q of w.kapal.values()) { if (q === p || q.dead) continue; const ax = q.x - p.x, az = q.z - p.z, e = Math.hypot(ax, az), k = (ax * f.x + az * f.z) / (e || 1); if (e < p.pj * 0.6 + q.pj * 0.6 + 2 && k > 0.55) { h += (ax * f.z - az * f.x > 0 ? 1 : -1) * 0.55 * (q.team === p.team ? 1 : 0.4); break; } } return [wrap(h), akhir ? clamp(d / 9, 0.35, 1) : 1];
  }
  pergi(x, z, dekat) { const { w, p } = this, L = w.laut; x = clamp(x, -L.hx + 6, L.hx - 6); z = clamp(z, -L.hz + 5, L.hz - 5); if (L.jarak(x, z) < 2.6) { const [a, b] = L.normal(x, z), k = 3 - L.jarak(x, z); x += a * k; z += b * k; } this.henti = dekat; const beda = !this.tuju || Math.hypot(this.tuju.x - x, this.tuju.z - z) > 5; this.tuju = { x, z }; if ((this.tr -= TIK) <= 0 || beda || !this.jalur) { this.tr = 1.6; this.jalur = L.jalan(p.x, p.z, x, z, p.lb * 0.5 + 0.8); } else if (this.jalur.length === 1) this.jalur[0] = [x, z]; }
  pikir() {
    const { w, p } = this, R = w.rng, J = w.armada, s = p.team === 'A' ? 1 : -1, segar = p.hp / p.maxHp, G = w.jangkau(p); let best = null, bs = 1e9; this.hadap = null; this.tahan = false;
    for (const q of w.musuh(p)) { if (!w.terlihat(p, q)) continue; const d = jrk(p, q); if (d > (J ? 58 : 200)) continue; const c = d - (q === this.q ? 8 : 0) + (q.shield > 0 ? 25 : 0) - (1 - q.hp / q.maxHp) * 16 + (J ? Math.abs(q.z - LANE[this.lane]) * 0.35 : 0) + (q.st.selam ? 20 : 0); if (c < bs) { bs = c; best = q; } }
    let pos = null, awas = null; if (J) {
      let depan = -70; for (const u of w.units.values()) if (!u.dead && u.kind === 'perahu' && u.team === p.team && u.lane === this.lane && !u.belok) depan = Math.max(depan, u.x * s); this.depan = depan; let ub = null, um = best ? bs - 4 : 1e9;
      for (const u of w.units.values()) if (!u.dead && u.team !== p.team && !u.kebal) { const d = jrk(p, u), bangun = u.kind === 'menara' || u.kind === 'markas'; if (u.kind === 'harta') { if (d < 40 && segar > 0.7 && this.dekat(p, 34) >= 1 && d - 2 < um) { um = d - 2; ub = u; } continue; } if (bangun) { const kawal = (Math.abs(depan * s - u.x) < 27 && (u.kind === 'markas' || u.lane === this.lane)) || (this.dekat(u, 34) >= 2 && segar > 0.55); if (d < 33 && !kawal) awas = u; if (!kawal) continue; } else if (!w.terlihat(p, u)) continue; const c = d + (bangun ? -6 : 9) + (u.kind === 'markas' ? 0 : Math.abs(u.z - LANE[this.lane]) * 0.5); if (d < 66 && c < um) { um = c; ub = u; } }
      if (ub) best = ub; pos = { x: clamp(depan - 9, -74, 84) * s, z: LANE[this.lane] + ((this.no % 5) - 2) * 3 }; if (segar < 0.26) this.pulang = true; else if (segar > 0.88) this.pulang = false;
    }
    this.q = best; this.jauh = 0; if (best && !best.unit) p.kunci = null;
    if (this.pulang) { const k = w.units.get('k' + p.team); let obat = null, m = 26; for (const u of w.pickups) if (u.ready && u.kind === 'obat' && jrk(p, u) < m) { m = jrk(p, u); obat = u; } if (obat) this.pergi(obat.x, obat.z, 0.4); else this.pergi(k.x + s * 11, k.z + ((this.no % 3) - 1) * 8 + 9 * (this.no % 2 ? 1 : -1), 4); this.jauh = 60; return; }
    if (awas && (!best || best.unit)) { this.pergi(p.x - s * 26, LANE[this.lane] - s * 2, 3); return; }
    let peti = null, mp = segar < 0.6 ? 42 : 26; for (const u of w.pickups) if (u.ready && (u.kind === 'kiriman' || segar < 0.75) && jrk(p, u) < mp) { mp = jrk(p, u); peti = u; } if (peti && (!best || segar < 0.5 || peti.kind === 'kiriman')) { this.pergi(peti.x, peti.z, 0.4); return; }
    if (best) {
      const d = kulit(p.x, p.z, best), tabrak = !!p.mod.ram && !best.unit, ideal = tabrak ? 2 : best.unit ? (best.kind === 'perahu' ? G * 0.7 : G * 0.88) : clamp(G * (0.62 + 0.18 * segar), 9, 36), a = Math.atan2(p.z - best.z, p.x - best.x); if ((this.ts -= TIK) <= 0) { this.ts = 4 + R() * 6; if (R() < 0.4) this.sisi *= -1; }
      if (!J && segar < 0.3 && !best.unit) { this.pergi(p.x + Math.cos(a) * 30, p.z + Math.sin(a) * 30, 3); return; } if (tabrak && d < 20) { const l = w.duga(p, best, p.speed + 4); this.pergi(l.x, l.z, 0); return; }
      const st = d > ideal * 1.25 ? 0.12 : best.unit ? 0.3 : 0.55, b = a + this.sisi * st, r = ideal + (best.pj || 4) * 0.3; let x = best.x + Math.cos(b) * r, z = best.z + Math.sin(b) * r; if (w.laut.jarak(x, z) < 2 || Math.abs(x) > w.laut.hx - 6 || Math.abs(z) > w.laut.hz - 5) { this.sisi *= -1; const c = a + this.sisi * st; x = best.x + Math.cos(c) * r; z = best.z + Math.sin(c) * r; } this.jauh = d > G * 1.8 ? d : 0; if (best.unit && d < ideal && d > ideal * 0.6) { this.hadap = p.gun.sudut === 'bebas' ? p.yaw : arahKe(-Math.sin(a) * this.sisi, Math.cos(a) * this.sisi); this.pergi(p.x, p.z, 99); } else this.pergi(x, z, 2);
    } else if (pos) { this.jauh = jrk(p, pos); this.pergi(pos.x + Math.sin(w.t * 0.35 + this.no) * 5, pos.z + Math.cos(w.t * 0.3 + this.no * 2) * 4, 3); } else { if (!this.wp || jrk(p, this.wp) < 9) this.wp = w.spawns[(R() * w.spawns.length) | 0]; this.jauh = 30; this.pergi(this.wp.x, this.wp.z, 3); }
  }
  dekat(o, r) { let n = 0; for (const p of this.w.kapal.values()) if (p.team === this.p.team && !p.dead && p !== this.p && p.hp > p.maxHp * 0.4 && jrk(p, o) < r) n++; return n; }
  jurus(g) {
    const { w, p, l } = this, q = this.q && !this.q.dead ? this.q : g; if (w.rng() > l.skill) return; const hp = p.hp / p.maxHp, luka = w.t - p.lastT < 1.6, L = q ? kulit(p.x, p.z, q) : 999, lawan = q && !q.unit, G = w.jangkau(p), hitung = (r, semua) => { let n = 0; for (const e of semua ? w.sasaran(p) : w.musuh(p)) if (jrk(p, e) < r && w.terlihat(p, e)) n += e.unit ? 0.4 : 1; return n; }, lemah = (r) => { for (const e of w.kapal.values()) if (e.team === p.team && !e.dead && e !== p && e.hp < e.maxHp * 0.6 && jrk(p, e) < r) return true; return false; };
    for (const i of [2, 0, 1]) {
      if (p.cd[i] > 0 || (i === 2 && p.lv < 3)) continue; const s = p.sk[i], R = w.jarakJurus(p, s); if (i === 2 && q?.kind === 'perahu' && w.rng() < 0.9) continue; let ok = false, aim = null; const di = q && L < R * 0.9, bangun = q && (q.kind === 'menara' || q.kind === 'markas');
      switch (s.k) {
        case 'torpedo': ok = di && !bangun && (lawan || w.rng() < 0.25) && L < s.len * 0.75; break; case 'rudal': case 'udara': case 'artileri': ok = di; break; case 'sebar': case 'sembur': ok = q && L < s.len * 0.8; break; case 'sisi': case 'rel': ok = di && (lawan || w.rng() < 0.3); break;
        case 'tabrak': ok = lawan && L < s.sp * s.t * 0.8 && L > 1 && hp > 0.35 && w.laut.sinar(p.x, p.z, (q.x - p.x) / jrk(p, q), (q.z - p.z) / jrk(p, q), L, p.lb * 0.5) > L - 2; break; case 'kait': ok = lawan && L < s.len * 0.75; break; case 'pusaran': ok = lawan && L < R * 0.9 && (i < 2 || hitung(34) >= 2 || q.hp < q.maxHp * 0.5); break;
        case 'perisai': ok = (luka && hp < 0.75) || (s.r && lemah(s.r) && hitung(36) > 0); break; case 'pulih': ok = hp < 0.65 || lemah(s.r); break; case 'selamat': ok = hp < 0.3 || [...w.kapal.values()].some((e) => e.team === p.team && !e.dead && e.hp < e.maxHp * 0.35); break; case 'halimun': case 'selam': ok = (luka && hp < 0.5) || (lawan && L > G * 0.7 && L < G * 1.8) || !!(this.inc && this.inc.d < 16); break;
        case 'angin': ok = (this.pulang && luka) || (lawan && L > G && L < 60); break; case 'amuk': ok = q && L < G * 0.95 && (lawan || w.rng() < 0.3); break; case 'asap': ok = luka && hp < 0.6; break; case 'kejut': ok = hitung(s.r * 0.9) >= (i === 2 ? 2 : 1); break; case 'tantang': ok = hitung(s.r) >= 2 && hp > 0.35; break; case 'radar': ok = lawan && L < 55; break; case 'ranjau': ok = (luka && this.pulang) || (lawan && L < 20); break; case 'kawan': ok = q && L < 34; break;
      }
      if (!ok) continue; if (q && ['torpedo', 'sebar', 'sembur', 'sisi', 'rel', 'tabrak', 'kait', 'artileri', 'pusaran', 'udara', 'rudal'].includes(s.k)) { const v = s.v || (s.k === 'artileri' ? 1e9 : s.k === 'tabrak' ? s.sp : 60), a = w.duga(p, q, v), e = this.l.err * jrk(p, q) * 1.5; if (s.k === 'artileri' && q.speed) { const f = maju(q.yaw); a.x += f.x * q.speed * s.jeda; a.z += f.z * q.speed * s.jeda; } aim = { x: a.x + (w.rng() - 0.5) * e, z: a.z + (w.rng() - 0.5) * e }; } if (w.cast(p, i, aim)) return;
    }
  }
}
