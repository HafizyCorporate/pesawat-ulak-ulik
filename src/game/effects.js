import * as THREE from 'three';
import { spriteAtlas } from './materials.js';
const MAX = 1700, CC = {};
/** satu draw call untuk semua asap, api, percikan, dan cahaya */
export class Particles {
  constructor(scene) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); this.c = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); this.r = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('ia', this.a); g.setAttribute('ic', this.c); g.setAttribute('ir', this.r); g.instanceCount = 0; this.g = g; this.p = []; this.L = [1, 1, 1]; this.laut = null;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { t: { value: spriteAtlas() } },
      vertexShader: `attribute vec4 ia, ic, ir; varying vec2 vU; varying vec4 vC; varying float vA; varying vec2 vQ; void main(){ vC = ic; vA = ir.z; float s = sin(ir.x), c = cos(ir.x); vec2 q = position.xy; q = vec2(q.x * c - q.y * s, q.x * s + q.y * c); vQ = ir.y < 0.5 ? q : vec2(0.45); bool datar = ir.y > 6.5 && ir.y < 7.5; vec4 p = viewMatrix * vec4(ia.xyz + (datar ? vec3(q.x, 0.0, q.y) * ia.w : vec3(0.0)), 1.0); if (!datar) p.xy += q * ia.w; float k = mod(ir.y, 4.0), e = step(3.5, ir.y); vU = (position.xy * 0.5 + 0.5) * vec2(0.25, 0.5) + vec2((mod(k, 2.0) + e * 2.0) * 0.25, (1.0 - floor(k / 2.0)) * 0.5); vC.a *= smoothstep(0.6, 1.6 + ia.w * 1.3, -p.z); gl_Position = projectionMatrix * p; }`,
      fragmentShader: `uniform sampler2D t; varying vec2 vU; varying vec4 vC; varying float vA; varying vec2 vQ; void main(){ vec4 x = texture2D(t, vU); float tr = vA < 0.05 ? mix(0.52, 1.22, smoothstep(-0.85, 0.8, vQ.y + vQ.x * 0.35 + (x.r / max(x.a, 0.02) - 0.8) * 0.9)) : 1.0; gl_FragColor = vec4(x.rgb * vC.rgb * tr * vC.a, x.a * vC.a * (1.0 - vA)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }` });
    this.m = new THREE.Mesh(g, m); this.m.frustumCulled = false; this.m.renderOrder = 5; scene.add(this.m);
  }
  /** o: x,y,z,vx,vy,vz,life,s0,s1,r,g,b,a,f(bingkai),add(0..1),drag,grav */
  add(o) { if (this.p.length >= MAX) this.p.shift(); o.t = 0; o.rot = Math.random() * 6.28; o.spin ??= (Math.random() - 0.5) * 1.5; this.p.push(o); }
  update(dt) {
    let n = 0; const A = this.a.array, C = this.c.array, R = this.r.array; let w = 0;
    for (const p of this.p) { if ((p.t += dt) >= p.life) continue; const d = Math.exp(-(p.drag || 0) * dt); p.vx *= d; p.vy = p.vy * d - (p.grav || 0) * dt; p.vz *= d; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < 0.05 && p.vy < 0) { if (p.basah) continue; p.y = 0.05; p.vy = 0; } p.rot += p.spin * dt; const k = p.t / p.life, i = n * 4, al = p.tahan ? p.a * Math.min(1, p.t * 2.5, (1 - k) * 5) : p.a * Math.min(1, p.t * (p.ramp || 30)) * (1 - k) * (p.f === 0 ? 1 : 1 - k * 0.5); A[i] = p.x; A[i + 1] = p.y; A[i + 2] = p.z; A[i + 3] = p.s0 + (p.s1 - p.s0) * Math.sqrt(k); if (p.add < 0.3 && !p.asli) { C[i] = p.r * this.L[0]; C[i + 1] = p.g * this.L[1]; C[i + 2] = p.b * this.L[2]; } else { C[i] = p.r; C[i + 1] = p.g; C[i + 2] = p.b; } C[i + 3] = al; R[i] = p.rot; R[i + 1] = p.f; R[i + 2] = p.add; n++; this.p[w++] = p; }
    this.p.length = w; this.g.instanceCount = n; for (const b of [this.a, this.c, this.r]) { b.clearUpdateRanges(); b.addUpdateRange(0, n * 4); b.needsUpdate = true; }
  }
  clear() { this.p.length = 0; }
  smoke(x, y, z, s, a, life, col = [0.75, 0.74, 0.72], v = [0, 0.25, 0]) { this.add({ x, y, z, vx: v[0], vy: v[1], vz: v[2], life, s0: s * 0.35, s1: s, r: col[0], g: col[1], b: col[2], a, f: 0, add: 0, drag: 1 }); }
  glow(x, y, z, s, a, life, c = [1.6, 0.9, 0.35]) { this.add({ x, y, z, vx: 0, vy: 0, vz: 0, life, s0: s, s1: s * 0.6, r: c[0], g: c[1], b: c[2], a, f: 1, add: 1 }); }
  sparks(x, y, z, n, v, dir = [0, 0, 0], c = [2.2, 1.3, 0.5]) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u), s = v * (0.3 + Math.random()); this.add({ x, y, z, vx: Math.cos(a) * q * s + dir[0] * v, vy: u * s + dir[1] * v, vz: Math.sin(a) * q * s + dir[2] * v, life: 0.25 + Math.random() * 0.45, s0: 0.16, s1: 0.05, r: c[0], g: c[1], b: c[2], a: 1, f: 1, add: 1, drag: 2, grav: 9 }); } }
  /** semburan air: k 0.4 peluru kecil, 1 meriam sedang, 2 meriam raksasa */
  cebur(x, z, k = 1) {
    const n = 3 + k * 4 | 0, q = Math.sqrt(k); for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, s = Math.random() * 1.1 * q, v = 0.8 + Math.random() * 0.2; this.add({ x: x + Math.cos(a) * s * 0.3, y: 0.2, z: z + Math.sin(a) * s * 0.3, vx: Math.cos(a) * s, vy: (3 + Math.random() * 8.5) * q, vz: Math.sin(a) * s, life: 0.75 + Math.random() * 0.5 * q, s0: 0.28 * q, s1: (0.75 + Math.random() * 0.5) * q, r: v, g: v * 1.03, b: v * 1.05, a: 0.8, f: 0, add: 0, grav: 12, ramp: 14 }); }
    for (let i = 0; i < 5 * q; i++) { const a = Math.random() * 6.28, s = 1 + Math.random() * 3 * q; this.add({ x, y: 0.3, z, vx: Math.cos(a) * s, vy: (3 + Math.random() * 6) * q, vz: Math.sin(a) * s, life: 1.2, s0: 0.12 * q, s1: 0.07, r: 0.95, g: 1, b: 1.05, a: 0.9, f: 1, add: 0, grav: 13, basah: 1 }); } this.laut?.riakan(x, z, 1.5 * k + 0.6);
  }
  /** laras menyalak. j: bentuk peluru, k: besar meriam */
  laras(x, y, z, dx, dy, dz, j, k = 1) {
    if (j === 'panah' || j === 'kait') return; const F = [2.9, 1.9, 0.9], hitam = j === 'bola', n = hitam ? 5 : j === 'besar' ? 6 : j === 'peluru' ? 3 : j === 'kecil' ? 1 : 4; this.glow(x + dx * 0.4 * k, y + dy * 0.4 * k, z + dz * 0.4 * k, (j === 'kecil' ? 0.7 : 1.7) * k, 1, 0.07, F); if (j !== 'kecil') this.glow(x + dx * k, y + dy * k, z + dz * k, 3.6 * k, 0.32, 0.16, [1.8, 0.95, 0.4]);
    if (j !== 'kecil') for (let i = 0; i < 3; i++) this.add({ x: x + dx * (0.3 + i * 0.4) * k, y: y + dy * (0.3 + i * 0.4) * k, z: z + dz * (0.3 + i * 0.4) * k, vx: dx * 5, vy: dy * 5, vz: dz * 5, life: 0.1 + Math.random() * 0.06, s0: 0.5 * k, s1: (0.9 - i * 0.2) * k, r: 2.6, g: 1.6, b: 0.8, a: 1, f: 3, add: 0.8 });
    for (let i = 0; i < n; i++) { const v = (hitam ? 0.82 : 0.6) + Math.random() * 0.16, s = 1.5 + Math.random() * 5; this.add({ x: x + dx * i * 0.15 * k, y: y + dy * 0.2, z: z + dz * i * 0.15 * k, vx: dx * s * k + (Math.random() - 0.5) * 1.2, vy: dy * s + 0.35 + Math.random() * 0.5, vz: dz * s * k + (Math.random() - 0.5) * 1.2, life: (hitam ? 1.7 : j === 'kecil' ? 0.45 : 1.1) * (0.7 + Math.random() * 0.7), s0: 0.28 * k, s1: (hitam ? 1.5 : 1.05) * k * (0.7 + Math.random() * 0.6), r: v, g: v * (hitam ? 0.99 : 0.95), b: v * (hitam ? 0.96 : 0.86), a: hitam ? 0.62 : 0.5, f: 0, add: 0, drag: 2.6, ramp: 20 }); }
  }
  /** pecahan kayu atau besi beterbangan */
  serpih(x, y, z, n, kayu) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, s = 2 + Math.random() * 6, v = kayu ? 0.3 + Math.random() * 0.25 : 0.12; this.add({ x, y, z, vx: Math.cos(a) * s, vy: 3 + Math.random() * 7, vz: Math.sin(a) * s, life: 1.1, s0: 0.14, s1: 0.1, r: v * 1.15, g: v * (kayu ? 0.8 : 1), b: v * (kayu ? 0.5 : 1.05), a: 1, f: 6, add: 0, grav: 13, basah: 1, spin: (Math.random() - 0.5) * 18 }); } }
  /** ledakan bergaya (aksesoris penembak) di atas ledakan biasa */
  burst(kind, cols, x, y, z) {
    const C = cols.map((h) => (CC[h] ||= new THREE.Color('#' + h))), pick = () => C[(Math.random() * C.length) | 0], dir = () => { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u); return [Math.cos(a) * q, u, Math.sin(a) * q]; }, B = { x, y, z };
    if (kind === 'kembangapi') { for (let k = 0; k < 3; k++) { const c = pick(), v = 7 + k * 3; for (let i = 0; i < 30; i++) { const [a, b, e] = dir(); this.add({ ...B, vx: a * v, vy: b * v, vz: e * v, life: 0.9 + Math.random() * 0.6 + k * 0.2, s0: 0.3, s1: 0.1, r: c.r * 2.6, g: c.g * 2.6, b: c.b * 2.6, a: 1, f: 1, add: 1, drag: 2.2, grav: 3 }); } } return; }
    if (kind === 'plasma') { for (const [s, l, c] of [[7, 0.5, C[0]], [4.4, 0.7, C[1]]]) this.add({ ...B, vx: 0, vy: 0, vz: 0, life: l, s0: 0.4, s1: s, r: c.r * 2.4, g: c.g * 2.4, b: c.b * 2.4, a: 1, f: 7, add: 1 }); this.sparks(x, y, z, 26, 9, [0, 0, 0], [C[0].r * 3, C[0].g * 3, C[0].b * 3]); return; }
    const f = { bintang: 4, hati: 5, konfeti: 6, es: 4 }[kind] ?? 4, n = kind === 'konfeti' ? 70 : 34, sz = kind === 'konfeti' ? 0.16 : 0.42, br = kind === 'konfeti' ? 1 : 1.5; for (let i = 0; i < n; i++) { const c = pick(), [a, b, e] = dir(), v = 2.5 + Math.random() * 6.5; this.add({ ...B, vx: a * v, vy: b * v + 2, vz: e * v, life: 1.1 + Math.random() * 1.3, s0: sz * (0.6 + Math.random() * 0.8), s1: sz * 0.7, r: c.r * br, g: c.g * br, b: c.b * br, a: 1, f: kind === 'es' && i % 2 ? 1 : f, add: kind === 'es' ? 0.8 : 0, drag: 1.9, grav: kind === 'hati' ? -1.2 : 5, spin: (Math.random() - 0.5) * 12 }); }
  }
  /** ledakan: kilat, bola api, asap hitam, gelombang kejut. k = besar; air = meledak di permukaan laut */
  boom(x, y, z, k = 1, air = false) {
    const D = () => { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u); return [Math.cos(a) * q, u, Math.sin(a) * q]; }, B = { x, y, z };
    this.glow(x, y, z, 10 * k, 1, 0.13, [3, 2.5, 1.9]); this.glow(x, y, z, 6 * k, 0.9, 0.55, [1.9, 0.85, 0.3]); this.add({ ...B, vx: 0, vy: 0, vz: 0, life: 0.38, s0: 0.8 * k, s1: 8 * k, r: 1.1, g: 0.9, b: 0.7, a: 0.4, f: 7, add: 0.6 });
    for (let i = 0; i < 16 * Math.sqrt(k); i++) { const [a, b, c] = D(), s = (2 + Math.random() * 8) * k; this.add({ ...B, vx: a * s, vy: b * s + 1.6 * k, vz: c * s, life: 0.4 + Math.random() * 0.5, s0: 0.9 * k, s1: (2.3 + Math.random() * 1.8) * k, r: 2.1, g: 1.2, b: 0.72, a: 0.95, f: 3, add: 0.72, drag: 4 }); }
    for (let i = 0; i < 13 * Math.sqrt(k); i++) { const [a, b, c] = D(), s = (1 + Math.random() * 4) * k, v = 0.05 + Math.random() * 0.12; this.add({ ...B, vx: a * s, vy: Math.abs(b) * s * 0.7 + 0.9, vz: c * s, life: 1.4 + Math.random() * 1.6, s0: 1 * k, s1: (3 + Math.random() * 2.6) * k, r: v * 1.1, g: v, b: v * 0.92, a: 0.72, f: 0, add: 0, drag: 1.8, ramp: 3 }); }
    if (air) this.cebur(x, z, k * 1.5);
    this.sparks(x, y, z, Math.min(40, 20 * k) | 0, 15 * Math.sqrt(k), [0, 0.15, 0]);
  }
  /** cincin gelombang (jurus kejut) */
  cincin(x, y, z, r, c, life = 0.6) { y = Math.max(y, 0.9); for (const q of [1, 0.72]) this.add({ x, y, z, vx: 0, vy: 0, vz: 0, life: life * (2 - q), s0: r * 0.1, s1: r * 1.05 * q, r: c[0], g: c[1], b: c[2], a: 0.9, f: 7, add: 1 }); this.glow(x, y, z, r * 0.7, 0.7, 0.25, c); }
  /** tabir asap: dipasang sekali, hidup selama t detik */
  awan(a, c) { for (let i = 0; i < 30; i++) { const u = Math.random() * 6.28, q = Math.sqrt(Math.random()) * a.r * 0.85; this.add({ x: a.x + Math.cos(u) * q, y: 0.8 + Math.random() * a.r * 0.32, z: a.z + Math.sin(u) * q, vx: 0, vy: 0.1, vz: 0, life: a.t * (0.85 + Math.random() * 0.3), s0: a.r * 0.2, s1: a.r * 0.62, r: c[0], g: c[1], b: c[2], a: 0.72, f: 0, add: 0, asli: 1, tahan: 1, spin: (Math.random() - 0.5) * 0.3 }); } }
}
/** api, asap hitam, awan persembunyian: digerakkan GPU, satu draw call per arena */
export class Suasana {
  constructor(scene) { this.s = scene; this.u = { t: { value: spriteAtlas() }, w: { value: 0 }, fc: { value: new THREE.Color() }, fd: { value: 0.004 }, ang: { value: new THREE.Vector3(1.6, 0, 0.7) }, cA: { value: new THREE.Color() }, cH: { value: new THREE.Color() } };
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u,
      vertexShader: `attribute vec4 ip, iq; uniform float w, fd; uniform vec3 ang, cA, cH, fc; varying vec2 vU; varying vec4 vC; varying float vA; varying vec2 vQ; void main(){
        float k = iq.y, ph = iq.x, S = ip.w, rate = k < 0.5 ? 0.11 : k < 1.5 ? 0.0 : k < 2.5 ? 1.15 : 0.45, l = fract(ph + w * rate), sz, a; vec3 p = ip.xyz, c; float f = 0.0; vA = 0.0; float h = fract(ph * 57.31);
        if (k < 0.5) { p += vec3(ang.x, 0.0, ang.z) * l * l * 7.0 * iq.z + vec3(sin(ph * 40.0 + w * 0.3), 0.0, cos(ph * 31.0 + w * 0.27)) * (0.4 + l * 2.2) * S * 0.5; p.y += S * 0.7 + l * 22.0 * iq.z; sz = S * (0.9 + l * 4.4); a = smoothstep(0.0, 0.08, l) * pow(1.0 - l, 1.3) * 0.62; c = cH * (0.7 + h * 0.6) + vec3(1.3, 0.42, 0.08) * pow(1.0 - l, 14.0) * 0.6; }
        else if (k < 1.5) { p += vec3(sin(w * 0.21 + ph * 60.0), 0.25 * sin(w * 0.3 + ph * 20.0), cos(w * 0.17 + ph * 45.0)) * 0.8; sz = S; a = 0.6; c = cA * (0.82 + h * 0.36); }
        else if (k < 2.5) { p += vec3(sin(ph * 90.0 + w * 3.0), 0.0, cos(ph * 77.0 + w * 2.6)) * S * 0.28; p.y += l * S * 2.1; sz = S * (0.95 - l * 0.55); a = smoothstep(0.0, 0.12, l) * (1.0 - l); c = vec3(2.2, 1.12, 0.55); f = 3.0; vA = 0.8; }
        else { p += vec3(sin(ph * 90.0 + w * 1.7) + ang.x * l * 1.5, 0.0, cos(ph * 77.0 + w * 1.3) + ang.z * l * 1.5) * S; p.y += l * 9.0; sz = 0.09; a = 1.0 - l; c = vec3(2.8, 1.2, 0.35); f = 1.0; vA = 1.0; }
        vec4 v = viewMatrix * vec4(p, 1.0); float d = -v.z, fg = exp(-pow(length(v.xyz) * fd, 2.0)); a *= smoothstep(sz * 0.15, sz * 1.1 + 0.5, d); if (vA < 0.5) c = mix(fc, c, fg); else a *= fg;
        float r = ph * 50.0 + w * (k < 1.5 && k > 0.5 ? 0.05 : 0.25) * (h - 0.5) * 2.0, s = sin(r), o = cos(r); vec2 q = vec2(position.x * o - position.y * s, position.x * s + position.y * o); if (k > 1.5 && k < 2.5) q = position.xy; vQ = q; v.xy += q * sz; vC = vec4(c, a); vU = (position.xy * 0.5 + 0.5) * vec2(0.25, 0.5) + vec2(mod(f, 2.0) * 0.25, (1.0 - floor(f / 2.0)) * 0.5); gl_Position = projectionMatrix * v; if (a < 0.004) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }`,
      fragmentShader: `uniform sampler2D t; varying vec2 vU; varying vec4 vC; varying float vA; varying vec2 vQ; void main(){ vec4 x = texture2D(t, vU); float tr = vA < 0.05 ? mix(0.52, 1.22, smoothstep(-0.85, 0.8, vQ.y + vQ.x * 0.35 + (x.r / max(x.a, 0.02) - 0.8) * 0.9)) : 1.0; gl_FragColor = vec4(x.rgb * vC.rgb * tr * vC.a, x.a * vC.a * (1.0 - vA)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }` }); }
  /** L: pengaturan cahaya arena (lihat stage.js), hemat = HP lemah */
  pasang(meta, L, hemat) {
    this.m?.removeFromParent(); this.m?.geometry.dispose(); const P = [], q = hemat ? 0.55 : 1; let s = 7; const r = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, put = (k, x, y, z, S, e = 1) => P.push([x, y, z, S, r(), k, e, 0]);
    for (const [x, y, z, S] of meta.api) for (let i = 0; i < 11 * q; i++) put(0, x, y, z, S * 0.8, 0.55 + 0.45 * Math.min(1, S / 1.8)); for (const [x, y, z, R] of meta.asap) for (let i = 0; i < 17 * q; i++) { const a = r() * 6.28, h = r() * 1.7 - 0.7, k = Math.sqrt(Math.max(0, 1 - h * h)) * Math.cbrt(r()) * R * 0.8; put(1, x + Math.cos(a) * k, Math.max(1.2, y + h * R * 0.62), z + Math.sin(a) * k, R * (0.5 + r() * 0.3) / Math.sqrt(q)); }
    for (const [x, y, z, S] of meta.api) { for (let i = 0; i < 9 * q; i++) put(2, x, y - S * 0.3, z, S * 1.15); for (let i = 0; i < 5 * q; i++) put(3, x, y, z, S * 0.6); }
    const g = new THREE.InstancedBufferGeometry(), F = new Float32Array(P.flat()), ib = new THREE.InstancedInterleavedBuffer(F, 8); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('ip', new THREE.InterleavedBufferAttribute(ib, 4, 0)); g.setAttribute('iq', new THREE.InterleavedBufferAttribute(ib, 4, 4)); g.instanceCount = P.length;
    this.u.fc.value.setRGB(...L.kabut); this.u.fd.value = L.tebal; this.u.cA.value.setRGB(...L.asap); this.u.cH.value.setRGB(...L.hitam); this.m = new THREE.Mesh(g, this.mat); this.m.frustumCulled = false; this.m.renderOrder = 4; this.s.add(this.m);
  }
  update(t) { this.u.w.value = t % 3600; }
}
/** peluru: pelacak, laser, plasma, bintang, api - semua dalam satu draw call */
export class Tracers {
  constructor(scene) {
    const g = new THREE.PlaneGeometry(1, 1), N = (this.n = 460); this.L = []; this.col = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('ic', this.col);
    this.m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { t: { value: 0 } }, vertexShader: 'attribute vec4 ic; varying vec4 c; varying vec2 u; void main(){ u = uv; c = ic; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position,1.0); }', fragmentShader: `uniform float t; varying vec2 u; varying vec4 c; void main(){ float x = abs(u.x - 0.5) * 2.0; vec3 o; vec2 p = u * 2.0 - 1.0; float d = length(p);
      if (c.a < 0.5) { float a = smoothstep(0.0, 0.9, u.y) * (1.0 - x); o = mix(c.rgb * 1.5, mix(c.rgb, vec3(1.0), 0.6) * 1.6, a) * a * 1.6; }
      else if (c.a < 1.5) { float e = smoothstep(0.0, 0.06, u.y) * smoothstep(1.0, 0.94, u.y); o = (c.rgb * 2.6 * pow(1.0 - x, 1.6) + vec3(1.7) * smoothstep(0.30, 0.10, x)) * e; }
      else if (c.a < 2.5) { float w = 0.86 + 0.14 * sin(atan(p.y, p.x) * 5.0 + t * 30.0); o = c.rgb * 2.2 * pow(max(0.0, 1.0 - d / w), 1.2) + vec3(1.8) * smoothstep(0.34, 0.05, d); }
      else if (c.a < 3.5) { float k = abs(fract((atan(p.x, p.y) + t * 6.0) / 1.2566) - 0.5) * 2.0, q = mix(0.3, 0.92, pow(k, 1.5)); float s = smoothstep(q, q - 0.1, d); o = c.rgb * 1.9 * s + c.rgb * 0.6 * pow(max(0.0, 1.0 - d), 2.0); }
      else { float f = 0.7 + 0.3 * sin(u.y * 24.0 - t * 60.0 + u.x * 5.0); float a = smoothstep(0.0, 0.7, u.y) * smoothstep(1.0, 0.86, u.y) * pow(max(0.0, 1.0 - x / f), 1.3); o = mix(c.rgb, vec3(1.0, 0.85, 0.4), a) * a * 2.4; }
      gl_FragColor = vec4(o, 1.0); }` }), N);
    this.m.frustumCulled = false; this.m.count = 0; this.m.renderOrder = 6; scene.add(this.m); this.M = new THREE.Matrix4(); this.a = new THREE.Vector3(); this.b = new THREE.Vector3(); this.c = new THREE.Vector3();
  }
  /** garis cahaya dari a ke b selama T detik (rel, petir, laser) */
  garis(a, b, c, w, T, petir) { if (this.L.length < 60) this.L.push({ a, b, c, w, t: T, T, petir }); }
  update(bl, cam, t = 0, dt = 0.016) {
    let n = 0; const K = this.col.array; this.m.material.uniforms.t.value = t % 100;
    for (const b of bl) { if (n >= this.n) break; if (b.padat) continue; const s = b.st || STD, k = s.k, L = [3.4, 5, 1.1, 1.4, 2.4][k] * (b.sz || 1), W = [0.3, 0.3, 1.1, 1.4, 0.8][k] * (b.sz || 1); this.b.set(b.dx, b.dy, b.dz); this.c.set(cam.position.x - b.x, cam.position.y - b.y, cam.position.z - b.z);
      if (k === 2 || k === 3) { this.c.normalize(); this.a.set(0, 1, 0).cross(this.c).normalize(); this.b.crossVectors(this.c, this.a); this.M.makeBasis(this.a.multiplyScalar(W), this.b.multiplyScalar(L), this.c); this.M.setPosition(b.x, b.y, b.z); }
      else { this.a.crossVectors(this.b, this.c).normalize(); this.c.crossVectors(this.a, this.b); this.M.makeBasis(this.a.multiplyScalar(W), this.b.multiplyScalar(L), this.c); this.M.setPosition(b.x - b.dx * L * 0.5, b.y - b.dy * L * 0.5, b.z - b.dz * L * 0.5); }
      const q = (CC[b.col || s.c[0]] ||= new THREE.Color('#' + (b.col || s.c[0]))); K[n * 4] = q.r; K[n * 4 + 1] = q.g; K[n * 4 + 2] = q.b; K[n * 4 + 3] = k; this.m.setMatrixAt(n++, this.M); }
    let w = 0; for (const q of this.L) { if ((q.t -= dt) <= 0) continue; this.L[w++] = q; const a = q.t / q.T, C = (CC[q.c] ||= new THREE.Color('#' + q.c)), S = q.petir ? 7 : 1; let x = q.a.x, y = q.a.y, z = q.a.z;
      for (let i = 1; i <= S && n < this.n; i++) { const f = i / S, j = q.petir && i < S ? 0.9 : 0, X = q.a.x + (q.b.x - q.a.x) * f + (Math.random() - 0.5) * j * 2, Y = q.a.y + (q.b.y - q.a.y) * f + (Math.random() - 0.5) * j * 2, Z = q.a.z + (q.b.z - q.a.z) * f + (Math.random() - 0.5) * j * 2, l = Math.hypot(X - x, Y - y, Z - z) || 1e-3; this.b.set((X - x) / l, (Y - y) / l, (Z - z) / l); this.c.set(cam.position.x - x, cam.position.y - y, cam.position.z - z); this.a.crossVectors(this.b, this.c).normalize(); this.c.crossVectors(this.a, this.b); this.M.makeBasis(this.a.multiplyScalar(q.w * (0.35 + 0.65 * a)), this.b.multiplyScalar(l * 1.02), this.c); this.M.setPosition((x + X) / 2, (y + Y) / 2, (z + Z) / 2); K[n * 4] = C.r * a * 1.6; K[n * 4 + 1] = C.g * a * 1.6; K[n * 4 + 2] = C.b * a * 1.6; K[n * 4 + 3] = 1; this.m.setMatrixAt(n++, this.M); x = X; y = Y; z = Z; } }
    this.L.length = w; this.m.count = n; this.m.instanceMatrix.needsUpdate = this.col.needsUpdate = true;
  }
}
const STD = { k: 0, c: ['ffb060'] };
