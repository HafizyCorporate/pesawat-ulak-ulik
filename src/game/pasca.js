// Pascaproses ringan sekali jalan: pendar cahaya, penajaman, nada warna, dan tepi gelap. Cukup murah untuk HP kelas menengah.
import * as THREE from 'three';
const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const tri = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); return g; };
const bahan = (f, u) => new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: VS, fragmentShader: f });
const TURUN = `uniform sampler2D s; uniform vec2 h; uniform float awal; varying vec2 u; vec3 t(vec2 o){ vec3 c = min(texture2D(s, u + o * h).rgb, vec3(24.0)); if (awal > 0.5) { float l = max(c.r, max(c.g, c.b)); c *= smoothstep(0.85, 1.7, l) / (1.0 + l * 0.12); } return c; }
  void main(){ gl_FragColor = vec4(t(vec2(0.0)) * 0.5 + (t(vec2(-1.0)) + t(vec2(1.0)) + t(vec2(1.0, -1.0)) + t(vec2(-1.0, 1.0))) * 0.125, 1.0); }`;
const NAIK = `uniform sampler2D s, d; uniform vec2 h; varying vec2 u; vec3 t(vec2 o){ return texture2D(s, u + o * h).rgb; }
  void main(){ gl_FragColor = vec4(texture2D(d, u).rgb + ((t(vec2(-2.0, 0.0)) + t(vec2(2.0, 0.0)) + t(vec2(0.0, 2.0)) + t(vec2(0.0, -2.0))) + 2.0 * (t(vec2(-1.0, 1.0)) + t(vec2(1.0)) + t(vec2(1.0, -1.0)) + t(vec2(-1.0)))) / 12.0 * 0.85, 1.0); }`;
const AKHIR = `uniform sampler2D s, d; uniform vec2 h; uniform float t, laju, luka, tajam; uniform vec3 n; varying vec2 u; float ac(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main(){ vec2 q = u - 0.5; float r = dot(q, q); vec3 c = texture2D(s, u).rgb;
    if (laju > 0.03) { float j = ac(u + t); for (int i = 1; i < 6; i++) c += texture2D(s, u - q * (float(i) + j) / 6.0 * laju * 0.045 * smoothstep(0.02, 0.35, r)).rgb; c /= 6.0; }
    else { vec3 a = texture2D(s, u + vec2(h.x, 0.0)).rgb + texture2D(s, u - vec2(h.x, 0.0)).rgb + texture2D(s, u + vec2(0.0, h.y)).rgb + texture2D(s, u - vec2(0.0, h.y)).rgb; vec3 b = c - a * 0.25; c += clamp(b * tajam, -0.18 * c, 0.3 * c); }
    c += texture2D(d, u).rgb * 0.34; gl_FragColor = vec4(c, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    c = gl_FragColor.rgb; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, 1.06 - luka * 0.5); c = mix(c, c * c * (3.0 - 2.0 * c), 0.4); c *= mix(vec3(1.0), n, smoothstep(0.1, 0.8, l)); c = mix(c, c * vec3(0.93, 1.0, 1.06), 1.0 - smoothstep(0.0, 0.35, l)); c *= 1.0 - r * 0.5; c += (ac(u * 713.0 + fract(t)) - 0.5) * 0.016; gl_FragColor = vec4(c, 1.0); }`;
const TINGKAT = 4;
export class Pasca {
  constructor(r, scene, kam, samples) {
    Object.assign(this, { r, scene, kam }); const o = { type: THREE.HalfFloatType, depthBuffer: false }; this.a = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples }); this.t = Array.from({ length: TINGKAT }, () => new THREE.WebGLRenderTarget(4, 4, o)); this.n = Array.from({ length: TINGKAT - 1 }, () => new THREE.WebGLRenderTarget(4, 4, o));
    const S = () => ({ s: { value: null }, d: { value: null }, h: { value: new THREE.Vector2() } }); this.mt = bahan(TURUN, { ...S(), awal: { value: 0 } }); this.mn = bahan(NAIK, S()); this.u = { ...S(), t: { value: 0 }, laju: { value: 0 }, luka: { value: 0 }, tajam: { value: 0.55 }, n: { value: new THREE.Vector3(1, 1, 1) } }; this.ma = bahan(AKHIR, this.u); this.q = new THREE.Mesh(tri(), this.mt); this.q.frustumCulled = false; this.pr = 1;
  }
  static bisa(r) { const e = r.extensions; return e.has('EXT_color_buffer_float') || e.has('EXT_color_buffer_half_float'); }
  setPixelRatio(p) { this.pr = p; }
  setSize(w, h) { w = Math.max(4, Math.round(w * this.pr)); h = Math.max(4, Math.round(h * this.pr)); this.a.setSize(w, h); this.t.forEach((t, i) => { const k = 4 << i, a = Math.max(2, Math.round(w / k)), b = Math.max(2, Math.round(h / k)); t.setSize(a, b); this.n[i]?.setSize(a, b); }); }
  lukis(m, ke, s, d) { const u = m.uniforms, r = this.r; u.s.value = s.texture; if (d) u.d.value = d.texture; u.h.value.set(1 / s.width, 1 / s.height); this.q.material = m; r.setRenderTarget(ke); r.render(this.q, cam); }
  render() {
    const r = this.r, o = r.getRenderTarget(); r.setRenderTarget(this.a); r.render(this.scene, this.kam); const { t, n } = this; for (let i = 0; i < TINGKAT; i++) { this.mt.uniforms.awal.value = i ? 0 : 1; this.lukis(this.mt, t[i], i ? t[i - 1] : this.a); }
    let b = t[TINGKAT - 1]; for (let i = TINGKAT - 2; i >= 0; i--) { this.lukis(this.mn, n[i], b, t[i]); b = n[i]; } this.lukis(this.ma, o, this.a, b);
  }
  dispose() { for (const x of [this.a, ...this.t, ...this.n, this.mt, this.mn, this.ma, this.q.geometry]) x.dispose(); }
}
