import { KAPAL, MAPS, MODES, LEVELS, UPGRADES, ACC, SENJATA, bisaPasang } from '../sim/data.js';
const K = 'ulakulik.v1', D = () => ({ v: 4, name: 'Kapten' + (100 + Math.floor(Math.random() * 900)), coins: 900, kapals: [], kapal: 'penjaga', guns: [], gun: {}, up: { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0 }, own: {}, acc: Object.fromEntries(Object.keys(ACC).map((k) => [k, Object.keys(ACC[k])[0]])), map: 'karang', mode: 'perang', level: 'mudah', set: { view: 'taktis', tembak: false, pandu: true, musik: 0.5, suara: true, quality: 'auto', getar: true, goyang: true, sens: 1, vol: 0.8, server: '' }, stat: { play: 0, win: 0, kill: 0 }, seen: 0 });
/** simpanan dari versi pesawat: koin, tingkat senjata, dan setelan ikut; pesawat yang sudah dibeli jadi koin */
function pindah(d, s) { d.v = 3; d.seen = 0; d.coins = Math.max(900, d.coins | 0) + (Array.isArray(s.jets) ? Math.max(0, s.jets.length - 3) * 700 : 0) + (Array.isArray(s.guns) ? s.guns.length * 400 : 0); d.guns = []; d.gun = {}; d.set.view = 'taktis'; if (/^Pilot\d+$/.test(d.name)) d.name = d.name.replace('Pilot', 'Kapten'); }
function load() {
  const d = D(); try { const s = JSON.parse(localStorage.getItem(K)); if (s) { for (const k in d) if (s[k] !== undefined) { if (d[k] && typeof d[k] === 'object' && !Array.isArray(d[k])) { for (const j in s[k]) if (k !== 'set' && k !== 'acc' && k !== 'up' || j in d[k]) d[k][j] = s[k][j]; } else d[k] = s[k]; } if (!(s.v >= 3)) pindah(d, s); if (!(s.v >= 4)) { d.v = 4; d.set.tembak = false; } } } catch { /* data rusak: mulai baru */ }
  if (!Array.isArray(d.kapals)) d.kapals = []; if (!Array.isArray(d.guns)) d.guns = []; d.coins = Math.max(0, d.coins | 0); for (const k in KAPAL) if (!KAPAL[k].price && !d.kapals.includes(k)) d.kapals.push(k); if (!KAPAL[d.kapal] || !d.kapals.includes(d.kapal)) d.kapal = 'penjaga'; if (!MAPS[d.map]) d.map = 'karang'; if (!MODES[d.mode]) d.mode = 'perang'; if (!LEVELS[d.level]) d.level = 'mudah'; if (!['taktis', 'jauh', 'dekat', 'anjungan'].includes(d.set.view)) d.set.view = 'taktis';
  for (const k in UPGRADES) d.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(UPGRADES[k].length - 1, d.up[k] | 0)); for (const k in ACC) if (!ACC[k][d.acc[k]] || (ACC[k][d.acc[k]].idr && !d.own[k + '.' + d.acc[k]])) d.acc[k] = Object.keys(ACC[k])[0]; return d;
}
export const S = load();
export const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch { /* penyimpanan penuh atau diblokir */ } };
export const owns = (g, id) => ACC[g][id].idr === 0 || !!S.own[g + '.' + id];
/** senjata bawaan kapal selalu gratis untuk kapal itu */
export const punyaGun = (g, kapal = S.kapal) => !SENJATA[g].price || S.guns.includes(g) || KAPAL[kapal].gun === g;
export const gunOf = (kapal = S.kapal) => { const g = S.gun[kapal]; return g && SENJATA[g] && bisaPasang(kapal, g) && punyaGun(g, kapal) ? g : KAPAL[kapal].gun; };
export const prof = () => ({ kapal: S.kapal, gun: gunOf(), up: { ...S.up }, acc: { ...S.acc } });
