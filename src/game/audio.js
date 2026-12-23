// Suara perang laut: rekaman asli di assets/suara (tools/suara.py), suara awak (tools/radio.py), musik di assets/musik.
import { S } from './save.js';
let C, M, FX, LIM, MG, RG, on = 0.8, mv = 0.6, song = null, want = null, eng = null, amb = null, spr = null, ready = null, radioT = 0, radioQ = [], busy = 0, ev = 0;
const MUS = { perang1: 57.3134, perang2: 56.8421, perang3: 60, menu: 50 }, LOOP = { laut_karang: 20, laut_dermaga: 20, laut_beku: 20, laut_badai: 20, mlayar: 8, muap: 8, mdiesel: 8, mturbin: 8, mselam: 8, api: 5 }, bufs = new Map(), loops = {}, last = {}, vars = {}, beams = new Map();
const v = () => C.currentTime, pick = (n) => { if (spr.s[n]) return n; const l = vars[n]; if (!l) return null; let i = (Math.random() * l.length) | 0; if (l.length > 1 && l[i] === last['_' + n]) i = (i + 1) % l.length; return (last['_' + n] = l[i]); };
const dec = async (f) => C.decodeAudioData(await (await fetch('assets/' + f)).arrayBuffer());
async function berkas(f) { const [b, j] = await Promise.all([dec(`suara/${f}.mp3`), fetch(`assets/suara/${f}.json`).then((r) => r.json())]), d = b.getChannelData(0); let m = 0, k = 0; for (let i = 0; i < b.sampleRate * 0.25; i++) if (Math.abs(d[i]) > m) { m = Math.abs(d[i]); k = i; } let o = k / b.sampleRate - j.tanda; if (Math.abs(o) > 0.12) o = 0; for (const n in j.s) { (vars[n.replace(/_?\d+$/, '')] ||= []).push(n); spr.s[n] = [b, j.s[n][0] + o, j.s[n][1]]; } }
async function load() { spr = { s: {} }; await Promise.all([berkas('efek'), berkas('radio').catch((e) => console.warn('radio', e.message)), lup('api')]); }
const antre = {}, lup = (n) => (antre[n] ||= dec(`suara/${n}.mp3`).then((b) => (loops[n] = b)).catch((e) => { delete antre[n]; console.warn('putaran', n, e.message); }));
function loopSrc(n) { const s = C.createBufferSource(); s.buffer = loops[n]; s.loop = true; s.loopStart = 0.1; s.loopEnd = 0.1 + LOOP[n]; return s; }
const gain = (x, to) => { const g = C.createGain(); g.gain.value = x; if (to) g.connect(to); return g; };
export const Sound = {
  init() {
    if (C) { C.state === 'suspended' && C.resume(); return; } const X = window.AudioContext || window.webkitAudioContext; if (!X) return; C = new X({ latencyHint: 'interactive' });
    LIM = C.createDynamicsCompressor(); LIM.threshold.value = -9; LIM.knee.value = 6; LIM.ratio.value = 9; LIM.attack.value = 0.002; LIM.release.value = 0.16; LIM.connect(C.destination); M = gain(on, LIM); FX = gain(1, M); RG = gain(1, M); MG = gain(mv * 0.5, LIM); ready = load().catch((e) => console.warn('suara', e.message));
  },
  volume(x) { on = x; if (M) M.gain.value = x; }, music(x) { mv = x; if (MG) MG.gain.setTargetAtTime(mv * 0.5, v(), 0.1); },
  /** putar lagu latar berulang mulus; null = berhenti */
  async play(name) {
    want = name; if (!C || song?.name === name) return; const stop = (s) => { if (!s) return; s.g.gain.setTargetAtTime(0, v(), 0.35); setTimeout(() => { try { s.s.stop(); } catch { /* sudah berhenti */ } s.g.disconnect(); }, 1800); }; if (!name) { stop(song); song = null; return; }
    try { let b = bufs.get(name); if (!b) { b = await dec(`musik/${name}.mp3`); if (bufs.size > 1) bufs.delete(bufs.keys().next().value); bufs.set(name, b); } if (want !== name || song?.name === name) return; stop(song); const s = C.createBufferSource(), g = gain(0.0001, MG); s.buffer = b; if (MUS[name]) { s.loop = true; s.loopStart = 0.1; s.loopEnd = 0.1 + MUS[name]; } g.gain.setValueAtTime(0.0001, v()); g.gain.linearRampToValueAtTime(1, v() + 0.4); s.connect(g); s.start(v(), 0.1); song = { name, s, g }; if (!MUS[name]) s.onended = () => { if (song?.s === s) song = null; }; } catch (e) { console.warn('musik', name, e.message); }
  },
  suspend(s) { if (C) s ? C.suspend() : C.resume(); },
  /** n = nama tanpa angka (varian dipilih acak); d = jarak, membuat suara lebih pelan dan lebih redam */
  sfx(n, g = 1, pan = 0, { d = 0, rate = 1, gap = 0.03, to } = {}) {
    if (!spr || g < 0.012) return null; const T = v(); if (T - (last[n] ?? -9) < gap || busy > 46) return null; const k = pick(n); if (!k) return null; last[n] = T;
    const [bf, t0, len] = spr.s[k], s = C.createBufferSource(), a = gain(g), p = C.createStereoPanner(), r = to ? rate : rate * (0.955 + Math.random() * 0.09); s.buffer = bf; s.playbackRate.value = r; p.pan.value = pan; let o = s; if (d > 14) { const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(700, 17000 * Math.exp(-d / 38)); s.connect(f); o = f; }
    o.connect(a).connect(p).connect(to || FX); s.start(T, Math.max(0, t0), len); busy++; s.onended = () => { busy--; p.disconnect(); }; return s;
  },
  /** suara penyiar markas: antre, tidak tumpang tindih; penting = memotong antrean */
  radio(n, penting) { if (!S.set.suara || !spr || !(vars[n] || spr.s[n])) return; if (penting) radioQ = radioQ.filter((x) => x.p); else if (radioQ.length > 1) return; radioQ.push({ n, p: penting, t: v() }); this.radioTick(); },
  radioTick() { if (!spr || !radioQ.length || v() < radioT) return; const q = radioQ.shift(); if (v() - q.t > 5 && !q.p) return; const s = this.sfx(q.n, 0.95, 0, { to: RG, gap: 0 }); if (!s) return; const l = (spr.s[q.n] || spr.s[last['_' + q.n]])[2]; radioT = v() + l + 0.25; FX.gain.setTargetAtTime(0.62, v(), 0.05); FX.gain.setTargetAtTime(1, v() + l, 0.2); MG.gain.setTargetAtTime(mv * 0.28, v(), 0.05); MG.gain.setTargetAtTime(mv * 0.5, v() + l, 0.3); },
  /** mesin kapal sendiri: layar dan dayung cuma air dan kayu berderit, lalu uap, diesel, turbin */
  engine(run, K) {
    if (!run || !C) { if (eng?.s) { const e = eng; e.g.gain.setTargetAtTime(0, v(), 0.1); setTimeout(() => { e.s.stop(); e.g.disconnect(); }, 600); } eng = null; return; } if (eng) return; const n = K?.selam ? 'mselam' : !K || K.era < 3 ? 'mlayar' : ['muap', 'mdiesel', 'mturbin', 'mturbin'][K.era - 3], me = (eng = { n });
    lup(n).then((b) => { if (!b || eng !== me) return; const s = loopSrc(n), f = C.createBiquadFilter(), g = gain(0, M); f.type = 'lowpass'; f.frequency.value = 900; s.connect(f).connect(g); s.start(v(), 0.1 + Math.random() * 7); Object.assign(me, { s, f, g, layar: n === 'mlayar' }); });
  },
  /** k = laju 0..1 atau -1 untuk mati, b = sedang didorong jurus */
  engSet(k, b) { if (!eng?.s || Math.abs((ev = k * 9 + (b ? 4 : 0)) - (eng.ev ?? 99)) < 0.04) return; eng.ev = ev; const T = v(), u = b ? 1 : 0, L = eng.layar; eng.g.gain.setTargetAtTime(k < 0 ? 0 : L ? 0.05 + k * 0.17 + u * 0.08 : 0.07 + k * 0.12 + u * 0.08, T, 0.35); eng.f.frequency.setTargetAtTime(L ? 1500 + k * 5000 : 420 + Math.max(0, k) * 1100 + u * 1800, T, 0.4); eng.s.playbackRate.setTargetAtTime(L ? 0.94 + k * 0.12 : 0.72 + Math.max(0, k) * 0.34 + u * 0.14, T, 0.6); },
  /** suara laut tiap medan; id = nama medan, false = berhenti */
  ambience(id) { if (!C) return; if (amb && amb.id !== id) { if (amb.s) { const a = amb; a.g.gain.setTargetAtTime(0, v(), 0.4); setTimeout(() => { a.s.stop(); a.g.disconnect(); }, 2000); } amb = null; } if (!id || amb) return; const me = (amb = { id }), n = 'laut_' + id; if (!LOOP[n]) return; lup(n).then((b) => { if (!b || amb !== me) return; const s = loopSrc(n), g = gain(0, FX); g.gain.setTargetAtTime(id === 'badai' ? 0.42 : 0.34, v(), 0.8); s.connect(g); s.start(v(), 0.1 + Math.random() * 15); Object.assign(me, { s, g }); }); },
  /** semburan api terus-menerus milik satu kapal */
  beam(id, g) { if (!loops.api) return; let b = beams.get(id); if (g > 0) { if (!b) { b = { s: loopSrc('api'), g: gain(0, FX) }; b.s.connect(b.g); b.s.start(v(), 0.1); beams.set(id, b); } b.g.gain.setTargetAtTime(g, v(), 0.04); } else if (b) { beams.delete(id); b.g.gain.setTargetAtTime(0, v(), 0.05); b.s.stop(v() + 0.4); } },
  bersih() { for (const id of [...beams.keys()]) this.beam(id, 0); this.engine(false); this.ambience(false); radioQ = []; },
  lock(k) { this.sfx(k >= 1 ? 'kuncijadi' : 'kunci', k >= 1 ? 0.3 : 0.22, 0, { gap: 0.02 }); }, ui() { this.sfx('klik', 0.5); }, geser() { this.sfx('geser', 0.4); }, ok() { this.sfx('beli', 0.7); }, no() { this.sfx('gagal', 0.6); },
};
