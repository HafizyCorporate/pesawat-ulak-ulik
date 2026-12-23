import assert from 'node:assert/strict'; import { arena, meta, seeded } from './sdf.js'; import { World } from '../src/sim/world.js'; import { Bot } from '../src/sim/ai.js'; import { MODES, JETS } from '../src/sim/data.js';
/** jalankan satu pertandingan penuh bot, pastikan tidak ada yang keluar arena atau NaN */
export function tanding(map, mode, lv, seed, detik) {
  const sdf = arena(map), M = MODES[mode], w = new World({ sdf, mode: M, rng: seeded(seed * 7919), asap: meta(map).asap }), J = Object.keys(JETS), n = M.bots + 1, bots = [], c = { how: {}, crash: 0, skill: 0, bangunan: 0, tank: 0 };
  for (let i = 0; i < n; i++) bots.push(new Bot(w, w.addPlane({ id: 'p' + i, name: 'B' + i, jet: J[(i * 7 + seed * 3) % J.length], team: M.teams ? (i < n / 2 ? 'A' : 'B') : undefined, bot: true, up: { gun: 2, missile: 1, flare: 1 } }), lv, i));
  w.on('death', (e) => (c.how[e.how] = (c.how[e.how] || 0) + 1)).on('crash', () => c.crash++).on('skill', () => c.skill++).on('unitmati', ({ u }) => (u.kind === 'tank' ? c.tank++ : c.bangunan++));
  for (let i = 0; i < detik * 60 && !w.menang; i++) { for (const b of bots) b.update(1 / 60); w.step(1 / 60); for (const p of w.planes.values()) if (!p.dead) { assert.ok(Number.isFinite(p.x + p.y + p.z + p.yaw + p.pitch + p.speed + p.hp), 'angka rusak ' + p.jet); assert.ok(Math.abs(p.x) < sdf.hx && Math.abs(p.z) < sdf.hz && p.y > 0 && p.y < sdf.H && sdf.sample(p.x, p.y, p.z) > -0.6, `${p.jet} keluar ${p.x},${p.y},${p.z}`); } }
  c.jatuh = Object.values(c.how).reduce((a, b) => a + b, 0); c.t = Math.round(w.t); c.menang = w.menang; console.log(map, mode, lv, JSON.stringify(c)); return { w, c, n };
}
