import fs from 'node:fs'; import zlib from 'node:zlib'; import { SDF } from '../src/sim/sdf.js';
export const meta = (m) => JSON.parse(fs.readFileSync(`public/assets/maps/${m}/room.json`));
export const arena = (m) => { const b = fs.readFileSync(`public/assets/maps/${m}/sdf.bin`); return new SDF(meta(m), new Uint8Array(b[0] === 0x1f && b[1] === 0x8b ? zlib.gunzipSync(b) : b)); };
export const seeded = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
export const sdf = arena('kota');
