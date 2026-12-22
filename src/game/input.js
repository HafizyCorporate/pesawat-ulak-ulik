import { S } from './save.js';
export class Input {
  constructor(root) {
    this.x = this.y = 0; this.keys = {}; this.act = {}; this.held = new Map(); this.root = root; this.st = null; this.on = false;
    const z = root.querySelector('#stick'), nub = root.querySelector('#nub'), ring = root.querySelector('#ring');
    const mv = (e) => { const s = this.st; if (!s || e.pointerId !== s.id) return; const R = s.R; let dx = (e.clientX - s.x) / R, dy = (e.clientY - s.y) / R; const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } nub.style.transform = `translate(${dx * R}px,${dy * R}px)`; const c = (v) => { const a = Math.max(0, Math.abs(v) - 0.07) / 0.93; return Math.sign(v) * Math.pow(a, 1.35); }; this.sx = c(dx); this.sy = c(dy); };
    z.addEventListener('pointerdown', (e) => { if (this.st) return; z.setPointerCapture(e.pointerId); const b = z.getBoundingClientRect(), R = ring.offsetWidth * 0.42; this.st = { id: e.pointerId, x: Math.max(b.left + R + 14, e.clientX), y: Math.min(b.bottom - R - 14, Math.max(b.top + R, e.clientY)), R }; ring.style.left = this.st.x - b.left + 'px'; ring.style.top = this.st.y - b.top + 'px'; ring.classList.add('on'); mv(e); });
    z.addEventListener('pointermove', mv); const up = (e) => { if (this.st?.id !== e.pointerId) return; this.st = null; this.sx = this.sy = 0; nub.style.transform = ''; ring.style.left = ring.style.top = ''; ring.classList.remove('on'); }; z.addEventListener('pointerup', up); z.addEventListener('pointercancel', up);
    for (const b of root.querySelectorAll('[data-act]')) { const a = b.dataset.act; b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); b.classList.add('dn'); this.held.set(e.pointerId, a); this.act[a] = true; }); const u = (e) => { b.classList.remove('dn'); this.held.delete(e.pointerId); }; b.addEventListener('pointerup', u); b.addEventListener('pointercancel', u); }
    const K = { KeyM: 'missile', KeyE: 'missile', KeyF: 'flare', KeyQ: 'flare', KeyV: 'view', KeyC: 'view' }; addEventListener('keydown', (e) => { if (!this.on || e.target.tagName === 'INPUT') return; this.keys[e.code] = true; if (K[e.code] && !e.repeat) this.act[K[e.code]] = true; if (e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault(); }); addEventListener('keyup', (e) => (this.keys[e.code] = false)); addEventListener('blur', () => this.reset());
    this.sx = this.sy = 0;
  }
  reset() { this.keys = {}; this.act = {}; this.held.clear(); this.st = null; this.sx = this.sy = 0; this.root.querySelector('#nub').style.transform = ''; for (const b of this.root.querySelectorAll('.dn')) b.classList.remove('dn'); }
  has(a) { for (const v of this.held.values()) if (v === a) return true; return false; }
  take(a) { const v = this.act[a]; this.act[a] = false; return v; }
  read(i) { const k = this.keys; let x = this.sx + (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = -this.sy + (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0); if (S.set.invert) y = -y; i.x = Math.max(-1, Math.min(1, x * S.set.sens)); i.y = Math.max(-1, Math.min(1, y * S.set.sens)); i.fire = !!(this.has('fire') || k.Space); i.boost = !!(this.has('boost') || k.ShiftLeft || k.ShiftRight); }
}
