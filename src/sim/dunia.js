// Simulasi pertempuran laut. Tidak bergantung ke Three.js supaya bisa dites di Node.
// Haluan kapal menghadap -Z saat yaw = 0. Tim A berpangkalan di x negatif, tim B di x positif. Satuan: satuan arena, detik.
import { KAPAL, SENJATA, GUN, MISSILE, FLARE, ARMOR, ENGINE } from './data.js';
import { JURUS, DIAM, stepStatus, stepEfek } from './jurus.js';
import { Armada, TAPAK } from './armada.js';
export const MAXLV = 10, ULTI_LV = 3, LIHAT = 50, RESPAWN = 5;
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const wrap = (a) => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
export const maju = (yaw) => ({ x: -Math.sin(yaw), z: -Math.cos(yaw) });
export const arahKe = (dx, dz) => Math.atan2(-dx, -dz);
export const jrk = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const xpNeed = (lv) => 90 + 95 * lv;
/** jarak titik ke lambung (kapsul); negatif = di dalam */
export function kulit(x, z, q) { const h = (q.pj - q.lb) / 2; let dx = x - q.x, dz = z - q.z; if (h > 0) { const fx = -Math.sin(q.yaw), fz = -Math.cos(q.yaw), k = clamp(dx * fx + dz * fz, -h, h); dx -= fx * k; dz -= fz * k; } return Math.hypot(dx, dz) - q.lb / 2; }
export const ST = () => ({ kebal: 0, jam: 0, slow: 0, stun: 0, api: 0, apiD: 0, bocor: 0, amuk: null, hal: null, amb: 0, ambK: 1, angin: 0, anginK: 1, selam: null, tabrak: null, sembur: null, tantang: 0, tantangId: null, tahan: 0, tahanK: 1, tarik: null, per: 0, perT: 0 });

export class Dunia {
  constructor({ laut, mode, rng = Math.random, host = true, kabut = [] }) {
    Object.assign(this, { laut, mode, rng, host }); this.t = 0; this.kapal = new Map(); this.units = new Map(); this.bullets = []; this.torp = []; this.missiles = []; this.ranjau = []; this.jatuh = []; this.kawan = []; this.udara = []; this.pusar = []; this.umpan = []; this.tunda = [];
    this.kabut = kabut.map((a) => ({ x: a[0], z: a[1], r: a[2], t: Infinity })); this.tanda = {}; this.tampak = new Map(); this.tl = 0; this.cb = {}; this.seq = 1; this.prefix = 'l'; this.over = false; this.menang = null;
    if (mode?.jalur) this.tapak(); this.spawns = this.cariTitik(); this.pickups = this.cariPeti().map((p, i) => ({ ...p, id: i, ready: p.kind === 'obat', t: p.kind === 'obat' ? 0 : 30 })); this.armada = mode?.jalur ? new Armada(this) : null;
  }
  on(e, f) { (this.cb[e] ||= []).push(f); return this; }
  emit(e, d) { const l = this.cb[e]; if (l) for (const f of l) f(d); }
  later(t, f) { this.tunda.push({ t, f }); }
  /** benteng dan pangkalan berdiri di atas fondasi: jadi daratan rendah yang tidak menghalangi pandangan */
  tapak() { const L = this.laut; if (L.tapak) return; L.tapak = true; const { nx, nz, hx, hz, d, t } = L; for (const [x, z, r] of TAPAK) for (let k = 0; k < nz; k++) for (let i = 0; i < nx; i++) { const e = Math.hypot(i / (nx - 1) * 2 * hx - hx - x, k / (nz - 1) * 2 * hz - hz - z) - r, o = k * nx + i; if (e < d[o]) { d[o] = e; if (e < 0) t[o] = 1.2; } } L.petak(); }
  cariTitik() { const s = this.laut, o = [], X = s.hx * 0.8, Z = s.hz * 0.8; for (let i = 0; i < 9; i++) for (let k = 0; k < 7; k++) { const x = X * (i / 4 - 1), z = Z * (k / 3 - 1); if (s.jarak(x, z) > 7) o.push({ x, z }); } return o; }
  /** peti perbaikan selalu ada; peti kiriman muncul berkala di tengah */
  cariPeti() { const s = this.laut, geser = (x, z) => { for (let r = 0; r < 24; r += 2) for (let a = 0; a < 8; a++) { const X = x + Math.cos(a * 0.785) * r, Z = z + Math.sin(a * 0.785) * r; if (s.jarak(X, Z) > 3.4) return { x: X, z: Z }; } return { x, z }; }; return [[-46, -20], [46, 20], [-46, 20], [46, -20], [-16, -54], [16, 54]].map(([x, z]) => ({ ...geser(x, z), kind: 'obat' })).concat([[0, -34], [0, 34]].map(([x, z]) => ({ ...geser(x, z), kind: 'kiriman' }))); }
  tambah(o) {
    const id = KAPAL[o.kapal] ? o.kapal : 'penjaga', K = KAPAL[id], u = { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0, ...o.up }, k = ENGINE[u.engine].k;
    const p = { id: o.id, name: o.name, kapal: id, K, mod: K.ps.m, sk: K.sk, cd: [0, 0, 0], team: o.team ?? o.id, local: o.local !== false, bot: !!o.bot, acc: o.acc || {}, up: u, auto: o.auto ?? 1, dmgK: o.dmgK ?? 1, gt: null, kunci: null, pj: K.pj, lb: K.lb, speedN: K.speed * k, turn: K.turn * (1 + (k - 1) * 0.6), hp0: Math.round(K.hp * 1.15 * ARMOR[u.armor].hp), gun: SENJATA[o.gun] || SENJATA[K.gun], gunId: SENJATA[o.gun] ? o.gun : K.gun, gunK: GUN[u.gun].dmg, msl: MISSILE[u.missile], flr: FLARE[u.flare],
      input: { h: null, g: 0, fire: false, boost: false }, lv: 1, xp: 0, kills: 0, deaths: 0, assists: 0, dealt: 0, taken: 0, healed: 0, streak: 0, dead: true, respawn: 0, x: 0, y: 0, z: 0, yaw: 0, vy: 0, roll: 0, speed: 0, ay: 0, st: ST(), zona: -1, seenT: 0, bantu: new Map() };
    p.maxHp = p.hp0; this.kapal.set(p.id, p); if (p.local) this.lahir(p); return p;
  }
  buang(id) { this.kapal.delete(id); this.kawan = this.kawan.filter((k) => k.o.id !== id); this.missiles = this.missiles.filter((m) => { if (m.owner === id) { this.emit('mend', { m, kind: 'gone' }); return false; } return true; }); }
  get(id) { return this.kapal.get(id) || this.units.get(id); }
  musuh(p) { const o = []; for (const q of this.kapal.values()) if (q !== p && !q.dead && q.team !== p.team) o.push(q); return o; }
  /** semua yang bisa dilukai: kapal, perahu, benteng, pangkalan, kapal harta */
  sasaran(p) { const o = this.musuh(p); for (const u of this.units.values()) if (!u.dead && u.team !== p.team && !u.kebal) o.push(u); return o; }
  /** apakah q kelihatan oleh tim p (pandangan tim dibagi bersama) */
  terlihat(p, q) { if (q.team === p.team || q.kind === 'menara' || q.kind === 'markas') return true; return !!this.tampak.get(p.team)?.has(q.id); }
  intip(o, q, R) {
    const d = jrk(o, q); if (d > R) return false; const s = q.st; if (s) { if (s.hal && d > 8) return false; if (s.selam && d > 11) return false; if (q.seenT < this.t) { if (q.mod.hide && d > R * q.mod.hide) return false; if (q.zona >= 0 && q.zona !== o.zona && d > 11) return false; } } return this.laut.tampak(o, q);
  }
  pandang() {
    const T = new Map(), P = [...this.kapal.values()].filter((p) => !p.dead), U = [...this.units.values()].filter((u) => !u.dead); for (const p of this.kapal.values()) if (!T.has(p.team)) T.set(p.team, new Set());
    for (const [tim, S] of T) { const R = this.tanda[tim]?.t > this.t, mata = [...P.filter((p) => p.team === tim).map((p) => [p, LIHAT * (p.mod.lihat || 1)]), ...U.filter((u) => u.team === tim).map((u) => [u, u.kind === 'perahu' ? 28 : 38])]; for (const q of P) if (q.team !== tim && (R || mata.some(([o, r]) => this.intip(o, q, r)))) S.add(q.id); for (const q of U) if (q.team !== tim && (q.kind === 'menara' || q.kind === 'markas' || mata.some(([o, r]) => this.intip(o, q, r)))) S.add(q.id); }
    this.tampak = T;
  }
  lahir(p, at) {
    let b = at; if (!b && this.mode?.teams && (p.team === 'A' || p.team === 'B')) { const s = p.team === 'A' ? -1 : 1, i = [...this.kapal.values()].filter((q) => q.team === p.team).indexOf(p); b = { x: s * (this.laut.hx - 26), z: [0, -17, 17, -31, 31, -44, 44][i % 7], yaw: s < 0 ? -Math.PI / 2 : Math.PI / 2 }; for (let n = 0; n < 12 && this.laut.jarak(b.x, b.z) < p.pj * 0.5 + 1; n++) b.x -= s * 2; }
    if (!b) { let m = -1; for (const s of this.spawns) { let e = 90; for (const q of this.kapal.values()) if (q !== p && !q.dead) e = Math.min(e, jrk(s, q)); e += this.rng() * 14; if (e > m) { m = e; b = s; } } b = { ...b, yaw: arahKe(-b.x, -b.z) }; }
    Object.assign(p, { x: b.x, y: 0, z: b.z, yaw: b.yaw, ay: b.yaw, vy: 0, roll: 0, speed: 0, hp: p.maxHp, dead: false, respawn: 0, shield: 3, gunCd: 0.5, energy: 1, ammoM: p.msl.n, ammoF: p.flr.n, relM: 0, relF: 0, lockT: 0, terkunci: false, gt: null, kunci: null, crashCd: 0, mslCd: 0, flrCd: 0, lastBy: null, lastT: -99, st: ST(), zona: -1, seenT: 0 }); p.input.h = null; p.input.g = 0; p.bantu.clear(); this.emit('spawn', { p });
  }
  step(dt) {
    this.t += dt; for (let i = 0; i < this.tunda.length; i++) if ((this.tunda[i].t -= dt) <= 0) { const f = this.tunda.splice(i--, 1)[0].f; f(); }
    if ((this.tl -= dt) <= 0) { this.tl = 0.18; this.pandang(); }
    for (const p of this.kapal.values()) {
      if (p.dead) { if (p.local && !this.over && (p.respawn -= dt) <= 0) this.lahir(p); continue; }
      stepStatus(this, p, dt); if (p.dead) continue; if (p.local) this.layar(p, dt); else this.jauh(p, dt); p.shield -= dt; p.zona = -1; for (let i = 0; i < this.kabut.length; i++) { const a = this.kabut[i]; if (Math.hypot(p.x - a.x, p.z - a.z) < a.r) { p.zona = i; break; } }
      this.senjata(p, dt); if (p.local && !this.over) this.gainXp(p, 4.2 * dt);
    }
    this.senggol(dt); for (const a of this.kabut) a.t -= dt; if (this.kabut.some((a) => a.t <= 0)) this.kabut = this.kabut.filter((a) => a.t > 0);
    this.stepPeluru(dt); this.stepRudal(dt); stepEfek(this, dt); this.armada?.step(dt); if (this.umpan.length) { for (const f of this.umpan) f.t -= dt; this.umpan = this.umpan.filter((f) => f.t > 0); }
    for (const k of this.pickups) { if (!k.ready) { if ((k.t -= dt) <= 0) { k.ready = true; if (k.kind === 'kiriman') this.emit('kiriman', { k }); } continue; } for (const p of this.kapal.values()) if (p.local && !p.dead && !p.st.selam && (k.kind === 'kiriman' || p.hp < p.maxHp) && kulit(k.x, k.z, p) < 1.7) { this.ambil(k.id, p); this.emit('pickup', { id: k.id, p, kind: k.kind, local: true }); break; } }
  }
  ambil(id, p) { const k = this.pickups[id]; if (!k) return; k.ready = false; k.t = k.kind === 'obat' ? 24 : 60; if (!p?.local) return; this.sembuh(p, p.maxHp * (k.kind === 'obat' ? 0.3 : 0.45)); if (k.kind === 'kiriman') { p.cd[2] = 0; p.st.amuk = { t: 14, rate: 1.2, dmg: 1.25, sp: 1.08 }; this.gainXp(p, 130); } }
  sembuh(p, v, by) { if (p.dead) return; const a = Math.min(p.maxHp - p.hp, v); p.hp += a; if (by && a > 0) by.healed += a; }
  gainXp(p, n) { if (p.lv >= MAXLV) return; p.xp += n * (p.mod.xp || 1); while (p.lv < MAXLV && p.xp >= xpNeed(p.lv)) { p.xp -= xpNeed(p.lv); this.setLv(p, p.lv + 1); this.emit('level', { p }); } }
  setLv(p, lv) { const m = p.maxHp; p.lv = lv; p.maxHp = Math.round(p.hp0 * (1 + 0.06 * (lv - 1))); if (!p.dead) p.hp += p.maxHp - m; }
  power(p) { return p.unit ? 1 : (1 + 0.065 * (p.lv - 1)) * p.dmgK; }
  lajuMax(p) { const S = p.st; let v = p.speedN * (S.amuk?.sp || 1) * (S.hal?.sp || 1) * (S.selam?.sp || 1) * (S.angin > 0 ? S.anginK : 1) * (S.slow > 0 ? 0.58 : 1) * (S.bocor > 0 ? 0.88 : 1); if (p.mod.kabut && p.zona >= 0) v *= p.mod.kabut; if (p.iring) v *= p.iring; return v; }
  /** fisika laut: haluan ditarik ke arah tuas, berat kapal terasa saat berbelok dan berhenti. p.rem = kapal yang dipegang pemain: lepas tuas langsung mengerem */
  layar(p, dt) {
    const S = p.st, i = p.input, L = this.laut, berat = 0.55 + p.pj * 0.085; let h = i.h, g = h == null ? 0 : clamp(i.g, 0, 1); p.crashCd -= dt; if (S.stun > 0) g = 0;
    if (S.tarik) { const T = S.tarik, dx = T.x - p.x, dz = T.z - p.z, d = Math.hypot(dx, dz), v = Math.min(d, 34 * dt); if (d > 0.4) { p.x += dx / d * v; p.z += dz / d * v; } if ((T.t -= dt) <= 0 || d < 0.5) S.tarik = null; p.speed *= Math.exp(-3 * dt); this.pantai(p); return; }
    if (S.tabrak) { const T = S.tabrak; p.yaw = wrap(p.yaw + clamp(wrap(T.a - p.yaw), -5 * dt, 5 * dt)); p.speed = T.sp; p.vy = 0; const f = maju(p.yaw); p.x += f.x * p.speed * dt; p.z += f.z * p.speed * dt; if (this.pantai(p)) { S.tabrak = null; p.speed *= 0.2; } p.boosting = true; return; }
    const vm = this.lajuMax(p); if (h != null && g > 0.05) {
      // jangan kandas: belokkan menyusuri pantai
      const f = maju(p.yaw), bx = p.x + f.x * p.pj * 0.5, bz = p.z + f.z * p.pj * 0.5, d = L.jarak(bx, bz), batas = p.lb * 0.5 + 1.4 + p.speed * 0.32; if (d < batas) { const [nx, nz] = L.normal(bx, bz), t = maju(h); if (f.x * nx + f.z * nz < -0.3) g *= clamp(d / batas, 0.15, 1); const into = t.x * nx + t.z * nz; if (into < 0) { const k = (1 - Math.max(0, d) / batas) * 1.25; let x = t.x - nx * into * (1 + k * 0.6), z = t.z - nz * into * (1 + k * 0.6); if (Math.hypot(x, z) < 0.3) { p.sisi ||= wrap(p.yaw - h) > 0 ? 1 : -1; x = -nz * p.sisi; z = nx * p.sisi; } else p.sisi = 0; h = arahKe(x, z); } } else p.sisi = 0;
    }
    const e = h == null ? 0 : wrap(h - p.yaw), r = clamp(p.speed / p.speedN, 0, 1.2), T = p.turn * (0.5 + 0.5 * Math.min(1, r * 1.4)) * (S.slow > 0 ? 0.75 : 1) * (S.amuk ? 1.12 : 1); let w = h == null || g < 0.05 ? 0 : clamp(e * 2.6, -T, T); const rem = p.rem && (h == null || g < 0.05); p.vy += (w - p.vy) * (1 - Math.exp(-(rem ? 8 : p.K.kebut ? 4.2 : 2.6) * dt)); p.yaw = wrap(p.yaw + p.vy * dt);
    const b = i.boost && p.energy > 0.02 && !p.capek && g > 0.2; if (b) { p.energy = Math.max(0, p.energy - dt / 4.5); if (p.energy <= 0.02) p.capek = true; } else { p.energy = Math.min(1, p.energy + dt / 13); if (p.energy > 0.25) p.capek = false; } p.boosting = b;
    const v = vm * g * (b ? 1.42 : 1) * (1 - 0.42 * Math.min(1, Math.abs(e) / 1.6)) - Math.abs(p.vy) * 0.5; p.speed += (Math.max(0, v) - p.speed) * (1 - Math.exp(-(rem ? 3.4 / Math.sqrt(berat) : (v > p.speed ? 1.5 : g ? 1.1 : 0.85) / berat * 1.35) * dt)); if (p.speed < (rem ? 0.35 : 0.03)) p.speed = 0;
    const f = maju(p.yaw); p.hanyut = (p.hanyut || 0) + (p.vy * p.speed * 0.2 - (p.hanyut || 0)) * Math.min(1, dt * (rem ? 7 : 2)); p.x += (f.x * p.speed + Math.cos(p.yaw) * p.hanyut) * dt; p.z += (f.z * p.speed - Math.sin(p.yaw) * p.hanyut) * dt; p.roll += (clamp(p.vy * r * (p.K.hover ? -0.5 : 0.2), -0.3, 0.3) - p.roll) * Math.min(1, dt * 2.2);
    if (this.pantai(p) && p.crashCd <= 0 && p.hantam > p.speedN * 0.55 && L.baca(L.d, p.x, p.z) < p.pj) { p.crashCd = 1.4; p.speed *= 0.45; this.emit('crash', { p }); this.luka(p, p.maxHp * 0.015, null, 'kandas'); }
  }
  /** dorong lambung keluar dari daratan; true kalau menyentuh */
  pantai(p) { let kena = false; p.hantam = 0; const f = maju(p.yaw), h = Math.max(0, (p.pj - p.lb) / 2); for (const k of [1, 0, -1]) { const x = p.x + f.x * h * k, z = p.z + f.z * h * k, d = this.laut.jarak(x, z) - p.lb * 0.5; if (d < 0) { const [nx, nz] = this.laut.normal(x, z); p.x += nx * (0.02 - d); p.z += nz * (0.02 - d); if (k) p.yaw = wrap(p.yaw + (nx * Math.cos(p.yaw) - nz * Math.sin(p.yaw)) * -k * 0.02); if (d < -0.02) { kena = true; p.hantam = Math.max(p.hantam, -(nx * f.x + nz * f.z) * p.speed); } } } p.x = clamp(p.x, -this.laut.hx + 1.5, this.laut.hx - 1.5); p.z = clamp(p.z, -this.laut.hz + 1.5, this.laut.hz - 1.5); return kena; }
  /** kapal saling mendorong; pelantak dan serudukan melukai */
  senggol(dt) {
    const P = [...this.kapal.values()].filter((p) => !p.dead), U = [...this.units.values()].filter((u) => !u.dead && (u.kind === 'perahu' || u.kind === 'harta')), S = [...P, ...U];
    for (const p of P) { if (!p.local) continue; const h = (p.pj - p.lb) / 2, f = maju(p.yaw), dalam = !!p.st.selam; for (const q of S) { if (q === p || Math.abs(q.x - p.x) + Math.abs(q.z - p.z) > p.pj + q.pj || (dalam !== !!q.st?.selam)) continue; for (const k of [1, 0, -1]) { const x = p.x + f.x * h * k, z = p.z + f.z * h * k, d = kulit(x, z, q) - p.lb / 2; if (d >= 0) continue; let nx = x - q.x, nz = z - q.z; const g = maju(q.yaw), hq = Math.max(0, (q.pj - q.lb) / 2), a = clamp(nx * g.x + nz * g.z, -hq, hq); nx -= g.x * a; nz -= g.z * a; const l = Math.hypot(nx, nz) || 1, diam = (o) => o.rem && o.input.h == null, m = diam(p) && q.team === p.team ? 0 : diam(q) && q.team === p.team ? 1 : q.unit ? 0.9 : 0.5 * Math.min(1.6, q.pj / p.pj); nx /= l; nz /= l; p.x -= nx * d * m; p.z -= nz * d * m;
        if (k === 1 && q.team !== p.team && p.crashCd <= 0) { const into = -(f.x * nx + f.z * nz) * p.speed; if (into > 3.5 && !p.st.tabrak) { p.crashCd = 1.6; this.emit('hit', { q, by: p, x: x + f.x, y: 1, z: z + f.z }); this.deal(q, into * 9 * (p.mod.ram || 1), p, 'tabrak'); p.speed *= 0.4; } } } } if (this.pantai(p)) this.pantai(p); }
  }
  jauh(p, dt) { // kapal pemain lain: perkiraan posisi + koreksi halus dari jaringan
    const f = maju(p.yaw), n = p.net; p.x += f.x * p.speed * dt; p.z += f.z * p.speed * dt; if (!n) return; n.age += dt; const g = maju(n.yaw), e = Math.min(n.age, 0.4) * n.speed, a = 1 - Math.exp(-7 * dt), tx = n.x + g.x * e, tz = n.z + g.z * e; if (Math.hypot(tx - p.x, tz - p.z) > 14) { p.x = tx; p.z = tz; } p.x += (tx - p.x) * a; p.z += (tz - p.z) * a; const dy = wrap(n.yaw - p.yaw); p.yaw = wrap(p.yaw + dy * a); p.vy += (dy * 4 - p.vy) * a; p.roll += (clamp(p.vy * 0.1, -0.2, 0.2) - p.roll) * a; p.speed = n.speed;
  }
  /** jumlah laras yang bisa mengarah: 1 = salvo penuh */
  larasKe(p, x, z) { const G = p.gun, c = Math.abs(Math.cos(wrap(arahKe(x - p.x, z - p.z) - p.yaw))); return G.sudut === 'putar' ? (c > 0.84 ? 0.5 : 1) : G.sudut === 'sisi' ? (c > 0.74 ? 0.25 : 1) : 1; }
  jangkau(p) { return p.gun.len * (p.mod.range || 1); }
  /** auto lock: sasaran terbaik dalam jangkauan yang terlihat; pilihan pemain didahulukan */
  bidik(p, dt) {
    const R = this.jangkau(p), bisa = (q, k = 1) => q && !q.dead && !q.kebal && q.team !== p.team && this.terlihat(p, q) && !(q.st?.selam) && kulit(p.x, p.z, q) < R * k; const T = p.st.tantang > 0 && this.get(p.st.tantangId); if (bisa(T, 1.2)) { p.gt = T.id; return; }
    const m = p.kunci && this.get(p.kunci); if (p.kunci && (!m || m.dead || m.kebal || (!this.terlihat(p, m) && (p.kunciB = (p.kunciB || 0) + dt) > 1.5) || jrk(p, m) > R * 1.9)) { p.kunci = null; p.kunciB = 0; } if (bisa(m)) { p.gt = m.id; return; }
    const q = p.gt && this.get(p.gt); if (p.gt && !bisa(q, 1.06)) p.gt = null; if ((p.gtS = (p.gtS || 0) - dt) > 0 && p.gt) return; p.gtS = 0.25; const skor = (q) => kulit(p.x, p.z, q) - (1 - q.hp / q.maxHp) * 9 + (q.unit ? (q.kind === 'perahu' ? 7 : 11) : 0) + (this.larasKe(p, q.x, q.z) < 1 ? 5 : 0) + (q.shield > 0 ? 14 : 0) + (q.unit && q.kind !== 'perahu' && this.armada && !this.armada.dikawal(q) ? 16 : 0) - (q.id === p.gt ? (p.rem ? (p.input.fire ? 18 : 11) : 7) : 0); let b = null, s = 1e9; for (const e of this.sasaran(p)) if (bisa(e)) { const k = skor(e); if (k < s) { s = k; b = e; } } p.gt = b ? b.id : null;
  }
  /** titik di depan sasaran bergerak supaya peluru bertemu */
  duga(p, q, v) { if (!q.speed) return { x: q.x, z: q.z }; const f = maju(q.yaw); let t = jrk(p, q) / v; for (let i = 0; i < 2; i++) { const x = q.x + f.x * q.speed * t, z = q.z + f.z * q.speed * t; t = Math.hypot(x - p.x, z - p.z) / v; } return { x: q.x + f.x * q.speed * t, z: q.z + f.z * q.speed * t }; }
  senjata(p, dt) {
    const G = p.gun, S = p.st; p.gunCd -= dt * (S.amuk?.rate || 1) * (p.mod.rate || 1); if (!p.local) { p.ay = wrap(p.ay + clamp(wrap((p.ayT ?? p.yaw) - p.ay), -2.6 * dt, 2.6 * dt)); return; }
    this.bidik(p, dt); const q = p.gt && this.get(p.gt), T = q ? this.duga(p, q, G.v || 900) : null, a = T ? arahKe(T.x - p.x, T.z - p.z) : p.yaw, v = G.j === 'besar' ? 1.5 : 2.8; p.ay = wrap(p.ay + clamp(wrap(a - p.ay), -v * dt, v * dt)); p.ayT = a;
    if (p.input.fire && p.gunCd <= 0 && !(S.jam > 0) && !S.selam && !S.tabrak && !S.sembur && !(S.stun > 0) && (!q || Math.abs(wrap(a - p.ay)) < 0.22 || G.sudut === 'sisi')) { let x, z; if (T) { x = T.x; z = T.z; } else { const f = maju(p.ay); x = p.x + f.x * this.jangkau(p) * 0.8; z = p.z + f.z * this.jangkau(p) * 0.8; } p.gunCd = G.isi; this.salvo(p, x, z, q ? q.id : null, true); }
    for (let i = 0; i < 3; i++) p.cd[i] = Math.max(0, p.cd[i] - dt); p.mslCd -= dt; p.flrCd -= dt; const m = p.msl, f = p.flr; if (p.ammoM < m.n && (p.relM += dt) > m.reload) { p.relM = 0; p.ammoM++; } if (p.ammoF < f.n && (p.relF += dt) > f.reload) { p.relF = 0; p.ammoF++; }
    if (m.n) { const s = this.incar(p); if (s !== p.lock) { p.lock = s; p.lockT = 0; } p.lockT = s ? Math.min(1, p.lockT + dt / m.lock) : 0; p.terkunci = p.lockT >= 1; }
  }
  incar(p) { const R = p.msl.range, ok = (q) => q && !q.dead && !q.kebal && !q.st?.selam && this.terlihat(p, q) && jrk(p, q) < R; for (const i of [p.kunci, p.lock]) { const q = i && this.get(i); if (ok(q) && (!q.unit || q.kind !== 'perahu')) return q.id; } let b = null, m = R; for (const q of this.musuh(p)) { const d = jrk(p, q); if (d < m && ok(q)) { m = d; b = q; } } if (!b) { const q = this.get(p.gt); if (ok(q)) b = q; } return b ? b.id : null; }
  gunDmg(p) { const S = p.st; return p.gun.dmg * p.gunK * (S.amuk?.dmg || 1) * (S.amb > 0 ? S.ambK : 1); }
  /** satu salvo ke titik x,z; dijalankan di semua HP, luka hanya dihitung pemiliknya */
  salvo(p, x, z, qid, local) {
    const G = p.gun, S = p.st; if (S.hal) S.hal = null; p.seenT = this.t + 2; if (!local) { p.ayT = arahKe(x - p.x, z - p.z); p.ay = p.ayT; } const dmg = this.gunDmg(p); if (local) S.amb = 0; this.emit('salvo', { p, x, z, q: qid, local, G });
    if (G.langsung) { const d = Math.hypot(x - p.x, z - p.z) || 1; this.kilatan(p, { x: (x - p.x) / d, z: (z - p.z) / d }, this.jangkau(p) + 1, dmg, G, 'kanon', qid && this.get(qid)); return; }
    const n = Math.max(1, Math.round(G.n * this.larasKe(p, x, z))), beda = G.j === 'kecil' ? 0.085 : G.n > 4 && G.sudut === 'sisi' ? 0.07 : 0.05; for (let i = 0; i < n; i++) { const f = () => p.dead || this.tembak(p, { x, z, i, n, dmg, G, q: qid }); if (i) this.later(i * beda, f); else f(); }
  }
  tembak(p, { x, z, i, n, dmg, G, q, how = 'kanon', extra }) {
    const f = maju(p.yaw), o = ((i + 0.5) / n - 0.5) * p.pj * 0.72, x0 = p.x + f.x * o, z0 = p.z + f.z * o, D = Math.hypot(x - p.x, z - p.z), e = G.sp * (0.35 + 0.75 * D / G.len) * (p.rem ? 0.55 : 1) + (p.aimErr || 0) * D, a = this.rng() * 6.283, r = Math.sqrt(this.rng()) * e, X = x + Math.cos(a) * r + f.x * o * 0.35, Z = z + Math.sin(a) * r + f.z * o * 0.35; return this.peluru(p, { x: x0, z: z0, X, Z, v: G.v, dmg, r: G.r, G, i, n, tgt: G.turn ? q : null, turn: G.turn || 0, how, ...extra });
  }
  /** b: dari x,z ke X,Z. Peluru melengkung; b.datar = menyusur air dan kena apa pun di jalurnya */
  peluru(o, b) { const d = Math.hypot(b.X - b.x, b.Z - b.z) || 0.1, k = b.G?.j; b.o = o; b.dx = (b.X - b.x) / d; b.dz = (b.Z - b.z) / d; b.D = d; b.s = 0; b.y0 = b.y0 ?? (o.unit ? (o.kind === 'perahu' ? 1.2 : 4) : 1.7); b.y = b.y0; b.H = b.datar ? 0.4 : d * (k === 'besar' ? 0.17 : k === 'roket' ? 0.3 : k === 'panah' ? 0.16 : k === 'kecil' ? 0.025 : k === 'rudal' ? 0.05 : 0.09); this.bullets.push(b); this.emit('shot', { p: o, b }); return b; }
  /** tembakan seketika: laser, petir (meloncat), rel (menembus) */
  kilatan(p, a, len, dmg, G, how, q0) {
    const from = { x: p.x + a.x * p.lb * 0.4, z: p.z + a.z * p.lb * 0.4 }; let L = len; { let t = 0; for (let n = 0; n < 60 && t < len; n++) { const x = from.x + a.x * t, z = from.z + a.z * t, d = this.laut.baca(this.laut.d, x, z); if (d <= 0.05 && this.laut.tinggi(x, z) > 2) { L = t; break; } t += Math.max(0.6, d); } } const kena = []; for (const q of this.sasaran(p)) { if (q.st?.selam) continue; const k = clamp((q.x - from.x) * a.x + (q.z - from.z) * a.z, 0, L); let m = 9; for (const e of [-0.4, -0.2, 0, 0.2, 0.4]) m = Math.min(m, kulit(from.x + a.x * clamp(k + e * q.pj, 0, L), from.z + a.z * clamp(k + e * q.pj, 0, L), q)); if (m < (G.lebar || 0.3)) kena.push([k, q]); } if (q0 && !G.tembus && kena.some((k) => k[1] === q0)) { const k = kena.find((k) => k[1] === q0); kena.length = 0; kena.push(k); } kena.sort((u, v) => u[0] - v[0]);
    let end = L; if (!G.tembus && kena.length) { end = kena[0][0]; kena.length = 1; } const jalan = [{ x: from.x, z: from.z, y: 2.2 }, { x: from.x + a.x * end, z: from.z + a.z * end, y: 1.3 }];
    if (G.chain && kena.length) { let c = kena[0][1]; const sudah = [c]; for (let i = 0; i < G.chain; i++) { let b = null, m = 15; for (const q of this.sasaran(p)) { const d = jrk(c, q); if (!sudah.includes(q) && !q.st?.selam && d < m) { m = d; b = q; } } if (!b) break; sudah.push(b); kena.push([0, b, 0.6]); jalan.push({ x: b.x, y: 1.4, z: b.z }); c = b; } }
    this.emit('garis', { p, jalan, G, how }); for (const [, q, k = 1] of kena) { this.emit('hit', { q, by: p, x: q.x, y: 1.4, z: q.z, how }); if (p.local) this.deal(q, dmg * k * (G.exec && !q.unit && q.hp < q.maxHp * 0.4 ? 1 + G.exec : 1), p, how, G); } return kena.length;
  }
  stepPeluru(dt) {
    let w = 0; const T = [...this.kapal.values(), ...this.units.values()].filter((q) => !q.dead && !q.st?.selam);
    for (const b of this.bullets) {
      const L = b.v * dt; if (b.tgt) { const q = this.get(b.tgt); if (q && !q.dead) { const x = q.x - b.x, z = q.z - b.z, l = Math.hypot(x, z) || 1, k = Math.min(1, b.turn * dt); b.dx += (x / l - b.dx) * k; b.dz += (z / l - b.dz) * k; const n = Math.hypot(b.dx, b.dz) || 1; b.dx /= n; b.dz /= n; } }
      b.x += b.dx * L; b.z += b.dz * L; b.s += L; const u = Math.min(1, b.s / b.D), y = b.y0 * (1 - u) + 0.2 * u + 4 * b.H * u * (1 - u); b.dy = (y - b.y) / L; b.y = y; let end = null;
      if (y < 3.2 && b.s > 1.5) for (const q of T) if (q.team !== b.o.team && q !== b.o && !b.lewat?.has(q) && Math.abs(q.x - b.x) + Math.abs(q.z - b.z) < q.pj + 3 && kulit(b.x, b.z, q) < (b.besar || 0.25) + L * 0.5) { if (q.kebal) { end = 'air'; break; } this.emit('hit', { q, by: b.o, x: b.x, y: Math.max(0.6, y), z: b.z, b }); if (b.o.local) this.deal(q, b.dmg * (b.exec && !q.unit && q.hp < q.maxHp * 0.4 ? 1 + b.exec : 1), b.o, b.how, b); if (b.r > 1.3) this.ledak(b.x, y, b.z, b.r, b.dmg * 0.4, b.o, b.how, b, q); if (b.lewat) b.lewat.add(q); else { end = 'kena'; break; } }
      if (!end) { const d = this.laut.baca(this.laut.d, b.x, b.z); if (d < 0 && y < this.laut.tinggi(b.x, b.z) + 0.2) { end = 'darat'; this.emit('spark', { x: b.x, y: Math.max(0.5, y), z: b.z, b }); if (b.r > 1.3) this.ledak(b.x, y, b.z, b.r, b.dmg * 0.6, b.o, b.how, b); } else if (b.s >= b.D || Math.abs(b.x) > this.laut.hx || Math.abs(b.z) > this.laut.hz) { end = 'air'; this.emit('cebur', { x: b.x, z: b.z, b }); if (b.r) this.ledak(b.x, 0, b.z, b.r, b.dmg * 0.6, b.o, b.how, { ...b, air: 1 }); } }
      if (!end) this.bullets[w++] = b;
    }
    this.bullets.length = w;
  }
  /** ledakan melukai semua lawan di dalam jari-jari r */
  ledak(x, y, z, r, dmg, by, how, o = {}, kecuali) { this.emit('ledak', { x, y, z, r, by, how, o }); if (!by.local) return; for (const q of this.sasaran(by)) { if (q === kecuali || (q.st?.selam && how !== 'ranjau')) continue; const d = Math.max(0, kulit(x, z, q)); if (d < r) this.deal(q, dmg * (1 - 0.55 * d / r), by, how, o); } }
  /** luka dari penembak lokal; korban lokal langsung kena, korban jauh lewat jaringan */
  deal(q, dmg, by, how, o = {}) {
    if (q.dead || q.kebal || this.over) return; const m = by.mod || {}; let crit = false, mantul = false; dmg *= this.power(by);
    if (!by.unit) {
      const T = this.tanda[by.team]; if (T && T.t > this.t && !q.unit) dmg *= T.amp; if (how === 'rudal' && m.msl) dmg *= m.msl; if (how === 'torpedo' && m.trp) dmg *= m.trp; if (m.crit && how === 'kanon' && this.rng() < m.crit) { dmg *= 1.7; crit = true; } if (q.unit && how !== 'kanon' && (q.kind === 'menara' || q.kind === 'markas')) dmg *= 0.7;
      if (how === 'kanon' && !q.unit) {   // haluan tegak lurus = peluru memantul; lambung = luka penuh
         const c = Math.abs(Math.cos(wrap(arahKe(q.x - by.x, q.z - by.z) - q.yaw))); dmg *= 1.1 - 0.32 * c * c; mantul = c > 0.93; }
      by.dealt += dmg; if (m.steal && !by.dead) this.sembuh(by, dmg * m.steal * (q.unit ? 0.4 : 1), by);
    }
    let ef = o.efek; if (!ef && !q.unit) { if (how === 'torpedo') ef = ['bocor', 5]; else if ((o.G?.j === 'besar' || o.G?.j === 'roket' || how === 'artileri') && this.rng() < 0.16) ef = ['api', 4]; }
    this.emit('dmg', { q, dmg, by, crit, how, mantul }); if (q.local) this.luka(q, dmg, by.id, how, ef); else this.emit('netdmg', { to: q.id, dmg, by: by.id, how, efek: ef });
  }
  luka(p, dmg, by, how, efek) {
    if (p.dead || this.over) return; if (p.unit) return this.armada?.luka(p, dmg, by); const S = p.st, m = p.mod;
    if (how !== 'kandas' && how !== 'api') { if (p.shield > 0 || S.kebal > 0) return this.emit('kebal', { p }); if (how === 'kanon' && m.dodge && this.rng() < m.dodge) return this.emit('meleset', { p }); if (how === 'torpedo' && m.apung && this.rng() < 0.6) return this.emit('meleset', { p }); if (how === 'ranjau' && m.apung) return this.emit('meleset', { p }); dmg *= (m.arm || 1) * (S.tahan > 0 ? S.tahanK : 1); if (efek) this.efek(p, efek, by); if (m.duri && by != null && how === 'kanon') { const k = this.get(by); if (k && !k.unit && jrk(k, p) < 20) this.deal(k, dmg * m.duri / this.power(p), p, 'duri'); } if (S.per > 0) { const a = Math.min(S.per, dmg); S.per -= a; dmg -= a; this.emit('perisai', { p, a }); } }
    p.hp -= dmg; p.taken += dmg; if (by != null) { p.lastBy = by; p.lastT = this.t; if (how !== 'api') p.lastHow = how; p.bantu.set(by, this.t); } this.emit('hurt', { p, dmg, by, how }); if (p.hp <= 0) { const k = by ?? (this.t - p.lastT < 9 ? p.lastBy : null); this.karam(p, k, by == null && k != null ? p.lastHow : how); }
  }
  /** efek = [jenis, lama, x, z]: jam jurus & meriam macet, slow lambat, stun berhenti, api, bocor, tarik ke x,z, tantang */
  efek(p, [k, t, x, z], by) { const S = p.st; if (S.kebal > 0) return; if (k === 'jam') { S.jam = Math.max(S.jam, t); S.slow = Math.max(S.slow, t); S.sembur = null; } if (k === 'slow') S.slow = Math.max(S.slow, t); if (k === 'stun') { S.stun = Math.max(S.stun, t); S.tabrak = null; p.speed *= 0.3; } if (k === 'api') { S.api = Math.max(S.api, t); S.apiBy = by; } if (k === 'bocor') { S.bocor = Math.max(S.bocor, t); S.apiBy = by; } if (k === 'tarik' && Number.isFinite(x + z)) { S.tarik = { t: 0.9, x, z }; S.stun = Math.max(S.stun, 0.5); } if (k === 'tantang') { S.tantang = t; S.tantangId = by; } this.emit('efek', { p, k, t }); }
  karam(p, by, how, daftar) {
    if (p.dead) return; p.dead = true; p.hp = 0; p.respawn = this.mode?.jalur ? 6 + p.lv * 1.1 : RESPAWN; p.deaths++; p.streak = 0; p.input.fire = false; const k = by != null ? this.get(by) : null; if (k && !k.unit && k !== p) { k.kills++; k.streak++; if (k.local) { this.gainXp(k, 105 + p.lv * 13); if (k.mod.killheal && !k.dead) this.sembuh(k, k.maxHp * k.mod.killheal); } }
    const bantu = []; for (const [id, t] of daftar ? daftar.map((i) => [i, this.t]) : p.bantu) { const q = this.kapal.get(id); if (q && q !== k && this.t - t < 10 && q.team !== p.team) { q.assists++; bantu.push(q); if (q.local) this.gainXp(q, 50); } } this.kawan = this.kawan.filter((d) => d.o !== p); this.emit('death', { p, by: k || null, how, bantu, local: p.local });
  }
  /** pakai jurus ke-i. aim = {x,z} titik bidik dunia, atau kosong untuk bidik otomatis. true kalau jadi. */
  cast(p, i, aim) {
    const s = p.sk[i]; if (!s || p.dead || this.over || p.cd[i] > 0 || p.st.jam > 0 || p.st.stun > 0 || (i === 2 && p.lv < ULTI_LV)) return false; let q = null, x, z; const R = this.jarakJurus(p, s), f = maju(p.yaw);
    if (aim) { x = aim.x; z = aim.z; let m = 6; for (const e of this.sasaran(p)) { const d = kulit(x, z, e); if (d < m && this.terlihat(p, e)) { m = d; q = e; } } if (!q) { const a = Math.hypot(x - p.x, z - p.z) || 1; let c = 0.94; for (const e of this.musuh(p)) { const d = jrk(p, e), k = ((e.x - p.x) * (x - p.x) + (e.z - p.z) * (z - p.z)) / d / a; if (d < R && k > c && this.terlihat(p, e)) { c = k; q = e; } } } }
    else { q = this.pilihJurus(p, R); if (q) ({ x, z } = this.duga(p, q, s.v || (s.k === 'artileri' ? R / (s.jeda || 1.4) : 60))); else { x = p.x + f.x * R * 0.7; z = p.z + f.z * R * 0.7; } }
    const d = Math.hypot(x - p.x, z - p.z); if (d > R) { x = p.x + (x - p.x) / d * R; z = p.z + (z - p.z) / d * R; } p.cd[i] = s.cd * (p.mod.cdr || 1) * (1 - 0.02 * (p.lv - 1)); this.jalankan(p, i, q ? q.id : null, [x, z], this.seq++, true); return true;
  }
  jarakJurus(p, s) { return s.len || (s.k === 'rudal' ? (s.far ? 74 : 54) : s.k === 'udara' ? 72 : s.k === 'artileri' ? 48 : s.k === 'pusaran' ? 28 : s.k === 'tabrak' ? s.sp * s.t : s.r || 40); }
  pilihJurus(p, R) { const g = this.get(p.kunci) || this.get(p.gt); if (g && !g.dead && jrk(p, g) < R && this.terlihat(p, g) && (!g.unit || !this.musuh(p).some((q) => jrk(p, q) < R && this.terlihat(p, q)))) return g; let b = null, m = 1e9; for (const q of this.sasaran(p)) { const d = jrk(p, q); if (d > R || !this.terlihat(p, q)) continue; const s = d + (q.unit ? 40 : 0) - (1 - q.hp / q.maxHp) * 12; if (s < m) { m = s; b = q; } } return b; }
  jalankan(p, i, qid, pt, no, local) { const s = p.sk[i]; if (!s || !JURUS[s.k]) return; if (!DIAM.includes(s.k)) { p.st.hal = null; p.seenT = this.t + 2; } this.emit('skill', { p, i, s, q: qid, pt, no, local }); JURUS[s.k](this, p, s, { q: qid && this.get(qid), x: pt[0], z: pt[1], a: arahKe(pt[0] - p.x, pt[1] - p.z), id: `${p.id}_${no}_` }); }
  // ===== rudal pengunci & umpan =====
  lepasRudal(p) { if (p.dead || p.st.jam > 0 || !p.terkunci || !p.lock || p.ammoM < 1 || p.mslCd > 0) return false; const m = p.msl; p.mslCd = 0.8; p.seenT = this.t + 2; for (let i = 0; i < m.multi && p.ammoM > 0; i++) { p.ammoM--; this.addRudal({ id: `${this.prefix}${this.seq++}`, owner: p.id, target: p.lock, lv: p.up.missile, side: i % 2 ? 1 : -1, local: true }); } p.lockT = 0; p.terkunci = false; return true; }
  addRudal({ id, owner, target, lv, side, local, s, up = 0 }) { const p = this.kapal.get(owner); if (!p) return; const q = this.get(target), S = s || MISSILE[lv], a = q ? arahKe(q.x - p.x, q.z - p.z) + side * (0.5 + up) : p.yaw, f = maju(a), m = { id, owner, target, lv, side, local, jurus: !!s, s: S, x: p.x + f.x, y: 1.8, z: p.z + f.z, dx: f.x, dy: 0.9, dz: f.z, v: 7, t: 0, seen: new Set() }; this.missiles.push(m); this.emit('missile', { m, p }); return m; }
  lepasUmpan(p) { if (p.dead || p.ammoF < 1 || p.flrCd > 0) return false; p.ammoF--; p.flrCd = 0.8; this.addUmpan(p); this.emit('flare', { p, local: true }); return true; }
  addUmpan(p) { for (let i = 0; i < 6; i++) { const a = i * 1.047 + 0.4; this.umpan.push({ x: p.x + Math.cos(a) * 7, y: 5, z: p.z + Math.sin(a) * 7, t: 3, by: p.id, id: 'u' + this.seq++ }); } p.flareT = this.t; }
  stepRudal(dt) {
    let w = 0; for (const m of this.missiles) {
      m.t += dt; m.v += (m.s.speed - m.v) * (1 - Math.exp(-1.5 * dt)); const o = this.kapal.get(m.owner); let q = m.decoy ? this.umpan.find((f) => f.id === m.decoy) : m.target != null ? this.get(m.target) : null, end = null;
      if (!m.decoy && q && !q.dead && !q.unit && m.local) { if (q.flareT > this.t - 2.4 && !m.seen.has(q.flareT) && jrk(m, q) < 34) { m.seen.add(q.flareT); if (this.rng() < q.flr.chance) { const f = this.umpan.filter((f) => f.by === q.id); if (f.length) { m.decoy = f[(this.rng() * f.length) | 0].id; this.emit('decoy', { m, q }); } } } if (((q.st.hal && jrk(m, q) > 10) || q.st.selam) && !m.lepas) { m.lepas = true; m.target = null; } if (q.mod.slip && !m.slip) { m.slip = 1; if (this.rng() < q.mod.slip) { m.target = null; this.emit('decoy', { m, q }); } } }
      if (m.local && !m.cek) for (const c of this.kapal.values()) if (!c.dead && o && c.team !== o.team && c.mod.ciws && jrk(m, c) < 15) { m.cek = 1; if (this.rng() < 0.45) { end = 'tembak'; this.emit('ciws', { p: c, m }); } break; }
      const naik = m.t < 0.55, ty = naik ? 6 : q ? Math.max(1.2, Math.min(5, jrk(m, q) * 0.3)) : 1; if (q && !q.dead) { const x = q.x - m.x, z = q.z - m.z, l = Math.hypot(x, z) || 1, h = Math.hypot(m.dx, m.dz) || 1, c = (x * m.dx + z * m.dz) / l / h, a = Math.acos(clamp(c, -1, 1)), k = a < 1e-3 ? 1 : Math.min(1, m.s.turn * dt / a); if (m.t > 0.35) { m.dx += (x / l - m.dx) * k; m.dz += (z / l - m.dz) * k; } if (m.decoy ? l < 2 : kulit(m.x, m.z, q) < 0.5 + m.v * dt) end ||= m.decoy ? 'decoy' : 'hit'; }
      const n = Math.hypot(m.dx, m.dz) || 1; m.dx /= n; m.dz /= n; m.x += m.dx * m.v * dt; m.z += m.dz * m.v * dt; const y = m.y + (ty - m.y) * Math.min(1, dt * (naik ? 5 : 2.2)); m.dy = (y - m.y) / (m.v * dt + 1e-6); m.y = y; const d = this.laut.baca(this.laut.d, m.x, m.z); if (!end && d < 0 && this.laut.tinggi(m.x, m.z) > m.y + 0.5 && m.t > 0.3) end = 'wall'; if (!end && m.t > (m.s.far ? 5.5 : 4.2)) end = 'out';
      if (end && (m.local || m.t > 6.5)) { if (end === 'hit' && m.local && o && q) this.deal(q, m.s.dmg * (m.s.exec && !q.unit && q.hp < q.maxHp * 0.4 ? 1 + m.s.exec : 1), o, 'rudal', { efek: m.s.efek }); this.emit('mend', { m, kind: end, local: m.local }); continue; } this.missiles[w++] = m;
    } this.missiles.length = w;
  }
  akhirRudal(id, kind, x, z) { const i = this.missiles.findIndex((m) => m.id === id); if (i < 0) return; const m = this.missiles[i]; Object.assign(m, { x, z }); this.missiles.splice(i, 1); this.emit('mend', { m, kind, local: false }); }
  datang(p) { let d = 1e9, r = null; for (const m of this.missiles) if (m.target === p.id && !m.decoy) { const e = jrk(m, p); if (e < d) { d = e; r = m; } } return r ? { m: r, d } : null; }
  /** torpedo lawan yang mengarah ke p: {t, d} */
  torpedoKe(p) { let b = null, m = 26; for (const t of this.torp) { if (t.o.team === p.team || t.s0 < 1) continue; const x = p.x - t.x, z = p.z - t.z, k = x * t.dx + z * t.dz; if (k < 0 || k > m) continue; if (Math.abs(x * t.dz - z * t.dx) < p.pj * 0.6 + 1.5) { m = k; b = t; } } return b ? { t: b, d: m } : null; }
  skor(team) { let s = 0; for (const p of this.kapal.values()) if (p.team === team) s += p.kills; return s; }
  papan() { return [...this.kapal.values()].sort((a, b) => b.kills * 2 + b.assists - a.kills * 2 - a.assists || a.deaths - b.deaths || b.dealt - a.dealt); }
}
