import * as THREE from 'three';
import { spriteAtlas } from './materials.js';
const MAX = 1100, CC = {};
/** satu draw call untuk semua asap, api, percikan, dan cahaya */
export class Particles {
  constructor(scene) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); this.c = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); this.r = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('ia', this.a); g.setAttribute('ic', this.c); g.setAttribute('ir', this.r); g.instanceCount = 0; this.g = g; this.p = [];
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { t: { value: spriteAtlas() } },
      vertexShader: `attribute vec4 ia, ic, ir; varying vec2 vU; varying vec4 vC; varying float vA; void main(){ vC = ic; vA = ir.z; float s = sin(ir.x), c = cos(ir.x); vec2 q = position.xy; vec4 p = viewMatrix * vec4(ia.xyz, 1.0); q = vec2(q.x * c - q.y * s, q.x * s + q.y * c); p.xy += q * ia.w; float k = mod(ir.y, 4.0), e = step(3.5, ir.y); vU = (position.xy * 0.5 + 0.5) * vec2(0.25, 0.5) + vec2((mod(k, 2.0) + e * 2.0) * 0.25, (1.0 - floor(k / 2.0)) * 0.5); gl_Position = projectionMatrix * p; }`,
      fragmentShader: `uniform sampler2D t; varying vec2 vU; varying vec4 vC; varying float vA; void main(){ vec4 x = texture2D(t, vU); gl_FragColor = vec4(x.rgb * vC.rgb * vC.a, x.a * vC.a * (1.0 - vA)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }` });
    this.m = new THREE.Mesh(g, m); this.m.frustumCulled = false; this.m.renderOrder = 5; scene.add(this.m);
  }
  /** o: x,y,z,vx,vy,vz,life,s0,s1,r,g,b,a,f(bingkai),add(0..1),drag,grav */
  add(o) { if (this.p.length >= MAX) this.p.shift(); o.t = 0; o.rot = Math.random() * 6.28; o.spin ??= (Math.random() - 0.5) * 1.5; this.p.push(o); }
  update(dt) {
    let n = 0; const A = this.a.array, C = this.c.array, R = this.r.array; let w = 0;
    for (const p of this.p) { if ((p.t += dt) >= p.life) continue; const d = Math.exp(-(p.drag || 0) * dt); p.vx *= d; p.vy = p.vy * d - (p.grav || 0) * dt; p.vz *= d; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < 0.15) { p.y = 0.15; p.vy *= -0.4; } p.rot += p.spin * dt; const k = p.t / p.life, i = n * 4, al = p.a * Math.min(1, p.t * 30) * (1 - k) * (p.f === 0 ? 1 : 1 - k * 0.5); A[i] = p.x; A[i + 1] = p.y; A[i + 2] = p.z; A[i + 3] = p.s0 + (p.s1 - p.s0) * Math.sqrt(k); C[i] = p.r; C[i + 1] = p.g; C[i + 2] = p.b; C[i + 3] = al; R[i] = p.rot; R[i + 1] = p.f; R[i + 2] = p.add; n++; this.p[w++] = p; }
    this.p.length = w; this.g.instanceCount = n; for (const b of [this.a, this.c, this.r]) { b.clearUpdateRanges(); b.addUpdateRange(0, n * 4); b.needsUpdate = true; }
  }
  clear() { this.p.length = 0; }
  smoke(x, y, z, s, a, life, col = [0.75, 0.74, 0.72], v = [0, 0.25, 0]) { this.add({ x, y, z, vx: v[0], vy: v[1], vz: v[2], life, s0: s * 0.35, s1: s, r: col[0], g: col[1], b: col[2], a, f: 0, add: 0, drag: 1 }); }
  glow(x, y, z, s, a, life, c = [1.6, 0.9, 0.35]) { this.add({ x, y, z, vx: 0, vy: 0, vz: 0, life, s0: s, s1: s * 0.6, r: c[0], g: c[1], b: c[2], a, f: 1, add: 1 }); }
  sparks(x, y, z, n, v, dir = [0, 0, 0], c = [2.2, 1.3, 0.5]) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u), s = v * (0.3 + Math.random()); this.add({ x, y, z, vx: Math.cos(a) * q * s + dir[0] * v, vy: u * s + dir[1] * v, vz: Math.sin(a) * q * s + dir[2] * v, life: 0.25 + Math.random() * 0.45, s0: 0.1, s1: 0.03, r: c[0], g: c[1], b: c[2], a: 1, f: 1, add: 1, drag: 2, grav: 9 }); } }
  /** jejak di ujung sayap: asap warna, api, bintang, atau hati */
  trail(tr, c, x, y, z, v = [0, 0, 0]) { const f = tr.fr; if (!f) return this.smoke(x, y, z, 0.62, 0.6, 1.5, [c.r, c.g, c.b], v); const j = () => (Math.random() - 0.5) * 0.7; if (f === 3) this.add({ x, y, z, vx: v[0] + j() * 0.5, vy: v[1] + 0.3, vz: v[2] + j() * 0.5, life: 0.5, s0: 0.3, s1: 0.12, r: 1.9, g: 1.15, b: 0.7, a: 0.9, f: 3, add: 0.8, drag: 1 }); else if (Math.random() < 0.55) this.add({ x, y, z, vx: v[0] + j(), vy: v[1] + j(), vz: v[2] + j(), life: 1.4, s0: 0.17, s1: 0.1, r: c.r * 1.5, g: c.g * 1.5, b: c.b * 1.5, a: 1, f, add: 0, drag: 1, grav: f === 5 ? -0.4 : 0.6, spin: j() * 8 }); }
  /** ledakan bergaya (aksesoris penembak) di atas ledakan biasa */
  burst(kind, cols, x, y, z) {
    const C = cols.map((h) => (CC[h] ||= new THREE.Color('#' + h))), pick = () => C[(Math.random() * C.length) | 0], dir = () => { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u); return [Math.cos(a) * q, u, Math.sin(a) * q]; }, B = { x, y, z };
    if (kind === 'kembangapi') { for (let k = 0; k < 3; k++) { const c = pick(), v = 7 + k * 3; for (let i = 0; i < 30; i++) { const [a, b, e] = dir(); this.add({ ...B, vx: a * v, vy: b * v, vz: e * v, life: 0.9 + Math.random() * 0.6 + k * 0.2, s0: 0.3, s1: 0.1, r: c.r * 2.6, g: c.g * 2.6, b: c.b * 2.6, a: 1, f: 1, add: 1, drag: 2.2, grav: 3 }); } } return; }
    if (kind === 'plasma') { for (const [s, l, c] of [[7, 0.5, C[0]], [4.4, 0.7, C[1]]]) this.add({ ...B, vx: 0, vy: 0, vz: 0, life: l, s0: 0.4, s1: s, r: c.r * 2.4, g: c.g * 2.4, b: c.b * 2.4, a: 1, f: 7, add: 1 }); this.sparks(x, y, z, 26, 9, [0, 0, 0], [C[0].r * 3, C[0].g * 3, C[0].b * 3]); return; }
    const f = { bintang: 4, hati: 5, konfeti: 6, es: 4 }[kind] ?? 4, n = kind === 'konfeti' ? 70 : 34, sz = kind === 'konfeti' ? 0.16 : 0.42, br = kind === 'konfeti' ? 1 : 1.5; for (let i = 0; i < n; i++) { const c = pick(), [a, b, e] = dir(), v = 2.5 + Math.random() * 6.5; this.add({ ...B, vx: a * v, vy: b * v + 2, vz: e * v, life: 1.1 + Math.random() * 1.3, s0: sz * (0.6 + Math.random() * 0.8), s1: sz * 0.7, r: c.r * br, g: c.g * br, b: c.b * br, a: 1, f: kind === 'es' && i % 2 ? 1 : f, add: kind === 'es' ? 0.8 : 0, drag: 1.9, grav: kind === 'hati' ? -1.2 : 5, spin: (Math.random() - 0.5) * 12 }); }
  }
  boom(x, y, z, k = 1) {
    this.glow(x, y, z, 4.6 * k, 1, 0.16, [2.4, 1.9, 1.3]); this.glow(x, y, z, 2.6 * k, 0.9, 0.5);
    for (let i = 0; i < 13 * k; i++) { const a = Math.random() * 6.28, u = Math.random() * 2 - 1, q = Math.sqrt(1 - u * u), s = (1 + Math.random() * 4) * k; this.add({ x, y, z, vx: Math.cos(a) * q * s, vy: u * s + 0.6, vz: Math.sin(a) * q * s, life: 0.35 + Math.random() * 0.4, s0: 0.4 * k, s1: (1 + Math.random()) * k, r: 1.8, g: 1.25, b: 0.85, a: 0.95, f: 3, add: 0.75, drag: 4 }); }
    for (let i = 0; i < 11 * k; i++) { const a = Math.random() * 6.28, s = (0.5 + Math.random() * 1.8) * k, v = 0.13 + Math.random() * 0.2; this.add({ x, y, z, vx: Math.cos(a) * s, vy: (Math.random() - 0.2) * 1.6, vz: Math.sin(a) * s, life: 1.1 + Math.random() * 1.1, s0: 0.4 * k, s1: (1.3 + Math.random() * 1.1) * k, r: v, g: v * 0.96, b: v * 0.92, a: 0.62, f: 0, add: 0, drag: 1.7 }); } this.sparks(x, y, z, 22 * k | 0, 8 * k);
  }
}
/** peluru: pelacak, laser, plasma, bintang, api - semua dalam satu draw call */
export class Tracers {
  constructor(scene) {
    const g = new THREE.PlaneGeometry(1, 1), N = (this.n = 260); this.col = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('ic', this.col);
    this.m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { t: { value: 0 } }, vertexShader: 'attribute vec4 ic; varying vec4 c; varying vec2 u; void main(){ u = uv; c = ic; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position,1.0); }', fragmentShader: `uniform float t; varying vec2 u; varying vec4 c; void main(){ float x = abs(u.x - 0.5) * 2.0; vec3 o; vec2 p = u * 2.0 - 1.0; float d = length(p);
      if (c.a < 0.5) { float a = smoothstep(0.0, 0.9, u.y) * (1.0 - x); o = mix(c.rgb * 1.5, mix(c.rgb, vec3(1.0), 0.6) * 1.6, a) * a * 1.6; }
      else if (c.a < 1.5) { float e = smoothstep(0.0, 0.06, u.y) * smoothstep(1.0, 0.94, u.y); o = (c.rgb * 2.6 * pow(1.0 - x, 1.6) + vec3(1.7) * smoothstep(0.30, 0.10, x)) * e; }
      else if (c.a < 2.5) { float w = 0.86 + 0.14 * sin(atan(p.y, p.x) * 5.0 + t * 30.0); o = c.rgb * 2.2 * pow(max(0.0, 1.0 - d / w), 1.2) + vec3(1.8) * smoothstep(0.34, 0.05, d); }
      else if (c.a < 3.5) { float k = abs(fract((atan(p.x, p.y) + t * 6.0) / 1.2566) - 0.5) * 2.0, q = mix(0.3, 0.92, pow(k, 1.5)); float s = smoothstep(q, q - 0.1, d); o = c.rgb * 1.9 * s + c.rgb * 0.6 * pow(max(0.0, 1.0 - d), 2.0); }
      else { float f = 0.7 + 0.3 * sin(u.y * 24.0 - t * 60.0 + u.x * 5.0); float a = smoothstep(0.0, 0.7, u.y) * smoothstep(1.0, 0.86, u.y) * pow(max(0.0, 1.0 - x / f), 1.3); o = mix(c.rgb, vec3(1.0, 0.85, 0.4), a) * a * 2.4; }
      gl_FragColor = vec4(o, 1.0); }` }), N);
    this.m.frustumCulled = false; this.m.count = 0; this.m.renderOrder = 6; scene.add(this.m); this.M = new THREE.Matrix4(); this.a = new THREE.Vector3(); this.b = new THREE.Vector3(); this.c = new THREE.Vector3();
  }
  update(bl, cam, t = 0) {
    let n = 0; const K = this.col.array; this.m.material.uniforms.t.value = t % 100;
    for (const b of bl) { if (n >= this.n) break; const s = b.st || STD, k = s.k, L = [1.9, 3.4, 0.85, 1, 1.5][k] * (b.sz || 1), W = [0.1, 0.13, 0.85, 1, 0.4][k] * (b.sz || 1); this.b.set(b.dx, b.dy, b.dz); this.c.set(cam.position.x - b.x, cam.position.y - b.y, cam.position.z - b.z);
      if (k === 2 || k === 3) { this.c.normalize(); this.a.set(0, 1, 0).cross(this.c).normalize(); this.b.crossVectors(this.c, this.a); this.M.makeBasis(this.a.multiplyScalar(W), this.b.multiplyScalar(L), this.c); this.M.setPosition(b.x, b.y, b.z); }
      else { this.a.crossVectors(this.b, this.c).normalize(); this.c.crossVectors(this.a, this.b); this.M.makeBasis(this.a.multiplyScalar(W), this.b.multiplyScalar(L), this.c); this.M.setPosition(b.x - b.dx * L * 0.5, b.y - b.dy * L * 0.5, b.z - b.dz * L * 0.5); }
      const q = (CC[b.col || s.c[0]] ||= new THREE.Color('#' + (b.col || s.c[0]))); K[n * 4] = q.r; K[n * 4 + 1] = q.g; K[n * 4 + 2] = q.b; K[n * 4 + 3] = k; this.m.setMatrixAt(n++, this.M); }
    this.m.count = n; this.m.instanceMatrix.needsUpdate = this.col.needsUpdate = true;
  }
}
const STD = { k: 0, c: ['ffb060'] };
/** pita uap di ujung sayap */
export class Ribbon {
  constructor(scene, N = 26) { this.N = N; this.p = []; const g = new THREE.BufferGeometry(); this.pos = new THREE.BufferAttribute(new Float32Array(N * 6), 3).setUsage(THREE.DynamicDrawUsage); this.al = new THREE.BufferAttribute(new Float32Array(N * 2), 1).setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', this.pos); g.setAttribute('al', this.al); const ix = []; for (let i = 0; i < N - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(ix);
    this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'attribute float al; varying float a; void main(){ a = al; gl_Position = projectionMatrix * viewMatrix * vec4(position,1.0); }', fragmentShader: 'varying float a; void main(){ gl_FragColor = vec4(vec3(0.93,0.96,1.0), a); }' })); this.m.frustumCulled = false; this.m.renderOrder = 4; scene.add(this.m); this.s = scene; }
  update(x, y, z, a, cam, w = 0.028) { this.p.unshift([x, y, z, a]); if (this.p.length > this.N) this.p.pop(); const P = this.pos.array, L = this.al.array, n = this.p.length; for (let i = 0; i < this.N; i++) { const k = Math.min(i, n - 1), q = this.p[k], r = this.p[Math.min(k + 1, n - 1)], s = this.p[Math.max(k - 1, 0)]; let dx = s[0] - r[0], dy = s[1] - r[1], dz = s[2] - r[2], ex = cam.x - q[0], ey = cam.y - q[1], ez = cam.z - q[2], cx = dy * ez - dz * ey, cy = dz * ex - dx * ez, cz = dx * ey - dy * ex; const l = (Math.hypot(cx, cy, cz) || 1) / (w * (1 + i / this.N)); P.set([q[0] + cx / l, q[1] + cy / l, q[2] + cz / l, q[0] - cx / l, q[1] - cy / l, q[2] - cz / l], i * 6); L[i * 2] = L[i * 2 + 1] = q[3] * (1 - i / this.N); } this.pos.needsUpdate = this.al.needsUpdate = true; }
  reset() { this.p.length = 0; } dispose() { this.s.remove(this.m); this.m.geometry.dispose(); this.m.material.dispose(); }
}
