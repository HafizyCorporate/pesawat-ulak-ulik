// Suara perang: semua efek dari assets/suara (dibuat tools/suara.py), musik dari assets/musik.
import { S } from './save.js';
let C, M, FX, LIM, MG, RG, on = 0.8, mv = 0.6, song = null, want = null, eng = null, amb = null, spr = null, off = 0, ready = null, radioT = 0, radioQ = [], busy = 0, ev = 0;
const MUS = { perang1: 57.3134, perang2: 56.8421, perang3: 60, menu: 50 }, LOOP = { medan: 24, mjet: 4, mprop: 4, mheli: 4, sinar: 2, api: 3 }, bufs = new Map(), loops = {}, last = {}, vars = {}, beams = new Map();
const v = () => C.currentTime, pick = (n) => { if (spr.s[n]) return n; const l = vars[n]; if (!l) return null; let i = (Math.random() * l.length) | 0; if (l.length > 1 && l[i] === last['_' + n]) i = (i + 1) % l.length; return (last['_' + n] = l[i]); };
const dec = async (f) => C.decodeAudioData(await (await fetch('assets/' + f)).arrayBuffer());
async function load() {
  const [b, j] = await Promise.all([dec('suara/efek.mp3'), fetch('assets/suara/efek.json').then((r) => r.json())]), d = b.getChannelData(0); let m = 0, k = 0; for (let i = 0; i < b.sampleRate * 0.25; i++) if (Math.abs(d[i]) > m) { m = Math.abs(d[i]); k = i; } off = k / b.sampleRate - j.tanda; if (Math.abs(off) > 0.12) off = 0;
  for (const n in j.s) (vars[n.replace(/\d+$/, '')] ||= []).push(n); spr = { b, s: j.s }; await Promise.all(Object.keys(LOOP).map(async (n) => (loops[n] = await dec(`suara/${n}.mp3`)))); if (amb?.want) Sound.ambience(true); if (eng?.want) Sound.engine(true, eng.kind);
}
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
    const [t0, len] = spr.s[k], s = C.createBufferSource(), a = gain(g), p = C.createStereoPanner(), r = rate * (0.955 + Math.random() * 0.09); s.buffer = spr.b; s.playbackRate.value = r; p.pan.value = pan; let o = s; if (d > 14) { const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(650, 17000 * Math.exp(-d / 34)); s.connect(f); o = f; }
    o.connect(a).connect(p).connect(to || FX); s.start(T, Math.max(0, t0 + off), len); busy++; s.onended = () => { busy--; p.disconnect(); }; return s;
  },
  /** suara penyiar markas: antre, tidak tumpang tindih; penting = memotong antrean */
  radio(n, penting) { if (!S.set.suara || !spr || !(vars[n] || spr.s[n])) return; if (penting) radioQ = radioQ.filter((x) => x.p); else if (radioQ.length > 1) return; radioQ.push({ n, p: penting, t: v() }); this.radioTick(); },
  radioTick() { if (!spr || !radioQ.length || v() < radioT) return; const q = radioQ.shift(); if (v() - q.t > 5 && !q.p) return; const s = this.sfx(q.n, 0.95, 0, { to: RG, gap: 0 }); if (!s) return; const l = (spr.s[q.n] || spr.s[last['_' + q.n]])[1]; radioT = v() + l + 0.25; FX.gain.setTargetAtTime(0.62, v(), 0.05); FX.gain.setTargetAtTime(1, v() + l, 0.2); MG.gain.setTargetAtTime(mv * 0.28, v(), 0.05); MG.gain.setTargetAtTime(mv * 0.5, v() + l, 0.3); },
  /** kind: undefined jet, 'prop', 'heli', 'serang' */
  engine(run, kind) {
    if (!C) return; if (!run) { if (eng?.s) { const e = eng; e.g.gain.setTargetAtTime(0, v(), 0.1); setTimeout(() => { e.s.stop(); e.g.disconnect(); }, 600); } eng = null; return; } if (eng?.s) return; const n = kind === 'prop' ? 'mprop' : kind === 'heli' ? 'mheli' : 'mjet'; if (!loops[n]) { eng = { want: true, kind }; return; }
    const s = loopSrc(n), f = C.createBiquadFilter(), g = gain(0, M); f.type = 'lowpass'; f.frequency.value = 900; s.connect(f).connect(g); s.start(v(), 0.1 + Math.random() * 3); eng = { s, f, g, kind, base: kind === 'serang' ? 0.8 : 1 };
  },
  /** k = kecepatan 0..1, b = turbo 0..1, atau -1 untuk mati */
  engSet(k, b) { if (!eng?.s || Math.abs((ev = k * 9 + b * 5) - (eng.ev ?? 99)) < 0.04) return; eng.ev = ev; const T = v(), up = Math.max(0, b); eng.g.gain.setTargetAtTime(b < 0 ? 0 : 0.17 + up * 0.15, T, 0.12); eng.f.frequency.setTargetAtTime(700 + k * 1900 + up * 5200, T, 0.14); eng.s.playbackRate.setTargetAtTime(eng.base * (0.82 + k * 0.3 + up * 0.2), T, 0.2); },
  /** suara medan perang di kejauhan */
  ambience(run) { if (!C) return; if (!run) { if (amb?.s) { const a = amb; a.g.gain.setTargetAtTime(0, v(), 0.4); setTimeout(() => a.s.stop(), 2000); } amb = null; return; } if (amb?.s) return; if (!loops.medan) { amb = { want: true }; return; } const s = loopSrc('medan'), g = gain(0, FX); g.gain.setTargetAtTime(0.5, v(), 0.8); s.connect(g); s.start(v(), 0.1); amb = { s, g }; },
  /** laser terus-menerus milik satu pesawat */
  beam(id, g) { if (!loops.sinar) return; let b = beams.get(id); if (g > 0) { if (!b) { b = { s: loopSrc('sinar'), g: gain(0, FX) }; b.s.connect(b.g); b.s.start(v(), 0.1); beams.set(id, b); } b.g.gain.setTargetAtTime(g, v(), 0.04); } else if (b) { beams.delete(id); b.g.gain.setTargetAtTime(0, v(), 0.05); b.s.stop(v() + 0.4); } },
  bersih() { for (const id of [...beams.keys()]) this.beam(id, 0); this.engine(false); this.ambience(false); radioQ = []; },
  lock(k) { this.sfx(k >= 1 ? 'kuncijadi' : 'kunci', k >= 1 ? 0.3 : 0.22, 0, { gap: 0.02 }); }, ui() { this.sfx('klik', 0.5); }, geser() { this.sfx('geser', 0.4); }, ok() { this.sfx('beli', 0.7); }, no() { this.sfx('gagal', 0.6); },
};
