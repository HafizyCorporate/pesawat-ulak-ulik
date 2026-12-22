import * as THREE from 'three';
const chunk = THREE.ShaderChunk;
const BOX = `
  vec3 bx = reflectVec + vec3(1e-5); vec3 bt = max((vec3(42.0,31.0,34.0) - vWP) / bx, (vec3(-42.0,0.0,-34.0) - vWP) / bx);
  reflectVec = normalize(vWP + reflectVec * min(min(bt.x, bt.y), bt.z) - vec3(0.0, 13.0, 0.0));`;
const INV = 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );';
/** bahan kamar: cahaya difus dari lightmap, pantulan dari env map yang diproyeksikan ke bentuk kamar */
export function patchRoom(m) {
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    const env = chunk.envmap_physical_pars_fragment.replace(INV, INV + BOX).replace('return PI * envMapColor.rgb * envMapIntensity;', 'return vec3(0.0);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <envmap_physical_pars_fragment>', env)
      .replace('#include <lights_fragment_begin>', chunk.lights_fragment_begin.replace('#if ( NUM_DIR_LIGHTS > 0 )', '#if 0 && ( NUM_DIR_LIGHTS > 0 )'))
      .replace('#include <lights_fragment_maps>', chunk.lights_fragment_maps.replace('radiance += iblRadiance;', '#ifdef USE_LIGHTMAP\n iblRadiance *= clamp(dot(lightMapIrradiance, vec3(0.45)), 0.05, 1.0);\n#endif\n radiance += iblRadiance;'));
  };
  m.customProgramCacheKey = () => 'kamar'; return m;
}
const LIT = (s, u) => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uSun; uniform float uAmb;')
  .replace('#include <lights_fragment_begin>', chunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= uSun;'))
  .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\nirradiance *= uAmb; radiance *= mix(0.45, 1.0, uAmb);'); };
/** bahan benda bergerak: matahari & cahaya sekitar diatur per pesawat */
export function patchLit(m, u) { m.onBeforeCompile = (s) => LIT(s, u); m.customProgramCacheKey = () => 'gerak'; return m; }
export function patchParts(m, u) {
  m.onBeforeCompile = (s) => { LIT(s, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 rm; varying vec2 vRM;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRM = rm;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRM;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vRM.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vRM.y;'); };
  m.customProgramCacheKey = () => 'komponen'; return m;
}
/** cat pesawat: corak + garis panel + jelaga + gambar hidung */
export function skinMaterial(tex, lv, pattern, decal, info, u) {
  const c = lv.c.map((h) => new THREE.Color('#' + h)), m = new THREE.MeshStandardMaterial({ map: tex, vertexColors: true, metalness: lv.metal ?? 0.12, roughness: 1 });
  const L = info.scale * info.len, rep = lv.p <= 2 ? 1.15 : 1; const nose = info.nose;
  m.onBeforeCompile = (s) => {
    LIT(s, u); Object.assign(s.uniforms, { uC: { value: c }, uPat: { value: pattern }, uDec: { value: decal }, uL: { value: L }, uNose: { value: new THREE.Vector4(nose[1], nose[2], L * 0.062, decal ? 1 : 0) }, uGloss: { value: lv.gloss ?? 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP; varying vec3 vON;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP = position; vON = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP; varying vec3 vON; uniform vec3 uC[4]; uniform sampler2D uPat; uniform sampler2D uDec; uniform float uL; uniform vec4 uNose; uniform float uGloss; vec3 tx;')
      .replace('#include <map_fragment>', `
        tx = texture2D(map, vMapUv).rgb; vec3 on = normalize(vON);
        vec2 pu = vec2(vOP.x + vOP.y * 0.35 * sign(vOP.x), vOP.z) / uL * ${rep.toFixed(2)} + 0.5; vec2 pm = texture2D(uPat, pu).rg;
        vec3 col = mix(mix(uC[0], uC[1], pm.r), uC[2], pm.g);
        col = mix(col, uC[3], smoothstep(0.12, -0.28, on.y) * ${lv.p === 4 || lv.p === 5 ? '0.0' : '1.0'});
        ${lv.p === 4 ? 'col = mix(col, uC[3], smoothstep(-0.35, -0.8, on.y));' : ''} ${lv.p === 5 ? 'col = mix(col, uC[3], smoothstep(-0.02, -0.12, vOP.y));' : ''}
        float nz = smoothstep(-0.452, -0.456, vOP.z / uL); col = mix(col, col * 0.55 + 0.02, nz * ${lv.metal ? '0.0' : '0.8'});
        if (uNose.w > 0.5) { vec2 q = vec2((vOP.z - uNose.y) / (uNose.z * 2.0), (vOP.y - uNose.x) / uNose.z) * 0.5 + 0.5; if (q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0 && abs(on.x) > 0.25) { vec4 dc = texture2D(uDec, q); col = mix(col, dc.rgb / max(dc.a, 0.01), dc.a); } }
        col *= tx.r * 1.16; col = mix(col, col * vec3(0.30, 0.27, 0.25), tx.b * 0.62); diffuseColor.rgb *= col;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(tx.g - uGloss + tx.b * 0.2, 0.12, 0.95);');
  };
  m.customProgramCacheKey = () => 'cat' + lv.p + (lv.metal ? 1 : 0); return m;
}
const cv = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const rnd = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
const pats = {}; const PN = 512;
export function patternTexture(p) {   // R = corak 1, G = corak 2
  if (pats[p]) return pats[p]; const [c, g] = cv(PN), r = rnd(11 + p * 31); g.fillStyle = '#000'; g.fillRect(0, 0, PN, PN); g.globalCompositeOperation = 'lighter';
  const blob = (col, n, q, sx = 1) => { g.fillStyle = col; for (let i = 0; i < n; i++) { const x = r() * PN, y = r() * PN, R = q * (0.6 + r() * 0.8), P = [], k = 11, a0 = r() * 6; for (let a = 0; a < k; a++) P.push([Math.cos(a0 + a / k * 6.283) * R * sx * (0.55 + r() * 0.7), Math.sin(a0 + a / k * 6.283) * R * (0.55 + r() * 0.7)]);
    for (const ox of [-PN, 0, PN]) for (const oy of [-PN, 0, PN]) { g.beginPath(); for (let a = 0; a < k; a++) { const A = P[a], B = P[(a + 1) % k], mx = x + ox + (A[0] + B[0]) / 2, my = y + oy + (A[1] + B[1]) / 2; a ? g.quadraticCurveTo(x + ox + A[0], y + oy + A[1], mx, my) : g.moveTo(mx, my); } const A = P[0], B = P[1]; g.quadraticCurveTo(x + ox + A[0], y + oy + A[1], x + ox + (A[0] + B[0]) / 2, y + oy + (A[1] + B[1]) / 2); g.fill(); } } };
  if (p === 1) { blob('#f00', 13, 62, 1.35); g.globalCompositeOperation = 'source-over'; blob('#0f0', 9, 40, 1.4); }
  if (p === 2) { g.globalCompositeOperation = 'source-over'; for (const [col, w, o] of [['#f00', 34, 0], ['#0f0', 13, 40]]) { g.strokeStyle = col; g.lineWidth = w; for (let y = -64; y < PN + 64; y += 85.33) { g.beginPath(); for (let x = -10; x <= PN + 10; x += 6) g.lineTo(x, y + o + Math.sin(x / PN * 12.566) * 16 + Math.sin(x / PN * 31.4) * 5); g.stroke(); } } }
  if (p === 3) { g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 26; i++) { g.fillStyle = i % 3 === 2 ? '#0f0' : i % 3 ? '#000' : '#f00'; const x = r() * PN, y = r() * PN, a = (r() < 0.5 ? 0.7 : 2.3) + r() * 0.3, l = 70 + r() * 110, w = 22 + r() * 34; g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(-l, -w * 0.3); g.lineTo(l * 0.7, -w); g.lineTo(l, w * 0.4); g.lineTo(-l * 0.6, w); g.fill(); g.restore(); } }
  if (p === 4) { g.fillStyle = '#f00'; for (let y = 16; y < PN; y += 25) for (const s of [-1, 1]) { const x0 = PN / 2 + s * (r() * 10), len = 90 + r() * 150, dy = 26 + r() * 34, w = 5 + r() * 6; g.beginPath(); g.moveTo(x0, y); g.quadraticCurveTo(x0 + s * len * 0.4, y - w * 1.6, x0 + s * len, y + dy); g.quadraticCurveTo(x0 + s * len * 0.4, y + w * 1.4, x0, y + w); g.fill(); if (r() < 0.6) { const q = x0 + s * (120 + r() * 80); g.beginPath(); g.moveTo(q, y + 12); g.quadraticCurveTo(q + s * 40, y + 12, q + s * 90, y + 44); g.quadraticCurveTo(q + s * 36, y + 24, q, y + 12); g.fill(); } } }
  if (p === 5) { g.fillStyle = '#f00'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(PN / 2 + s * 60, 250); g.lineTo(PN / 2 + s * 250, 385); g.lineTo(PN / 2 + s * 250, 440); g.lineTo(PN / 2 + s * 60, 330); g.fill(); } g.fillRect(PN / 2 - 60, 150, 120, 16); g.fillRect(PN / 2 - 60, 174, 120, 6); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = 4; return (pats[p] = t);
}
const decs = {};
export function decalTexture(k) {   // gambar hidung; kiri = arah hidung
  if (k === 'tidak' || !k) return null; if (decs[k]) return decs[k]; const [c, g] = cv(512, 256); g.lineJoin = g.lineCap = 'round';
  if (k === 'hiu') { g.fillStyle = '#7e1416'; g.beginPath(); g.moveTo(30, 120); g.quadraticCurveTo(200, 96, 450, 60); g.quadraticCurveTo(330, 235, 110, 210); g.quadraticCurveTo(40, 180, 30, 120); g.fill(); g.lineWidth = 9; g.strokeStyle = '#141414'; g.stroke(); g.fillStyle = '#f5f3ea';
    for (let i = 0; i < 9; i++) { const x = 52 + i * 42, y = 121 - i * 7.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 40, y - 7); g.lineTo(x + 18, y + 40); g.fill(); } for (let i = 0; i < 7; i++) { const x = 100 + i * 38, y = 205 - Math.pow(i / 7, 2.2) * 78; g.beginPath(); g.moveTo(x, y + 2); g.lineTo(x + 36, y - 7 - i * 2.4); g.lineTo(x + 14, y - 40); g.fill(); } g.fillStyle = '#f5f3ea'; g.beginPath(); g.ellipse(215, 46, 32, 20, -0.2, 0, 7); g.fill(); g.strokeStyle = '#141414'; g.lineWidth = 7; g.stroke(); g.fillStyle = '#141414'; g.beginPath(); g.arc(206, 48, 10, 0, 7); g.fill(); }
  if (k === 'bintang') { g.translate(256, 128); g.beginPath(); for (let i = 0; i < 10; i++) { const R = i % 2 ? 44 : 108, a = i * Math.PI / 5 - Math.PI / 2; g.lineTo(Math.cos(a) * R, Math.sin(a) * R); } g.closePath(); g.fillStyle = '#f2b632'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#1d2a36'; g.stroke(); }
  if (k === 'petir') { g.beginPath(); for (const [x, y] of [[20, 128], [230, 40], [205, 108], [490, 70], [262, 216], [288, 148]]) g.lineTo(x, y); g.closePath(); g.fillStyle = '#f4c22b'; g.fill(); g.lineWidth = 9; g.strokeStyle = '#16191d'; g.stroke(); }
  if (k === 'tengkorak') { g.translate(256, 132); const e = (x, y, a, b, f) => { g.fillStyle = f; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); }; e(-66, -70, 32, 32, '#7a4f2b'); e(66, -70, 32, 32, '#7a4f2b'); e(0, 0, 98, 92, '#9a6638'); e(0, 34, 50, 38, '#e2c69b'); e(0, 18, 16, 11, '#1c130d'); e(-36, -26, 27, 23, '#26313a'); e(36, -26, 27, 23, '#26313a'); e(-40, -32, 11, 8, '#9fd0e6'); e(32, -32, 11, 8, '#9fd0e6'); g.strokeStyle = '#26313a'; g.lineWidth = 9; g.beginPath(); g.moveTo(-96, -34); g.lineTo(96, -34); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.premultiplyAlpha = true; t.flipY = true; return (decs[k] = t);
}
export function spriteAtlas() {   // 4 bingkai: asap, cahaya, percikan, api
  const [c, g] = cv(512), r = rnd(5), rad = (x, y, R, st) => { const q = g.createRadialGradient(x, y, 0, x, y, R); for (const [o, col] of st) q.addColorStop(o, col); g.fillStyle = q; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); };
  for (let i = 0; i < 70; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 62, q = 26 + r() * 30, v = 170 + r() * 85 | 0; rad(128 + Math.cos(a) * d, 128 + Math.sin(a) * d, Math.min(q, 120 - d), [[0, `rgba(${v},${v},${v},.20)`], [0.6, `rgba(${v},${v},${v},.09)`], [1, `rgba(${v},${v},${v},0)`]]); }
  rad(384, 128, 124, [[0, 'rgba(255,255,255,1)'], [0.12, 'rgba(255,255,255,.75)'], [0.4, 'rgba(255,255,255,.18)'], [1, 'rgba(255,255,255,0)']]);
  g.save(); g.translate(128, 384); g.scale(1, 0.09); const q = g.createRadialGradient(0, 0, 0, 0, 0, 120); q.addColorStop(0, '#fff'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 120, 0, 7); g.fill(); g.restore();
  for (let i = 0; i < 60; i++) { const a = r() * 6.28, d = Math.pow(r(), 0.7) * 72, R = 14 + r() * 34, v = r(); rad(384 + Math.cos(a) * d, 384 + Math.sin(a) * d, Math.min(R, 120 - d), [[0, `rgba(255,${150 + v * 105 | 0},${60 + v * 150 | 0},.34)`], [1, 'rgba(255,90,20,0)']]); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.premultiplyAlpha = true; return t;
}
