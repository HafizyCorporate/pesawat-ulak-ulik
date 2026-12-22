import { JETS, UPGRADES, ACC } from '../sim/data.js';
const K = 'ulakulik.v1', D = () => ({ name: 'Pilot' + (100 + Math.floor(Math.random() * 900)), coins: 300, jets: ['elang'], jet: 'elang', up: { gun: 1, missile: 0, flare: 0, armor: 0, engine: 0 }, own: {}, acc: { livery: 'polos', canopy: 'bening', stores: 'kosong', trail: 'tidak', decal: 'tidak' }, set: { quality: 'auto', invert: false, assist: true, sens: 1, vol: 0.7, server: '' }, stat: { play: 0, win: 0, kill: 0 }, seen: false });
function load() { const d = D(); try { const s = JSON.parse(localStorage.getItem(K)); if (s) { for (const k in d) if (s[k] !== undefined) d[k] = d[k] && typeof d[k] === 'object' && !Array.isArray(d[k]) ? { ...d[k], ...s[k] } : s[k]; } } catch { /* data rusak: mulai baru */ } if (!JETS[d.jet] || !d.jets.includes(d.jet)) d.jet = 'elang'; for (const k in UPGRADES) d.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(UPGRADES[k].length - 1, d.up[k] | 0)); for (const k in ACC) if (!ACC[k][d.acc[k]]) d.acc[k] = Object.keys(ACC[k])[0]; return d; }
export const S = load();
export const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch { /* penyimpanan penuh atau diblokir */ } };
export const owns = (g, id) => ACC[g][id].idr === 0 || !!S.own[g + '.' + id];
export const prof = () => ({ jet: S.jet, up: { ...S.up }, acc: { ...S.acc } });
