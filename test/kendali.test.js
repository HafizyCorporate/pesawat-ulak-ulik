// Kendali pemain: kapal tidak jalan atau menembak sendiri, dan petunjuk selalu masuk akal.
import test from 'node:test'; import assert from 'node:assert/strict'; import { Dunia } from '../src/sim/dunia.js'; import { KAPAL, MODES } from '../src/sim/data.js'; import { pandu, LABEL } from '../src/ui/pandu.js'; import { lautCoba, seeded } from './bantu.js';
const dunia = (mode = 'tim') => new Dunia({ laut: lautCoba([[0, 58, 6]]), mode: MODES[mode], rng: seeded(5) });
const jalan = (w, d) => { for (let i = 0; i < d * 60; i++) w.step(1 / 60); };
const pemain = (w, k = 'penjaga', team = 'A', id = 'aku') => { const p = w.tambah({ id, name: id, kapal: k, team, up: {}, acc: {} }); return p; };
test('kapal yang dipegang pemain diam total selama tuas dilepas, juga saat didorong teman', () => {
  const w = dunia(), p = pemain(w), t = pemain(w, 'yamato', 'A', 'teman'); p.rem = true; w.lahir(p, { x: 0, z: 0, yaw: 0 }); w.lahir(t, { x: 12, z: 0, yaw: Math.PI / 2 }); jalan(w, 1); const a = [p.x, p.z]; t.input.h = Math.PI / 2; t.input.g = 1; jalan(w, 4); assert.ok(Math.hypot(p.x - a[0], p.z - a[1]) < 0.02, 'bergeser ' + Math.hypot(p.x - a[0], p.z - a[1]));
});
test('lepas tuas: semua kapal berhenti dalam dua detik dan tidak lebih dari sepanjang badannya', () => {
  for (const k of Object.keys(KAPAL)) { const w = dunia(), p = pemain(w, k); p.rem = true; w.lahir(p, { x: -60, z: 0, yaw: -Math.PI / 2 }); p.input.h = -Math.PI / 2; p.input.g = 1; jalan(w, 6); const x = p.x; assert.ok(p.speed > 3, k); p.input.h = null; p.input.g = 0; jalan(w, 2); assert.equal(p.speed, 0, k); assert.ok(p.x - x < p.pj, `${k} meluncur ${(p.x - x).toFixed(1)}`); }
});
test('ada musuh dalam jangkauan: dibidik otomatis, tapi tidak ditembak sebelum tombol ditekan', () => {
  const w = dunia(), p = pemain(w), q = pemain(w, 'yamato', 'B', 'lawan'); let n = 0; w.on('salvo', (e) => { if (e.p === p) n++; }); w.lahir(p, { x: 0, z: 0, yaw: 0 }); w.lahir(q, { x: 18, z: 0, yaw: 0 }); p.rem = true; jalan(w, 5); assert.equal(p.gt, 'lawan'); assert.equal(n, 0); p.input.fire = true; jalan(w, 1); assert.ok(n >= 1);
});
test('sasaran tidak meloncat selama tombol tembak ditahan', () => {
  const w = dunia(), p = pemain(w), a = pemain(w, 'yamato', 'B', 'a'), b = pemain(w, 'yamato', 'B', 'b'); p.rem = true; w.lahir(p, { x: 0, z: 0, yaw: 0 }); w.lahir(a, { x: 16, z: 0, yaw: 0 }); w.lahir(b, { x: -30, z: 0, yaw: 0 }); for (const q of [a, b]) { q.hp = q.maxHp = 1e6; q.shield = 0; } jalan(w, 1.5); assert.equal(p.gt, 'a'); p.input.fire = true; w.lahir(b, { x: -10, z: 0, yaw: 0 }); b.shield = 0; jalan(w, 2); assert.equal(p.gt, 'a');
});
test('petunjuk: cari musuh, tembak, benteng tanpa konvoi, dan mundur saat sekarat', () => {
  const w = dunia('perang'), p = pemain(w), q = pemain(w, 'yamato', 'B', 'lawan'), m = { w, p, t: 20, tembakT: 0 }; p.rem = true; w.lahir(p, { x: -20, z: 10, yaw: 0 }); w.lahir(q, { x: 60, z: 40, yaw: 0 }); jalan(w, 1); let o = pandu(m); assert.match(o.teks, /panah merah/); assert.ok(o.ke);
  w.lahir(q, { x: -4, z: 10, yaw: 0 }); q.shield = 0; jalan(w, 1); assert.match(pandu(m).teks, /Tekan Tembak/); const u = w.units.get('mB1l'); p.gt = u.id; assert.match(pandu(m).teks, /Tunggu perahu/); p.hp = p.maxHp * 0.2; o = pandu(m); assert.ok(o.hijau && o.ke);
});
test('semua jurus punya nama tombol pendek', () => { for (const [k, K] of Object.entries(KAPAL)) for (const s of K.sk) assert.ok(LABEL[s.k] && LABEL[s.k].length <= 12, k + ' ' + s.k); });
