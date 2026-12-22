import fs from 'node:fs'; import { SDF } from '../src/sim/sdf.js';
export const arena = (m) => { const d = `public/assets/maps/${m}/`; return new SDF(JSON.parse(fs.readFileSync(d + 'room.json')), new Uint8Array(fs.readFileSync(d + 'sdf.bin'))); };
export const sdf = arena('kamar');
