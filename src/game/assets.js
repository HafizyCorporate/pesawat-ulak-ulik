import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'; import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { SDF } from '../sim/sdf.js'; import { patchRoom, patchParts, patchLit, skinMaterial, patternTexture, decalTexture } from './materials.js'; import { LIVERY, CANOPY } from '../sim/data.js';
export const A = { jets: {}, stores: {}, info: null, sdf: null, room: null };
const U = (p) => 'assets/' + p; const LM_RANGE = 8;
const TX = { floor: ['floor', 'floor', 0.5, 0], wall: [null, 'plaster', 0.85, 0], wallpaper: ['wallpaper', 'plaster', 0.8, 0], fabric: ['fabric', 'fabric', 0.95, 0], knit: ['knit', 'knit', 0.95, 0], birch: ['birch', 'birch', 0.5, 0], walnut: ['walnut', 'birch', 0.45, 0], duvet: ['duvet', null, 0.92, 0], rug: ['rug', 'rug', 0.97, 0], posters: ['posters', null, 0.3, 0], books: ['books', null, 0.55, 0], blocks: ['blocks', null, 0.5, 0], globe: ['globe', null, 0.25, 0], gloss: [null, null, 0.24, 0], matte: [null, null, 0.6, 0], chrome: [null, null, 0.24, 1] };
// warna, kasar, logam untuk komponen kecil pesawat
const PART = { cockpit: ['16181b', 0.7, 0], metal: ['6d655c', 0.36, 1], dark: ['0b0c0d', 0.75, 0], pilot: ['4a5636', 0.85, 0], white: ['dfe1df', 0.38, 0], frame: ['2b2f33', 0.5, 0.2], accent: ['b8261c', 0.42, 0] };
export async function loadAll(onP, quality) {
  const gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), tl = new THREE.TextureLoader(); let done = 0, tot = 0; const T = (p) => { tot++; return p.then((v) => { onP(++done / tot); return v; }); };
  const tex = (f, srgb, rep = true) => T(tl.loadAsync(U(f)).then((t) => { t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = quality === 'rendah' ? 2 : 8; return t; }));
  const names = new Set(), nors = new Set(['fabric']); for (const [a, n] of Object.values(TX)) { if (a) names.add(a); if (n) nors.add(n); }
  const alb = {}, nor = {}; const jobs = [];
  for (const n of names) jobs.push(tex(`tex/${n}_albedo.webp`, true).then((t) => (alb[n] = t))); for (const n of nors) if (quality !== 'rendah' || n === 'floor') jobs.push(tex(`tex/${n}_normal.webp`, false).then((t) => (nor[n] = t)));
  let rough, out, lm, room; jobs.push(tex('tex/floor_rough.webp', false).then((t) => (rough = t)), tex('tex/outside_albedo.webp', true, false).then((t) => (out = t)));
  jobs.push(T(lightmap(quality)).then((t) => (lm = t)), T(gl.loadAsync(U('room.glb'))).then((g) => (room = g.scene)));
  jobs.push(T(Promise.all([fetch(U('room.json')).then((r) => r.json()), fetch(U('sdf.bin')).then((r) => r.arrayBuffer())])).then(([m, b]) => { A.meta = m; A.sdf = new SDF(m, new Uint8Array(b)); }));
  jobs.push(T(fetch(U('jets.json')).then((r) => r.json())).then((j) => (A.info = j)));
  for (const j of ['elang', 'garuda', 'rajawali', 'siluman']) jobs.push(Promise.all([T(gl.loadAsync(U(j + '.glb'))), tex(j + '_skin.webp', false, false)]).then(([g, t]) => { A.jets[j] = { ...split(g.scene), tex: t }; }));
  jobs.push(T(gl.loadAsync(U('stores.glb'))).then((g) => { for (const o of [...g.scene.children]) { const w = new THREE.Group(); w.add(o); o.position.set(0, 0, 0); w.updateMatrixWorld(true); A.stores[baseName(o)] = raw(w); } }));
  await Promise.all(jobs);
  room.scale.setScalar(10); room.updateMatrixWorld(true);
  const mats = []; room.traverse((o) => {
    if (!o.isMesh) return; const n = o.material.name; o.frustumCulled = false; o.matrixAutoUpdate = false; o.updateMatrix();
    if (n === 'emit') { o.material = new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(1.9, 1.9, 1.9), side: THREE.DoubleSide }); return; }
    if (n === 'outside') { o.material = new THREE.MeshBasicMaterial({ map: out, color: new THREE.Color(2.3, 2.25, 2.1), side: THREE.DoubleSide }); return; }
    if (n === 'glass') { o.material = new THREE.MeshStandardMaterial({ color: '#cfe4ee', transparent: true, opacity: 0.1, roughness: 0.04, depthWrite: false }); o.renderOrder = 1; return; }
    const d = TX[n]; if (!d) return console.warn('bahan?', n); const [a, nm, r, me] = d;
    o.material = patchRoom(new THREE.MeshStandardMaterial({ map: a ? alb[a] : null, normalMap: (nm && nor[nm]) || null, roughness: r, metalness: me, vertexColors: true, lightMap: lm, lightMapIntensity: Math.PI * LM_RANGE, side: n === 'fabric' || n === 'gloss' ? THREE.DoubleSide : THREE.FrontSide }));
    if (n === 'rug') { const q = nor.rug; if (q) { q.repeat.set(12, 9); q.needsUpdate = true; } o.material.normalScale.set(0.55, 0.55); }
    if (n === 'floor') { o.material.roughnessMap = rough; o.material.roughness = 1; o.material.normalScale.set(0.7, 0.7); } if (n === 'wall') o.material.normalScale.set(0.5, 0.5); mats.push(o.material);
  });
  A.room = room; A.roomMats = mats; return A;
}
async function lightmap(q) {   // kualitas rendah: perkecil agar hemat memori
  const b = await (await fetch(U('lightmap.webp'))).blob(); const o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }; if (q !== 'tinggi') { o.resizeWidth = o.resizeHeight = 2048; o.resizeQuality = 'high'; }
  const t = new THREE.Texture(await createImageBitmap(b, o)); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.channel = 1; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}
const baseName = (o) => o.name.replace(/_\d+$/, '');
function raw(scene) {   // {namaBahan: geometry float} dengan transform diterapkan
  const o = {}; scene.updateMatrixWorld(true); scene.traverse((m) => { if (!m.isMesh) return; const g = new THREE.BufferGeometry(), s = m.geometry, N = s.attributes.position.count; const cp = (a, k, d) => { const r = new Float32Array(N * k); for (let i = 0; i < N; i++) for (let j = 0; j < k; j++) r[i * k + j] = a ? a.getComponent(i, j) : d; return new THREE.BufferAttribute(r, k); };
    g.setAttribute('position', cp(s.attributes.position, 3)); g.setAttribute('normal', cp(s.attributes.normal, 3)); g.setAttribute('uv', cp(s.attributes.uv, 2, 0)); g.setAttribute('color', cp(s.attributes.color, 3, 1)); g.setIndex(s.index ? Array.from(s.index.array) : [...Array(N).keys()]); g.applyMatrix4(m.matrixWorld); g.normalizeNormals(); o[m.material.name] = g; }); return o;
}
const split = (scene) => ({ g: raw(scene) });
function tint(g, name, col) { g = g.clone(); const [h, r, m] = PART[name] || [col, 0.45, 0.1], c = new THREE.Color('#' + (PART[name] ? h : col)), a = g.attributes.color.array, n = a.length / 3, rm = new Float32Array(n * 2); for (let i = 0; i < n; i++) { a[i * 3] *= c.r; a[i * 3 + 1] *= c.g; a[i * 3 + 2] *= c.b; rm[i * 2] = r; rm[i * 2 + 1] = m; } g.setAttribute('rm', new THREE.BufferAttribute(rm, 2)); g.deleteAttribute('uv'); return g; }
/** daftar benda gantung sesuai senjata dan aksesoris */
function loadout(id, up, acc) {
  const I = A.info[id], o = [], add = (k, p, r = 0) => o.push([k, p, r]), both = (k, p, r) => { add(k, p, r); add(k, [-p[0], p[1], p[2]], r); }, py = I.pyl, drop = (p, d) => [p[0], p[1] - d * I.scale, p[2]];
  const smoke = acc.trail && acc.trail !== 'tidak', st = acc.stores;
  if (I.tipRail) both(smoke ? 'smoke' : up.missile ? 'ir' : null, I.tip); else if (smoke) both('smoke', drop(py[2], 0.34));
  if (up.missile >= 1 && !(smoke && !I.tipRail)) { both('pylon', py[2]); both('ir', drop(py[2], 0.3)); }
  if (up.missile >= 3 || (up.missile >= 2 && st !== 'tank')) { both('pylon', py[1]); both(up.missile >= 3 ? 'radar' : 'ir', drop(py[1], 0.32)); }
  if (st === 'tank') { both('pylon', py[0]); both('tank', drop(py[0], 0.12)); if (id !== 'siluman') add('tank', I.belly); } if (st === 'pod') add('pod', I.cheek); if (st === 'ecm') add('ecm', I.belly); if (st === 'cft') { const y = { elang: 0.62, garuda: 0.62, rajawali: 0.5, siluman: 0.66 }[id] * I.scale, x = { elang: 0.62, garuda: 0.78, rajawali: 1.05, siluman: 1.1 }[id] * I.scale; both('cft', [x, y, 0.4 * I.scale], 0.28); }
  if (up.flare) both('flare', [I.cheek[0] * 0.5, I.belly[1] * 0.72, I.len * I.scale * 0.24]); return o.filter((q) => q[0]);
}
export class JetView extends THREE.Group {
  constructor(id, up = {}, acc = {}) {
    super(); this.jet = id; const J = A.jets[id], I = (this.info = A.info[id]), lv = LIVERY[acc.livery] || LIVERY.polos; const u = (this.u = { uSun: { value: 0 }, uAmb: { value: 1 } });
    this.skin = new THREE.Mesh(J.g.skin, skinMaterial(J.tex, lv, patternTexture(lv.p), decalTexture(acc.decal), I, u)); const list = []; for (const n in J.g) if (PART[n]) list.push(tint(J.g[n], n)); const M = new THREE.Matrix4(), E = new THREE.Euler(), Q = new THREE.Quaternion();
    for (const [k, p, r] of loadout(id, up, acc)) for (const n in A.stores[k]) { if (n === 'glow') continue; const g = tint(A.stores[k][n], n === 'glass' ? 'dark' : n, lv.c[0]); const S = I.scale * (k === 'cft' ? 1 : 1.12); M.compose(new THREE.Vector3(...p), Q.setFromEuler(E.set(0, 0, r * -Math.sign(p[0]))), new THREE.Vector3(S, S, S)); list.push(g.applyMatrix4(M)); }
    this.parts = new THREE.Mesh(mergeGeometries(list), patchParts(new THREE.MeshStandardMaterial({ vertexColors: true }), u)); const cp = CANOPY[acc.canopy] || CANOPY.bening, tinted = acc.canopy && acc.canopy !== 'bening';
    this.glass = new THREE.Mesh(J.g.glass, patchLit(new THREE.MeshStandardMaterial({ color: '#' + cp.c, transparent: true, opacity: tinted ? 0.62 : 0.3, roughness: 0.05, metalness: tinted ? 0.75 : 0.1, envMapIntensity: 1.7, side: THREE.DoubleSide, depthWrite: false }), u)); this.glow = new THREE.Mesh(J.g.glow, new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.5, 0.12) }));
    this.add(this.skin, this.parts, this.glass, this.glow); this.skin.castShadow = this.parts.castShadow = true; this.skin.receiveShadow = this.parts.receiveShadow = true;
    this.burn = I.nozzle.map((n) => { const m = new THREE.Mesh(coneGeo(), burnMat()); m.position.set(n[0], n[1], n[2] - 0.02); m.scale.set(n[3], n[3], 1); this.add(m); return m; });
  }
  setBurn(k, t) { const off = k < 0; k = Math.max(0, k); for (const m of this.burn) { m.visible = !off; const z = 0.28 + k * 0.75 + Math.sin(t * 61) * 0.025; m.scale.z = z; m.material.uniforms.k.value = 0.4 + k * 0.75; } if (off) return this.glow.material.color.setRGB(0.05, 0.03, 0.02); this.glow.material.color.setRGB(0.9 + k * 2.2, 0.28 + k * 0.8, 0.08 + k * 0.3); }
  dispose() { this.skin.material.dispose(); this.parts.geometry.dispose(); this.parts.material.dispose(); this.glass.material.dispose(); this.glow.material.dispose(); for (const b of this.burn) b.material.dispose(); }
}
let cg; const coneGeo = () => (cg ||= (() => { const g = new THREE.CylinderGeometry(0.12, 0.92, 1, 18, 8, true); g.rotateX(Math.PI / 2); g.translate(0, 0, 0.5); return g; })());
const burnMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { k: { value: 0.5 } }, vertexShader: 'varying float z; varying float f; void main(){ z = position.z; vec4 p = modelViewMatrix * vec4(position,1.0); f = abs(normalize(normalMatrix*normal).z); gl_Position = projectionMatrix * p; }',
  fragmentShader: 'uniform float k; varying float z; varying float f; void main(){ float a = pow(1.0 - z, 1.6) * (0.35 + f * 0.9); float d = 0.75 + 0.25 * sin(z * 26.0); vec3 c = mix(vec3(0.45,0.62,1.5), vec3(1.6,0.62,0.16), smoothstep(0.0,0.45,z)); gl_FragColor = vec4(c * a * d * k * 1.5, 1.0); #include <tonemapping_fragment>\n #include <colorspace_fragment>\n }'.replace('#include <tonemapping', '\n#include <tonemapping') });
