// Klien online + penghubung ke World. Tiap pemain menghitung pesawatnya sendiri; tuan rumah menghitung bot, tank, dan menara.
const r2 = (v) => Math.round(v * 100) / 100, r3 = (v) => Math.round(v * 1000) / 1000, fin = (...a) => a.every(Number.isFinite);
export class Net {
  constructor() { this.cb = {}; this.ws = null; this.room = null; this.id = null; this.ping = 0; }
  on(e, f) { this.cb[e] = f; return this; }
  open(url) { this.close(); return new Promise((ok, no) => { let w; try { w = new WebSocket(url); } catch { return no(new Error('Alamat server tidak valid.')); } const t = setTimeout(() => { w.close(); no(new Error('Server tidak menjawab.')); }, 6000); this.ws = w;
    w.onopen = () => { clearTimeout(t); this.pt = setInterval(() => this.send({ t: 'ping', n: performance.now() }), 2500); ok(); }; w.onerror = () => { clearTimeout(t); no(new Error('Tidak bisa tersambung ke server.')); }; w.onclose = () => { clearInterval(this.pt); if (this.ws === w) { this.ws = null; const had = this.room; this.room = null; if (had) this.cb.lost?.(); } };
    w.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'room') { this.room = m; this.id = m.you; } if (m.t === 'pong') this.ping = Math.round(performance.now() - m.n); if (m.t === 'left' && this.room) this.room.host = m.host; this.cb[m.t]?.(m); }; }); }
  send(o) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(o)); }
  relay(d) { this.send({ t: 'r', d }); }
  get isHost() { return this.room?.host === this.id; }
  close() { const w = this.ws; this.ws = null; this.room = null; clearInterval(this.pt); w?.close(); }
}
const HOW = ['kanon', 'rudal', 'roket', 'bom', 'jurus', 'ranjau', 'artileri', 'menara'], EF = ['jam', 'slow'];
export class Sync {
  /** owner: Map(idPesawat -> idPemain) */
  constructor(net, world, owner) {
    this.n = net; this.w = world; this.o = owner; this.t = 0; this.tu = 0; world.prefix = net.id + '-'; const R = (d) => net.relay(d);
    world.on('missile', ({ m }) => m.local && !m.jurus && R({ k: 'm', i: m.id, o: m.owner, q: m.target, l: m.lv, s: m.side })).on('mend', ({ m, kind, local }) => local && R({ k: 'e', i: m.id, c: kind, p: [r2(m.x), r2(m.y), r2(m.z)] }))
      .on('flare', ({ p, local }) => local && R({ k: 'f', i: p.id })).on('netdmg', (d) => R({ k: 'd', i: d.to, v: r2(d.dmg), b: d.by, h: d.how, e: d.efek })).on('death', ({ p, by, how, bantu, local }) => local && R({ k: 'x', i: p.id, b: by?.id ?? null, h: how, a: bantu.map((q) => q.id), s: this.scores() }))
      .on('skill', (e) => e.local && R({ k: 'c', i: e.p.id, n: e.i, q: e.q, p: e.pt.map(r2), a: e.no, w: this.pack(e.p) })).on('unitmati', ({ u, by, local }) => local && R({ k: 'u', i: u.id, b: by?.id ?? null })).on('spawn', ({ p }) => p.local && R({ k: 'w', i: p.id, p: this.pack(p) })).on('pickup', ({ id, p, local }) => local && R({ k: 'p', u: id, i: p.id }));
  }
  scores() { return [...this.w.planes.values()].filter((p) => p.local).map((p) => [p.id, p.kills, p.deaths]); }
  pack(p) { return [p.id, r2(p.x), r2(p.y), r2(p.z), r3(p.yaw), r3(p.pitch), r2(p.roll), r2(p.speed), (p.boosting ? 1 : 0) | (p.input.fire && !p.hot ? 2 : 0) | (p.dead ? 4 : 0) | (p.shield > 0 ? 8 : 0) | (p.auto ? 16 : 0), Math.round(p.hp), p.lv, Math.round(p.st.per)]; }
  update(dt, time) { if ((this.t -= dt) > 0) return; this.t = 1 / 15; const s = []; for (const p of this.w.planes.values()) if (p.local) s.push(this.pack(p)); const d = { k: 's', s }; if (this.n.isHost) d.t = r2(time); if (s.length) this.n.relay(d); if (this.n.isHost && this.w.jalur && (this.tu -= 1 / 15) <= 0) { this.tu = 0.5; this.n.relay({ k: 'h', ...this.w.jalur.pack() }); } }
  apply(p, a) { const [, x, y, z, yaw, pitch, roll, speed, f, hp, lv, per] = a; if (!fin(x, y, z, yaw, pitch, roll, speed, hp) || p.local) return; p.net = { x, y, z, yaw, pitch, roll, speed: Math.min(95, Math.abs(speed)), age: 0 }; p.boosting = !!(f & 1); p.input.fire = !!(f & 2); p.shield = f & 8 ? 0.3 : 0; p.auto = f & 16 ? 1 : 0; if (!p.dead) p.hp = hp; if (lv > p.lv && lv <= 10) this.w.setLv(p, lv | 0); if (per >= 0) p.st.per = +per; if (p.dead && !(f & 4)) this.revive(p, a); }
  revive(p, a) { Object.assign(p, { x: a[1], y: a[2], z: a[3], yaw: a[4], pitch: a[5], roll: 0, speed: a[7], dead: false, hp: a[9], heat: 0, hot: false, gunCd: 0, locks: [], gt: null, st: Object.assign(p.st, { kebal: 0, jam: 0, slow: 0, amuk: null, hal: null, hover: null, sinar: null, kilat: null, per: 0 }), net: { x: a[1], y: a[2], z: a[3], yaw: a[4], pitch: a[5], roll: 0, speed: a[7], age: 0 } }); this.w.emit('spawn', { p }); }
  recv(from, d) {   // pesan hanya berlaku untuk pesawat milik pengirimnya
    const w = this.w, mine = (id) => this.o.get(id) === from, P = (id) => w.planes.get(id), tuan = from === this.n.room?.host;
    switch (d.k) {
      case 's': if (Array.isArray(d.s)) for (const a of d.s.slice(0, 12)) if (Array.isArray(a) && mine(a[0])) this.apply(P(a[0]), a); if (from === this.n.room?.host && Number.isFinite(d.t)) this.cb?.time(d.t); break;
      case 'w': if (mine(d.i) && Array.isArray(d.p) && fin(...d.p.slice(1))) this.revive(P(d.i), d.p); break;
      case 'm': if (mine(d.o) && w.get(d.q) && w.missiles.length < 60 && d.l >= 0 && d.l <= 4) w.addMissile({ id: String(d.i), owner: d.o, target: d.q, lv: d.l | 0, side: d.s < 0 ? -1 : 1, local: false }); break;
      case 'e': { const m = w.missiles.find((m) => m.id === d.i); if (m && mine(m.owner) && fin(...(d.p || [NaN]))) w.endMissile(d.i, d.c, ...d.p); break; }
      case 'f': if (mine(d.i)) { w.addFlares(P(d.i)); w.emit('flare', { p: P(d.i), local: false }); } break;
      case 'd': { const p = w.get(d.i), b = w.get(d.b), sah = b && (b.unit ? tuan : mine(d.b)); if (p?.local && sah && b.team !== p.team && d.v > 0) w.damage(p, Math.min(1500, d.v), d.b, HOW.includes(d.h) ? d.h : 'kanon', Array.isArray(d.e) && EF.includes(d.e[0]) && d.e[1] > 0 ? [d.e[0], Math.min(4, d.e[1])] : null); break; }
      case 'c': { const p = P(d.i); if (mine(d.i) && !p.local && !p.dead && d.n >= 0 && d.n <= 2 && Array.isArray(d.p) && d.p.length === 3 && fin(...d.p)) { if (Array.isArray(d.w)) this.apply(p, d.w); w.jalankan(p, d.n | 0, w.get(d.q) ? d.q : null, d.p, d.a | 0, false); } break; }
      case 'h': if (tuan) w.jalur?.apply(d); break;
      case 'u': { const u = w.units.get(d.i); if (tuan && u && !w.host) w.jalur.mati(u, d.b); break; }
      case 'x': if (mine(d.i) && !P(d.i).dead) { w.kill(P(d.i), d.b, d.h, Array.isArray(d.a) ? d.a.slice(0, 9) : []); } if (Array.isArray(d.s)) for (const s of d.s) if (mine(s[0])) P(s[0]).deaths = s[2] | 0; break;
      case 'p': if (mine(d.i)) w.take(d.u, P(d.i)); break;
      case 'q': if (tuan) this.cb?.end(d.s, d.m); break;
    }
  }
}
