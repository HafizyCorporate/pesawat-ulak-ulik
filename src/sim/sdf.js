// Peta jarak (SDF) kamar: dipakai untuk tabrakan, garis pandang, dan navigasi AI.
export class SDF {
  constructor(meta, bytes) {
    this.m = meta; this.b = bytes; [this.nx, this.ny, this.nz] = meta.dim;
    this.c = meta.cell; [this.ox, this.oy, this.oz] = meta.origin; this.k = meta.scale;
    this.hx = meta.size[0]; this.H = meta.size[1]; this.hz = meta.size[2];
  }
  sample(x, y, z) {
    const { nx, ny, nz, b } = this;
    // jarak ke dinding dipakai juga supaya titik di luar kamar selalu bernilai negatif
    const wall = Math.min(this.hx - Math.abs(x), this.hz - Math.abs(z), y, this.H - y);
    let fx = (x - this.ox) / this.c, fy = (y - this.oy) / this.c, fz = (z - this.oz) / this.c;
    fx = fx < 0 ? 0 : fx > nx - 1.001 ? nx - 1.001 : fx; fy = fy < 0 ? 0 : fy > ny - 1.001 ? ny - 1.001 : fy; fz = fz < 0 ? 0 : fz > nz - 1.001 ? nz - 1.001 : fz;
    const i = fx | 0, j = fy | 0, k = fz | 0, u = fx - i, v = fy - j, w = fz - k, o = (k * ny + j) * nx + i, P = nx * ny;
    const a = b[o] * (1 - u) + b[o + 1] * u, c = b[o + nx] * (1 - u) + b[o + nx + 1] * u;
    const d = b[o + P] * (1 - u) + b[o + P + 1] * u, e = b[o + P + nx] * (1 - u) + b[o + P + nx + 1] * u;
    return Math.min(wall, ((a * (1 - v) + c * v) * (1 - w) + (d * (1 - v) + e * v) * w) * this.k);
  }
  grad(x, y, z, out = [0, 0, 0]) {
    const h = 0.6;
    out[0] = this.sample(x + h, y, z) - this.sample(x - h, y, z);
    out[1] = this.sample(x, y + h, z) - this.sample(x, y - h, z);
    out[2] = this.sample(x, y, z + h) - this.sample(x, y, z - h);
    const l = Math.hypot(out[0], out[1], out[2]);
    if (l < 1e-5) { out[0] = 0; out[1] = 1; out[2] = 0; } else { out[0] /= l; out[1] /= l; out[2] /= l; }
    return out;
  }
  /** jarak bebas sepanjang arah (sphere tracing); r = jari-jari benda */
  cast(x, y, z, dx, dy, dz, max, r = 0.3) {
    let t = 0;
    for (let n = 0; n < 90 && t < max; n++) {
      const d = this.sample(x + dx * t, y + dy * t, z + dz * t) - r;
      if (d <= 0.02) return t;
      t += d < 0.2 ? 0.2 : d;
    }
    return max;
  }
  los(a, b, r = 0.15) {
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, L = Math.hypot(dx, dy, dz) || 1;
    return this.cast(a.x, a.y, a.z, dx / L, dy / L, dz / L, L, r) >= L - 0.6;
  }
}
