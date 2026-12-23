// Peta laut dua dimensi: jarak ke daratan (positif = air) dan tinggi daratan. Dipakai kapal, peluru, dan AI.
export class Laut {
  /** meta: { nx, nz, hx, hz }, d: jarak per titik, h: tinggi daratan per titik */
  constructor(meta, d, h) { Object.assign(this, { nx: meta.nx, nz: meta.nz, hx: meta.hx, hz: meta.hz, d, t: h }); this.cx = (this.nx - 1) / (2 * this.hx); this.cz = (this.nz - 1) / (2 * this.hz); this.petak(); }
  /** dua larik dalam satu berkas: Int16 jarak x100, lalu Uint8 tinggi x4 */
  static dari(meta, buf) { const n = meta.nx * meta.nz, a = new Int16Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + n * 2)), b = buf.subarray(n * 2, n * 3), d = new Float32Array(n), h = new Float32Array(n); for (let i = 0; i < n; i++) { d[i] = a[i] / 100; h[i] = b[i] / 4; } return new Laut(meta, d, h); }
  baca(a, x, z) { const fx = Math.max(0, Math.min(this.nx - 1.001, (x + this.hx) * this.cx)), fz = Math.max(0, Math.min(this.nz - 1.001, (z + this.hz) * this.cz)), i = fx | 0, k = fz | 0, u = fx - i, v = fz - k, o = k * this.nx + i; return (a[o] * (1 - u) + a[o + 1] * u) * (1 - v) + (a[o + this.nx] * (1 - u) + a[o + this.nx + 1] * u) * v; }
  /** jarak bebas dari daratan dan tepi arena */
  jarak(x, z) { return Math.min(this.baca(this.d, x, z), this.hx - Math.abs(x), this.hz - Math.abs(z)); }
  tinggi(x, z) { return this.baca(this.t, x, z); }
  normal(x, z) { const h = 0.8, a = this.jarak(x + h, z) - this.jarak(x - h, z), b = this.jarak(x, z + h) - this.jarak(x, z - h), l = Math.hypot(a, b); return l < 1e-5 ? [0, 1] : [a / l, b / l]; }
  /** jarak yang bisa ditempuh sepanjang arah sebelum menabrak daratan */
  sinar(x, z, dx, dz, max, r = 0) { let t = 0; for (let n = 0; n < 60 && t < max; n++) { const d = this.jarak(x + dx * t, z + dz * t) - r; if (d <= 0.05) return t; t += Math.max(0.35, d); } return max; }
  /** garis pandang: hanya terhalang daratan yang cukup tinggi */
  tampak(a, b, y = 1.6) { const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz) || 1; let t = 0; for (let n = 0; n < 60 && t < L; n++) { const x = a.x + dx / L * t, z = a.z + dz / L * t, d = this.baca(this.d, x, z); if (d <= 0.05 && this.tinggi(x, z) > y) return false; t += Math.max(0.8, d); } return true; }
  /** petak kasar untuk mencari jalan */
  petak() { const S = (this.S = 4), W = (this.W = Math.ceil(2 * this.hx / S)), H = (this.H = Math.ceil(2 * this.hz / S)); this.b = new Uint8Array(W * H); for (let k = 0; k < H; k++) for (let i = 0; i < W; i++) { const [x, z] = this.pusat(i, k), d = this.jarak(x, z); this.b[k * W + i] = d < 2.1 ? 0 : d < 4 ? 3 : d < 6 ? 2 : 1; } this.g = new Float32Array(W * H); this.dr = new Int32Array(W * H); this.cap = new Int32Array(W * H); this.no = 0; }
  pusat(i, k) { return [(i + 0.5) * this.S - this.hx, (k + 0.5) * this.S - this.hz]; }
  sel(x, z) { const { W, H, S, b } = this; let i = Math.max(0, Math.min(W - 1, ((x + this.hx) / S) | 0)), k = Math.max(0, Math.min(H - 1, ((z + this.hz) / S) | 0)); if (b[k * W + i]) return k * W + i; let m = 1e9, o = -1; for (let r = 1; r < 9 && o < 0; r++) for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) { const u = i + p, v = k + q; if (u < 0 || v < 0 || u >= W || v >= H || !b[v * W + u]) continue; const e = p * p + q * q; if (e < m) { m = e; o = v * W + u; } } return o; }
  /** A*: daftar titik dari a ke b menghindari pulau. Lurus kalau memang lapang. */
  jalan(ax, az, bx, bz, r = 1.6) {
    const L = Math.hypot(bx - ax, bz - az); if (L < 1 || this.sinar(ax, az, (bx - ax) / L, (bz - az) / L, L, r) >= L - 0.6) return [[bx, bz]]; const { W, H, b, g, dr, cap } = this, A = this.sel(ax, az), B = this.sel(bx, bz); if (A < 0 || B < 0) return [[bx, bz]];
    const no = ++this.no, hp = [], hv = [], push = (n, f) => { let i = hp.length; hp.push(n); hv.push(f); while (i) { const p = (i - 1) >> 1; if (hv[p] <= f) break; hp[i] = hp[p]; hv[i] = hv[p]; i = p; } hp[i] = n; hv[i] = f; }, pop = () => { const n = hp[0], l = hp.pop(), f = hv.pop(), N = hp.length; if (N) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= N) break; if (c + 1 < N && hv[c + 1] < hv[c]) c++; if (hv[c] >= f) break; hp[i] = hp[c]; hv[i] = hv[c]; i = c; } hp[i] = l; hv[i] = f; } return n; };
    const tx = B % W, tz = (B / W) | 0, est = (n) => Math.hypot(n % W - tx, ((n / W) | 0) - tz); g[A] = 0; cap[A] = no; dr[A] = -1; push(A, est(A)); let ok = false; for (let it = 0; hp.length && it < 4000; it++) { const n = pop(); if (n === B) { ok = true; break; } const i = n % W, k = (n / W) | 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { if (!p && !q) continue; const u = i + p, v = k + q; if (u < 0 || v < 0 || u >= W || v >= H) continue; const m = v * W + u; if (!b[m] || (p && q && (!b[k * W + u] || !b[v * W + i]))) continue; const c = g[n] + (p && q ? 1.414 : 1) * b[m]; if (cap[m] !== no || c < g[m] - 1e-4) { cap[m] = no; g[m] = c; dr[m] = n; push(m, c + est(m)); } } }
    if (!ok) return [[bx, bz]]; const raw = []; for (let n = B; n >= 0; n = dr[n]) raw.push(this.pusat(n % W, (n / W) | 0)); raw.reverse(); raw[raw.length - 1] = [bx, bz]; const o = []; let x = ax, z = az, i = 0; while (i < raw.length) { let j = raw.length - 1; for (; j > i; j--) { const dx = raw[j][0] - x, dz = raw[j][1] - z, l = Math.hypot(dx, dz) || 1; if (this.sinar(x, z, dx / l, dz / l, l, r) >= l - 0.6) break; } o.push(raw[j]); [x, z] = raw[j]; i = j + 1; } return o;
  }
}
