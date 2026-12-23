import { test } from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { arena, meta } from './sdf.js'; import { tanding } from './bantu.js'; import { World } from '../src/sim/world.js'; import { LANE } from '../src/sim/units.js'; import { MODES, MAPS } from '../src/sim/data.js';
for (const m of Object.keys(MAPS)) {
  test('arena ' + m + ': berkas lengkap, titik muncul lapang, jalur tank bersih, tempat sembunyi ada', () => {
    for (const f of ['room.glb', 'lightmap.webp', 'langit.webp', 'kecil.webp', 'sdf.bin']) assert.ok(fs.existsSync(`public/assets/maps/${m}/${f}`), f); assert.ok(fs.existsSync(`public/assets/musik/${MAPS[m].musik}.mp3`));
    const s = arena(m), w = new World({ sdf: s, mode: MODES.perang, asap: meta(m).asap }); assert.ok(w.spawns.length >= 20, 'spawn ' + w.spawns.length); for (const q of w.spawns) assert.ok(s.sample(q.x, q.y, q.z) > 3); for (const q of w.pickups) assert.ok(s.sample(q.x, q.y, q.z) > 1.5, 'peti terjepit'); assert.ok(w.asap.length >= 8, 'asap ' + w.asap.length);
    for (const z of LANE) for (let x = -82; x <= 82; x += 2) assert.ok(s.sample(x, 3, z) > 0.8, `jalur tertutup ${x},${z}: ${s.sample(x, 3, z).toFixed(2)}`);
    // adil: kedua sisi sama persis kalau diputar setengah lingkaran
    let beda = 0, n = 0; for (let x = -100; x <= 100; x += 5) for (let z = -66; z <= 66; z += 6) for (const y of [3, 10, 18]) { n++; if (Math.abs(s.sample(x, y, z) - s.sample(-x, y, -z)) > 2.2) beda++; } console.log(m, 'spawn', w.spawns.length, 'beda sisi', beda, '/', n); assert.ok(beda / n < 0.12, 'arena berat sebelah');
  });
  test('arena ' + m + ': adu regu 1 menit tidak keluar arena', () => { const { c, n } = tanding(m, 'tim', 'sedang', m.length, 60); assert.ok(c.jatuh >= 1); assert.ok(c.crash < n * 9, 'terlalu sering nabrak ' + c.crash); });
}
