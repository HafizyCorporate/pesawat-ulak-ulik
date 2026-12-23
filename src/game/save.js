import { JETS, MAPS, UPGRADES, ACC, WEAPON } from '../sim/data.js';
const K = 'ulakulik.v1', D = () => ({ v: 2, name: 'Pilot' + (100 + Math.floor(Math.random() * 900)), coins: 900, jets: [], jet: 'elang', guns: [], gun: {}, up: { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0 }, own: {}, acc: Object.fromEntries(Object.keys(ACC).map((k) => [k, Object.keys(ACC[k])[0]])), map: 'kota', mode: 'perang', level: 'mudah', set: { view: 'normal', auto: 'kuat', tembak: true, musik: 0.5, quality: 'auto', invert: false, assist: true, getar: true, sens: 1, vol: 0.8, server: '' }, stat: { play: 0, win: 0, kill: 0 }, seen: 0 });
function load() {
  const d = D(); try { const s = JSON.parse(localStorage.getItem(K)); if (s) { for (const k in d) if (s[k] !== undefined) d[k] = d[k] && typeof d[k] === 'object' && !Array.isArray(d[k]) ? { ...d[k], ...s[k] } : s[k]; if (s.v !== 2) { d.v = 2; d.seen = 0; d.set.view = 'normal'; d.set.tembak = true; d.coins = Math.max(900, d.coins | 0); if (d.acc.shot === 'lasermerah') d.acc.shot = 'standar'; } } } catch { /* data rusak: mulai baru */ }
  if (!Array.isArray(d.jets)) d.jets = []; if (!Array.isArray(d.guns)) d.guns = []; for (const k in JETS) if (!JETS[k].price && !d.jets.includes(k)) d.jets.push(k); if (!MAPS[d.map]) d.map = 'kota'; if (!JETS[d.jet] || !d.jets.includes(d.jet)) d.jet = 'elang';
  for (const k in UPGRADES) d.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(UPGRADES[k].length - 1, d.up[k] | 0)); for (const k in ACC) if (!ACC[k][d.acc[k]]) d.acc[k] = Object.keys(ACC[k])[0]; return d;
}
export const S = load();
export const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch { /* penyimpanan penuh atau diblokir */ } };
export const owns = (g, id) => ACC[g][id].idr === 0 || !!S.own[g + '.' + id];
/** senjata bawaan pesawat selalu gratis untuk pesawat itu */
export const punyaGun = (g, jet = S.jet) => !WEAPON[g].price || S.guns.includes(g) || JETS[jet].gun === g;
export const gunOf = (jet = S.jet) => { const g = S.gun[jet]; return g && WEAPON[g] && punyaGun(g, jet) ? g : JETS[jet].gun; };
export const prof = () => ({ jet: S.jet, gun: gunOf(), up: { ...S.up }, acc: { ...S.acc } });
