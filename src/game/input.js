// Kendali: tuas sentuh, tombol layar, papan ketik, dan stik (DualSense, Xbox, dan sejenisnya lewat Gamepad API).
import { S } from './save.js'; import { Capacitor } from '@capacitor/core'; import { Haptics, ImpactStyle } from '@capacitor/haptics';
// urutan tombol baku Gamepad API: 0 bawah, 1 kanan, 2 kiri, 3 atas, 4 L1, 5 R1, 6 L2, 7 R2, 8 share, 9 options, 10 L3, 11 R3, 12-15 panah
const PAD = { 0: 'flare', 2: 's1', 3: 's2', 1: 'ulti', 4: 'missile', 5: 'ulti', 8: 'papan', 9: 'jeda', 11: 'view' }, KEY = { KeyE: 'missile', KeyF: 'flare', KeyV: 'view', KeyC: 'view', Digit1: 's1', Digit2: 's2', Digit3: 'ulti', KeyJ: 's1', KeyK: 's2', KeyL: 'ulti', Tab: 'papan' };
const kurva = (v, z = 0.07) => { const a = Math.max(0, Math.abs(v) - z) / (1 - z); return Math.sign(v) * Math.pow(a, 1.35); };
export class Input {
  constructor(root) {
    this.keys = {}; this.act = {}; this.held = new Map(); this.root = root; this.st = null; this.on = false; this.sx = this.sy = 0; this.gp = null; this.gb = []; this.jeda = null;
    const z = root.querySelector('#stick'), nub = root.querySelector('#nub'), ring = root.querySelector('#ring');
    const mv = (e) => { const s = this.st; if (!s || e.pointerId !== s.id) return; const R = s.R; let dx = (e.clientX - s.x) / R, dy = (e.clientY - s.y) / R; const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } nub.style.transform = `translate(${dx * R}px,${dy * R}px)`; this.sx = kurva(dx); this.sy = kurva(dy); };
    z.addEventListener('pointerdown', (e) => { if (this.st) return; z.setPointerCapture(e.pointerId); this.pakaiPad(false); const b = z.getBoundingClientRect(), R = ring.offsetWidth * 0.42; this.st = { id: e.pointerId, x: Math.max(b.left + R + 14, e.clientX), y: Math.min(b.bottom - R - 14, Math.max(b.top + R, e.clientY)), R }; ring.style.left = this.st.x - b.left + 'px'; ring.style.top = this.st.y - b.top + 'px'; ring.classList.add('on'); mv(e); });
    z.addEventListener('pointermove', mv); const up = (e) => { if (this.st?.id !== e.pointerId) return; this.st = null; this.sx = this.sy = 0; nub.style.transform = ''; ring.style.left = ring.style.top = ''; ring.classList.remove('on'); }; z.addEventListener('pointerup', up); z.addEventListener('pointercancel', up);
    for (const b of root.querySelectorAll('[data-act]')) { const a = b.dataset.act; b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); b.classList.add('dn'); this.held.set(e.pointerId, a); this.act[a] = true; this.getar(0.2); }); const u = (e) => { b.classList.remove('dn'); this.held.delete(e.pointerId); }; b.addEventListener('pointerup', u); b.addEventListener('pointercancel', u); }
    addEventListener('keydown', (e) => { if (!this.on || e.target.tagName === 'INPUT') return; this.keys[e.code] = true; if (e.repeat) return; if (KEY[e.code]) this.act[KEY[e.code]] = true; if (e.code === 'Escape') this.jeda?.(); if (e.code === 'Space' || e.code === 'Tab' || e.code.startsWith('Arrow')) e.preventDefault(); }); addEventListener('keyup', (e) => (this.keys[e.code] = false)); addEventListener('blur', () => this.reset());
  }
  reset() { this.keys = {}; this.act = {}; this.held.clear(); this.st = null; this.sx = this.sy = 0; const r = this.root.querySelector('#ring'); this.root.querySelector('#nub').style.transform = r.style.left = r.style.top = ''; r.classList.remove('on'); for (const b of this.root.querySelectorAll('.dn')) b.classList.remove('dn'); }
  has(a) { for (const v of this.held.values()) if (v === a) return true; if (a === 'papan') return !!(this.keys.Tab || this.gb[8]); return false; }
  take(a) { const v = this.act[a]; this.act[a] = false; return v; }
  /** baca stik sekali per bingkai; tekan(aksi) dipakai menu */
  poll() {
    let g = null; try { for (const q of navigator.getGamepads?.() || []) if (q?.connected && q.buttons.length > 9) { g = q; break; } } catch { /* tidak didukung */ } this.gp = g; if (!g) { if (this.gb.length) { this.gb = []; this.pakaiPad(false); } return []; }
    const baru = [], b = g.buttons.map((x) => x.pressed || x.value > 0.4); b.forEach((x, i) => { if (x && !this.gb[i]) baru.push(i); }); this.gb = b; const X = g.axes[0], Y = g.axes[1], d = Math.abs(X) > 0.6 ? (X > 0 ? 15 : 14) : Math.abs(Y) > 0.6 ? (Y > 0 ? 13 : 12) : 0; if (d && d !== this.gd) baru.push(d); this.gd = d; if (baru.length || Math.hypot(X, Y) > 0.3) this.pakaiPad(true); if (this.on) for (const i of baru) { if (PAD[i] === 'jeda') this.jeda?.(); else if (PAD[i]) this.act[PAD[i]] = true; } return baru;
  }
  pakaiPad(x) { if (this.pd !== x) { this.pd = x; document.body.classList.toggle('pad', x); } }
  /** getar HP dan stik; k 0..1 */
  getar(k) { if (!S.set.getar) return; const t = performance.now(); if (t - (this.gt || 0) < 60) return; this.gt = t; try { if (this.gp && this.pd) this.gp.vibrationActuator?.playEffect?.('dual-rumble', { duration: 60 + k * 240, strongMagnitude: k, weakMagnitude: Math.min(1, k * 1.3) })?.catch?.(() => {}); else if (Capacitor.isNativePlatform()) Haptics.impact({ style: k > 0.7 ? ImpactStyle.Heavy : k > 0.4 ? ImpactStyle.Medium : ImpactStyle.Light }).catch(() => {}); else if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.(8 + k * 40); } catch { /* tidak ada motor getar */ } }
  read(i) {
    const k = this.keys, g = this.pd && this.gp; let x = this.sx + (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = -this.sy + (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0); if (g) { x += kurva(g.axes[0], 0.12) + (this.gb[15] ? 1 : 0) - (this.gb[14] ? 1 : 0); y -= kurva(g.axes[1], 0.12) + (this.gb[13] ? 1 : 0) - (this.gb[12] ? 1 : 0); }
    if (S.set.invert) y = -y; i.x = Math.max(-1, Math.min(1, x * S.set.sens)); i.y = Math.max(-1, Math.min(1, y * S.set.sens)); i.fire = !!(this.has('fire') || k.Space || (g && this.gb[7])); i.boost = !!(this.has('boost') || k.ShiftLeft || k.ShiftRight || (g && this.gb[6])); i.slow = !!(k.KeyX || (g && this.gb[10]));
  }
}
