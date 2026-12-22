import fs from 'node:fs'; import { SDF } from '../src/sim/sdf.js';
export const sdf = new SDF(JSON.parse(fs.readFileSync('public/assets/room.json')), new Uint8Array(fs.readFileSync('public/assets/sdf.bin')));
