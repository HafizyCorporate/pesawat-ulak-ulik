// Panggung 3D: renderer, kamar, cahaya, pantulan, bayangan, kualitas adaptif.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'; import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'; import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'; import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { A } from './assets.js'; import { S } from './save.js';
export const quality = () => { const q = S.set.quality; if (q !== 'auto') return q; const m = matchMedia('(pointer:coarse)').matches; return m ? ((navigator.deviceMemory || 6) <= 3 ? 'rendah' : 'sedang') : 'tinggi'; };
// [pajanan, kekuatan pantulan, cahaya sekitar untuk pesawat] tiap arena
const LOOK = { kamar: [1, 1, 1], mandi: [1, 1, 1.7], dapur: [1.18, 1.1, 2.3], keluarga: [1.15, 1.25, 1.7], garasi: [1.15, 1.15, 1.6] };
export class Stage {
  constructor(canvas) {
    this.q = quality(); const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: this.q !== 'tinggi', powerPreference: 'high-performance' })); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0; r.shadowMap.enabled = this.q !== 'rendah'; r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#9fb6c8'); this.cam = new THREE.PerspectiveCamera(62, 1, 0.08, 220); this.scale = 1; this.ft = 16; this.fc = 0; addEventListener('resize', () => this.size());
  }
  build() {
    const s = this.scene, L = (this.sun = new THREE.DirectionalLight('#fff', 1)); this.sd = new THREE.Vector3(0, -1, 0); s.add(L, L.target);
    if (this.q !== 'rendah') { L.castShadow = true; L.shadow.mapSize.set(1024, 1024); const c = L.shadow.camera; c.left = c.bottom = -2.2; c.right = c.top = 2.2; c.near = 1; c.far = 24; L.shadow.bias = -0.0006; L.shadow.normalBias = 0.012; }
    this.dust(); if (this.q === 'tinggi') { const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }); this.comp = new EffectComposer(this.r, rt); this.comp.addPass(new RenderPass(s, this.cam)); this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.2, 0.55, 1.6); this.comp.addPass(this.bloom); this.comp.addPass(new OutputPass()); }
    this.size();
  }
  /** pasang arena yang baru dimuat: cahaya, pantulan, berkas sinar */
  setMap() {
    const s = this.scene, m = A.meta, d = m.sun, L = this.sun, [hx, H, hz] = m.size; s.add(A.room); this.beams?.removeFromParent(); this.beams = null; const old = this.env; s.environment = null;
    this.night = !d; if (d) { this.sd.set(-d[0], -d[1], -d[2]).normalize(); L.color.setRGB(...m.sunCol); L.intensity = m.sunI; } else { this.sd.set(0, -1, 0); L.color.setRGB(...m.sunCol); L.intensity = 0; } this.r.toneMappingExposure = (LOOK[A.map] || LOOK.kamar)[0]; s.environmentIntensity = (LOOK[A.map] || LOOK.kamar)[1];
    // rekam arena dari tengah untuk pantulan
    const t = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cc = new THREE.CubeCamera(0.1, 200, t); cc.position.set(0, H * 0.42, 0); s.add(cc); const hide = s.children.filter((o) => o !== A.room && o !== cc && o.visible && !o.isLight); for (const o of hide) o.visible = false; const tm = this.r.toneMapping; this.r.toneMapping = THREE.NoToneMapping; cc.update(this.r, s); this.r.toneMapping = tm; for (const o of hide) o.visible = true;
    const pg = new THREE.PMREMGenerator(this.r); this.env = pg.fromCubemap(t.texture).texture; s.remove(cc); t.dispose(); pg.dispose(); s.environment = this.env; old?.dispose(); for (const q of A.roomMats) q.needsUpdate = true; if (d) this.beam(m, hx); this.du2.value.set(hx * 1.9, H * 0.9, hz * 1.9);
  }
  /** cahaya matahari yang tampak di udara */
  beam(M, hx) {
    const d = this.sd.clone().negate(), g = new THREE.BufferGeometry(), P = [], U = [], I = []; let n = 0; for (const [z0, z1, y0, y1] of M.win) for (let z = z0 + 1.2; z < z1; z += 3.5) { const L = hx; for (const [y, v] of [[y0, 0], [y1, 1]]) for (const t of [0, 1]) { P.push(hx - 1 + d.x * L * t, y + d.y * L * t, z + d.z * L * t); U.push(t, v); } I.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4; } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(...M.sunCol) } }, vertexShader: 'varying vec2 u; varying vec3 w; void main(){ u=uv; w=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.0);}', fragmentShader: 'uniform vec3 c; varying vec2 u; varying vec3 w; void main(){ float a=(1.0-u.x)*smoothstep(0.0,0.2,u.y)*smoothstep(1.0,0.8,u.y)*smoothstep(0.0,0.05,u.x); a*=smoothstep(0.5,4.0,distance(w,cameraPosition)); gl_FragColor=vec4(c*a*0.011,1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); m.renderOrder = 3; m.frustumCulled = false; this.scene.add(m); this.beams = m;
  }
  dust() { const n = this.q === 'rendah' ? 120 : 420, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p[i * 3] = Math.random() - 0.5; p[i * 3 + 1] = Math.random(); p[i * 3 + 2] = Math.random() - 0.5; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); this.du = { value: 0 }; this.du2 = { value: new THREE.Vector3(80, 28, 64) }; const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: this.du, b: this.du2 }, vertexShader: 'uniform float t; uniform vec3 b; varying float a; void main(){ vec3 p=position*b; p.x+=sin(t*0.13+p.y)*1.5; p.y+=sin(t*0.17+p.x)*0.9; p.z+=cos(t*0.11+p.z)*1.4; vec4 q=viewMatrix*vec4(p,1.0); a=smoothstep(26.0,4.0,-q.z)*smoothstep(0.5,2.5,-q.z); gl_PointSize=clamp(26.0/-q.z,1.0,5.0); gl_Position=projectionMatrix*q; }', fragmentShader: 'varying float a; void main(){ float d=length(gl_PointCoord-0.5); gl_FragColor=vec4(vec3(1.0,0.9,0.72)*smoothstep(0.5,0.0,d)*a*0.3,1.0); }' })); m.frustumCulled = false; this.scene.add(m); }
  sunVis(x, y, z) { if (this.night) return 0; const d = this.sd, t = (A.meta.size[0] - 1.1 - x) / d.x, Y = y + d.y * t, Z = z + d.z * t; if (!A.meta.win.some((w) => Z > w[0] && Z < w[1] && Y > w[2] && Y < w[3])) return 0; const f = A.sdf.cast(x + d.x * 0.7, y + d.y * 0.7, z + d.z * 0.7, d.x, d.y, d.z, Math.max(0, t - 3), 0.3); return f >= t - 3.05 ? 1 : 0; }
  amb(x, y, z) { const d = Math.min(1, A.sdf.sample(x, Math.min(27, y + 1.5), z) / 3.2); return (0.5 + 0.5 * d) * (LOOK[A.map] || LOOK.kamar)[2]; }
  focus(p) { const L = this.sun; L.position.copy(p).addScaledVector(this.sd, 12); L.target.position.copy(p); }
  size() { const w = innerWidth, h = innerHeight, cap = this.q === 'rendah' ? 720 : this.q === 'sedang' ? 1080 : 1440, pr = Math.min(devicePixelRatio || 1, cap / Math.min(w, h)) * this.scale; this.r.setPixelRatio(pr); this.r.setSize(w, h, false); if (this.comp) { this.comp.setPixelRatio(pr); this.comp.setSize(w, h); } this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
  /** turunkan resolusi bila HP kewalahan, naikkan lagi bila longgar */
  adapt(dt) { if (dt > 0.2) return; this.ft += (dt * 1000 - this.ft) * 0.04; if (++this.fc < 100) return; if (this.ft > 23 && this.scale > 0.6) { this.scale = Math.max(0.6, this.scale - 0.1); this.size(); this.fc = 0; } else if (this.ft < 17.6 && this.scale < 1) { this.scale = Math.min(1, this.scale + 0.05); this.size(); this.fc = -200; } }
  render(t) { this.du.value = t; if (this.comp) this.comp.render(); else this.r.render(this.scene, this.cam); }
}
