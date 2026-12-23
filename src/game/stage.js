// Panggung 3D luar ruang: renderer, langit, matahari, kabut, pantulan, cuaca, pascaproses, kualitas adaptif.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'; import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'; import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'; import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'; import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { A } from './assets.js'; import { S } from './save.js'; import { Suasana } from './effects.js';
export const quality = () => { const q = S.set.quality; if (q !== 'auto') return q; const m = matchMedia('(pointer:coarse)').matches, g = navigator.deviceMemory || 6; return m ? (g <= 3 ? 'rendah' : g >= 8 && navigator.hardwareConcurrency >= 8 ? 'tinggi' : 'sedang') : 'tinggi'; };
// Cahaya tiap arena. sun/sunI sama dengan matahari saat lightmap dipanggang; kabut, asap, hitam = warna cahaya linear.
// cuaca: [jumlah relatif, warna, ukuran, kecepatan x y z, goyang]
export const LOOK = {
  kota: { exp: 1.3, env: 1.25, sun: [1, 0.66, 0.38], sunI: 4.2, langit: 1.9, kabut: [0.5, 0.31, 0.21], tebal: 0.0052, asap: [0.36, 0.27, 0.22], hitam: [0.052, 0.043, 0.04], cuaca: [0.5, [1.7, 0.8, 0.35], 0.055, [1.4, 0.7, 0.6], 1.2], nada: [1.04, 1, 0.95] },
  salju: { exp: 0.98, env: 1.1, sun: [1, 0.93, 0.84], sunI: 1.6, langit: 2, kabut: [0.52, 0.56, 0.64], tebal: 0.0062, asap: [0.62, 0.66, 0.72], hitam: [0.075, 0.078, 0.085], cuaca: [1, [0.95, 0.97, 1], 0.075, [2.2, -3.4, 1.2], 1.6], nada: [0.97, 1, 1.05] },
  gurun: { exp: 0.86, env: 1.1, sun: [1, 0.82, 0.58], sunI: 4.6, langit: 1.9, kabut: [0.72, 0.52, 0.32], tebal: 0.0066, asap: [0.7, 0.5, 0.32], hitam: [0.06, 0.048, 0.04], cuaca: [0.8, [0.95, 0.72, 0.45], 0.05, [9, 0.3, 4], 1.8], nada: [1.04, 1, 0.93] },
  pelabuhan: { exp: 3.5, env: 1.6, sun: [0.62, 0.76, 1], sunI: 0.9, langit: 1.35, kabut: [0.062, 0.082, 0.13], tebal: 0.0058, asap: [0.12, 0.14, 0.18], hitam: [0.02, 0.021, 0.026], cuaca: [1, [0.35, 0.42, 0.55], 0.035, [1, -17, 0.6], 0.1], nada: [0.97, 1, 1.05] },
};
const NADA = { uniforms: { tDiffuse: { value: null }, t: { value: 0 }, laju: { value: 0 }, luka: { value: 0 }, n: { value: new THREE.Vector3(1, 1, 1) } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float t, laju, luka; uniform vec3 n; varying vec2 u; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec2 d = u - 0.5; float r = dot(d, d); vec3 c; float ca = 0.0014 * r * (1.0 + laju * 2.0 + luka * 4.0);
      if (laju > 0.03) { c = vec3(0.0); float j = h(u + t); for (int i = 0; i < 6; i++) { float k = (float(i) + j) / 6.0 * laju * 0.045 * smoothstep(0.02, 0.35, r); c += texture2D(tDiffuse, u - d * k).rgb; } c /= 6.0; }
      else c = vec3(texture2D(tDiffuse, u - d * ca * 4.0).r, texture2D(tDiffuse, u).g, texture2D(tDiffuse, u + d * ca * 4.0).b);
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, 1.08 - luka * 0.5); c = c * c * (3.0 - 2.0 * c) * 0.42 + c * 0.58; c *= mix(vec3(1.0), n, smoothstep(0.1, 0.8, l)); c = mix(c, c * vec3(0.93, 1.0, 1.06), 1.0 - smoothstep(0.0, 0.35, l)); c *= 1.0 - r * 0.62; c += (h(u * 713.0 + fract(t)) - 0.5) * 0.022; gl_FragColor = vec4(c, 1.0); }` };
export class Stage {
  constructor(canvas) {
    this.q = quality(); const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: this.q !== 'tinggi', powerPreference: 'high-performance' })); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0; r.shadowMap.enabled = this.q !== 'rendah'; r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#0a0d12'); this.scene.fog = new THREE.FogExp2(0x888888, 0.005); this.cam = new THREE.PerspectiveCamera(62, 1, 0.15, 900); this.scale = 1; this.ft = 16; this.fc = 0; this.laju = 0; this.luka = 0; addEventListener('resize', () => this.size());
  }
  build() {
    const s = this.scene, L = (this.sun = new THREE.DirectionalLight('#fff', 1)); this.sd = new THREE.Vector3(0, -1, 0); s.add(L, L.target);
    if (this.q !== 'rendah') { L.castShadow = true; L.shadow.mapSize.set(1024, 1024); const c = L.shadow.camera; c.left = c.bottom = -4.6; c.right = c.top = 4.6; c.near = 1; c.far = 40; L.shadow.bias = -0.0008; L.shadow.normalBias = 0.022; }
    this.cuaca(); this.su = new Suasana(s); if (this.q === 'tinggi') this.pasca(); this.size();
  }
  pasca() { const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }); this.comp = new EffectComposer(this.r, rt); this.comp.addPass(new RenderPass(this.scene, this.cam)); this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.32, 0.6, 1.05); this.comp.addPass(this.bloom); this.comp.addPass(new OutputPass()); this.nada = new ShaderPass(NADA); this.comp.addPass(this.nada); }
  /** pasang arena yang baru dimuat: langit, cahaya, kabut, pantulan, asap dan api */
  setMap() {
    const s = this.scene, m = A.meta, L = this.sun, K = (this.look = LOOK[A.map]), H = m.size[1]; s.add(A.room); const old = this.env; s.environment = null; this.sunDir = new THREE.Vector3(...m.sun).normalize(); this.sd.copy(this.sunDir).negate();
    L.color.setRGB(...K.sun); L.intensity = K.sunI; this.r.toneMappingExposure = K.exp; s.environmentIntensity = K.env; s.background = A.sky; s.backgroundIntensity = K.langit; s.fog.color.setRGB(...K.kabut); s.fog.density = K.tebal; this.nada?.uniforms.n.value.set(...K.nada);
    this.su.pasang(m, K, this.q === 'rendah'); const u = this.cu; u.c.value.setRGB(...K.cuaca[1]); u.sz.value = K.cuaca[2]; u.v.value.set(...K.cuaca[3]); u.g.value = K.cuaca[4]; this.titik.geometry.setDrawRange(0, Math.round(this.titik.n * K.cuaca[0]));
    const t = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cc = new THREE.CubeCamera(0.5, 900, t); cc.position.set(0, H * 0.4, 0); s.add(cc); const hide = s.children.filter((o) => o !== A.room && o !== cc && o.visible && !o.isLight); for (const o of hide) o.visible = false; const tm = this.r.toneMapping; this.r.toneMapping = THREE.NoToneMapping; cc.update(this.r, s); this.r.toneMapping = tm; for (const o of hide) o.visible = true;
    const pg = new THREE.PMREMGenerator(this.r); this.env = pg.fromCubemap(t.texture).texture; s.remove(cc); t.dispose(); pg.dispose(); s.environment = this.env; old?.dispose(); for (const q of A.roomMats) q.needsUpdate = true;
  }
  /** salju, abu, pasir, atau gerimis yang selalu mengelilingi kamera */
  cuaca() {
    const n = this.q === 'rendah' ? 350 : this.q === 'sedang' ? 900 : 1600, p = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) p[i] = Math.random(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); this.cu = { t: { value: 0 }, c: { value: new THREE.Color() }, sz: { value: 0.06 }, v: { value: new THREE.Vector3() }, g: { value: 1 }, px: { value: 600 } };
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.cu, vertexShader: 'uniform float t, sz, g, px; uniform vec3 v; varying float a; void main(){ vec3 b = vec3(46.0, 30.0, 46.0), p = position * b + v * t + vec3(sin(t * 0.7 + position.y * 40.0), sin(t * 0.5 + position.x * 50.0) * 0.4, cos(t * 0.6 + position.z * 45.0)) * g; p = mod(p - cameraPosition, b) - b * 0.5 + cameraPosition; vec4 q = viewMatrix * vec4(p, 1.0); a = smoothstep(23.0, 10.0, -q.z) * smoothstep(0.8, 2.5, -q.z); gl_PointSize = clamp(px * sz / max(0.1, -q.z), 1.0, 9.0); gl_Position = projectionMatrix * q; }', fragmentShader: 'uniform vec3 c; varying float a; void main(){ float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(c * smoothstep(0.5, 0.05, d) * a * 0.55, 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); m.frustumCulled = false; m.n = n; m.renderOrder = 7; this.scene.add(m); this.titik = m;
  }
  sunVis(x, y, z) { const d = this.sunDir, [X, Y, Z] = A.meta.size, L = Math.max(0, Math.min((Y - y) / d.y, (X - x * Math.sign(d.x)) / Math.abs(d.x), (Z - z * Math.sign(d.z)) / Math.abs(d.z), 140) - 3); return A.sdf.cast(x + d.x * 1.4, y + d.y * 1.4, z + d.z * 1.4, d.x, d.y, d.z, L, 0.25) >= L - 0.01 ? 1 : 0; }
  amb(x, y, z) { const d = Math.max(0, Math.min(1, A.sdf.sample(x, Math.min(A.meta.size[1] - 2, y + 2), z) / 5)), L = Math.max(0, A.meta.size[1] - 3 - y), u = A.sdf.cast(x, y + 1.3, z, 0, 1, 0, L, 0.2) >= L - 0.05 ? 1 : 0.5; return (0.5 + 0.5 * d) * u; }
  focus(p) { const L = this.sun; L.position.copy(p).addScaledVector(this.sunDir, 18); L.target.position.copy(p); }
  size() { const w = innerWidth, h = innerHeight, cap = this.q === 'rendah' ? 720 : this.q === 'sedang' ? 1080 : 1440, pr = Math.min(devicePixelRatio || 1, cap / Math.min(w, h)) * this.scale; this.r.setPixelRatio(pr); this.r.setSize(w, h, false); if (this.comp) { this.comp.setPixelRatio(pr); this.comp.setSize(w, h); } if (this.cu) this.cu.px.value = h * pr * 0.9; this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
  /** turunkan resolusi bila HP kewalahan, naikkan lagi bila longgar; pascaproses dilepas kalau masih berat */
  adapt(dt) { if (dt > 0.2) return; this.ft += (dt * 1000 - this.ft) * 0.04; if (++this.fc < 100) return; if (this.ft > 23 && this.scale > 0.6) { this.scale = Math.max(0.6, this.scale - 0.1); this.size(); this.fc = 0; } else if (this.ft > 27 && this.comp && S.set.quality === 'auto') { this.comp.dispose(); this.comp = null; this.scale = 0.75; this.size(); this.fc = -100; } else if (this.ft < 17.6 && this.scale < 1) { this.scale = Math.min(1, this.scale + 0.05); this.size(); this.fc = -200; } }
  render(t) { this.cu.t.value = t % 3600; this.su.update(t); if (this.comp) { const u = this.nada.uniforms; u.t.value = t % 60; u.laju.value = this.laju; u.luka.value = this.luka; this.comp.render(); } else this.r.render(this.scene, this.cam); }
}
