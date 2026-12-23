import { test } from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { lautAsli, meta, tanding } from './bantu.js'; import { Dunia } from '../src/sim/dunia.js'; import { LANE } from '../src/sim/armada.js'; import { MODES, MAPS } from '../src/sim/data.js';
for (const m of Object.keys(MAPS)) {
  test('medan ' + m + ': berkas lengkap, jalur konvoi lapang, adil, ada tempat sembunyi', () => {
    for (const f of ['room.glb', 'lightmap.webp', 'langit.webp', 'kecil.webp', 'laut.bin', 'laut.json']) assert.ok(fs.existsSync(`public/assets/maps/${m}/${f}`), f); assert.ok(fs.existsSync(`public/assets/musik/${MAPS[m].musik}.mp3`)); assert.ok(fs.existsSync(`public/assets/suara/laut_${m}.mp3`));
    const s = lautAsli(m), w = new Dunia({ laut: s, mode: MODES.perang, kabut: meta(m).kabut }); assert.ok(w.kabut.length >= 6, 'kabut ' + w.kabut.length); for (const q of w.pickups) assert.ok(s.jarak(q.x, q.z) > 1.2, 'peti terjepit'); for (const z of LANE) for (let x = -84; x <= 84; x += 2) assert.ok(s.jarak(x, z) > 1.4, `jalur tertutup ${x},${z}: ${s.jarak(x, z).toFixed(2)}`);
    let beda = 0, n = 0, darat = 0; for (let x = -110; x <= 110; x += 4) for (let z = -60; z <= 60; z += 4) { n++; if (s.baca(s.d, x, z) < 0) darat++; if (Math.abs(s.baca(s.d, x, z) - s.baca(s.d, -x, -z)) > 2.5) beda++; } console.log(m, 'daratan', (darat / n * 100).toFixed(0) + '%', 'beda sisi', beda, '/', n); assert.ok(beda / n < 0.12, 'berat sebelah'); assert.ok(darat / n > 0.03 && darat / n < 0.35);
  });
  test('medan ' + m + ': adu armada 100 detik tidak ada yang naik ke darat', () => { const { c, n } = tanding(lautAsli(m), 'tim', 'sedang', m.length, 100, meta(m).kabut); assert.ok(c.karam >= 1); assert.ok(c.kandas < n * 10, 'sering kandas ' + c.kandas); });
}
