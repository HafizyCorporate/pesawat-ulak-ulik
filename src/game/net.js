// Klien online + penghubung ke World. Tiap pemain menghitung pesawatnya sendiri; tuan rumah menghitung bot.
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
export class Sync {
  /** owner: Map(idPesawat -> idPemain) */
  constructor(net, world, owner) {
    this.n = net; this.w = world; this.o = owner; this.t = 0; world.prefix = net.id + '-'; const R = (d) => net.relay(d);
    world.on('missile', ({ m }) => m.local && R({ k: 'm', i: m.id, o: m.owner, q: m.target, l: m.lv, s: m.side })).on('mend', ({ m, kind, local }) => local && R({ k: 'e', i: m.id, c: kind, p: [r2(m.x), r2(m.y), r2(m.z)] }))
      .on('flare', ({ p, local }) => local && R({ k: 'f', i: p.id })).on('netdmg', (d) => R({ k: 'd', i: d.to, v: r2(d.dmg), b: d.by, h: d.how })).on('death', ({ p, by, how, local }) => local && R({ k: 'x', i: p.id, b: by?.id ?? null, h: how, s: this.scores() })).on('spawn', ({ p }) => p.local && R({ k: 'w', i: p.id, p: this.pack(p) })).on('pickup', ({ id, p, local }) => local && R({ k: 'p', u: id, i: p.id }));
  }
  scores() { return [...this.w.planes.values()].filter((p) => p.local).map((p) => [p.id, p.kills, p.deaths]); }
  pack(p) { return [p.id, r2(p.x), r2(p.y), r2(p.z), r3(p.yaw), r3(p.pitch), r2(p.roll), r2(p.speed), (p.boosting ? 1 : 0) | (p.input.fire && !p.hot ? 2 : 0) | (p.dead ? 4 : 0) | (p.shield > 0 ? 8 : 0) | (p.auto ? 16 : 0), Math.round(p.hp)]; }
  update(dt, time) { if ((this.t -= dt) > 0) return; this.t = 1 / 15; const s = []; for (const p of this.w.planes.values()) if (p.local) s.push(this.pack(p)); const d = { k: 's', s }; if (this.n.isHost) d.t = r2(time); if (s.length) this.n.relay(d); }
  apply(p, a) { const [, x, y, z, yaw, pitch, roll, speed, f, hp] = a; if (!fin(x, y, z, yaw, pitch, roll, speed, hp) || p.local) return; p.net = { x, y, z, yaw, pitch, roll, speed: Math.min(40, Math.abs(speed)), age: 0 }; p.boosting = !!(f & 1); p.input.fire = !!(f & 2); p.shield = f & 8 ? 0.3 : 0; p.auto = f & 16 ? 1 : 0; if (!p.dead) p.hp = hp; if (p.dead && !(f & 4)) this.revive(p, a); }
  revive(p, a) { Object.assign(p, { x: a[1], y: a[2], z: a[3], yaw: a[4], pitch: a[5], roll: 0, speed: a[7], dead: false, hp: a[9], heat: 0, hot: false, gunCd: 0, locks: [], net: { x: a[1], y: a[2], z: a[3], yaw: a[4], pitch: a[5], roll: 0, speed: a[7], age: 0 } }); this.w.emit('spawn', { p }); }
  recv(from, d) {   // pesan hanya berlaku untuk pesawat milik pengirimnya
    const w = this.w, mine = (id) => this.o.get(id) === from, P = (id) => w.planes.get(id);
    switch (d.k) {
      case 's': if (Array.isArray(d.s)) for (const a of d.s.slice(0, 12)) if (Array.isArray(a) && mine(a[0])) this.apply(P(a[0]), a); if (from === this.n.room?.host && Number.isFinite(d.t)) this.cb?.time(d.t); break;
      case 'w': if (mine(d.i) && Array.isArray(d.p) && fin(...d.p.slice(1))) this.revive(P(d.i), d.p); break;
      case 'm': if (mine(d.o) && P(d.q) && w.missiles.length < 40 && d.l >= 1 && d.l <= 4) w.addMissile({ id: String(d.i), owner: d.o, target: d.q, lv: d.l | 0, side: d.s < 0 ? -1 : 1, local: false }); break;
      case 'e': { const m = w.missiles.find((m) => m.id === d.i); if (m && mine(m.owner) && fin(...(d.p || [NaN]))) w.endMissile(d.i, d.c, ...d.p); break; }
      case 'f': if (mine(d.i)) { w.addFlares(P(d.i)); w.emit('flare', { p: P(d.i), local: false }); } break;
      case 'd': { const p = P(d.i), b = P(d.b); if (p?.local && b && mine(d.b) && d.v > 0) { w.damage(p, Math.min(80, d.v), d.b, d.h === 'rudal' ? 'rudal' : 'kanon'); } break; }
      case 'x': if (mine(d.i) && !P(d.i).dead) { w.kill(P(d.i), d.b, d.h); } if (Array.isArray(d.s)) for (const s of d.s) if (mine(s[0])) P(s[0]).deaths = s[2] | 0; break;
      case 'p': if (mine(d.i)) w.take(d.u, null); break;
      case 'q': if (from === this.n.room?.host) this.cb?.end(d.s); break;
    }
  }
}
