// Klien online + penghubung ke Dunia. Tiap pemain menghitung kapalnya sendiri; tuan rumah menghitung bot, konvoi, dan benteng.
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
const HOW = ['kanon', 'rudal', 'torpedo', 'jurus', 'ranjau', 'artileri', 'udara', 'tabrak', 'menara', 'duri'], EF = ['jam', 'slow', 'stun', 'api', 'bocor', 'tarik', 'tantang'];
export class Sync {
  /** owner: Map(idKapal -> idPemain) */
  constructor(net, world, owner) {
    this.n = net; this.w = world; this.o = owner; this.t = 0; this.tu = 0; world.prefix = net.id + '-'; const R = (d) => net.relay(d);
    world.on('salvo', ({ p, x, z, q, local }) => local && R({ k: 'g', i: p.id, p: [r2(x), r2(z)], q })).on('missile', ({ m }) => m.local && !m.jurus && R({ k: 'm', i: m.id, o: m.owner, q: m.target, l: m.lv, s: m.side })).on('mend', ({ m, kind, local }) => local && R({ k: 'e', i: m.id, c: kind, p: [r2(m.x), r2(m.z)] }))
      .on('flare', ({ p, local }) => local && R({ k: 'f', i: p.id })).on('netdmg', (d) => R({ k: 'd', i: d.to, v: r2(d.dmg), b: d.by, h: d.how, e: d.efek?.map((v) => (typeof v === 'number' ? r2(v) : v)) })).on('death', ({ p, by, how, bantu, local }) => local && R({ k: 'x', i: p.id, b: by?.id ?? null, h: how, a: bantu.map((q) => q.id), s: this.scores() }))
      .on('skill', (e) => e.local && R({ k: 'c', i: e.p.id, n: e.i, q: e.q, p: e.pt.map(r2), a: e.no, w: this.pack(e.p) })).on('unitmati', ({ u, by, local }) => local && R({ k: 'u', i: u.id, b: by?.id ?? null })).on('spawn', ({ p }) => p.local && R({ k: 'w', i: p.id, p: this.pack(p) })).on('pickup', ({ id, p, local }) => local && R({ k: 'p', u: id, i: p.id }));
  }
  scores() { return [...this.w.kapal.values()].filter((p) => p.local).map((p) => [p.id, p.kills, p.deaths]); }
  pack(p) { return [p.id, r2(p.x), r2(p.z), r3(p.yaw), r2(p.speed), (p.boosting ? 1 : 0) | (p.dead ? 4 : 0) | (p.shield > 0 ? 8 : 0), Math.round(p.hp), p.lv, Math.round(p.st.per), r3(p.ay)]; }
  update(dt, time) { if ((this.t -= dt) > 0) return; this.t = 1 / 12; const s = []; for (const p of this.w.kapal.values()) if (p.local) s.push(this.pack(p)); const d = { k: 's', s }; if (this.n.isHost) d.t = r2(time); if (s.length) this.n.relay(d); if (this.n.isHost && this.w.armada && (this.tu -= 1 / 12) <= 0) { this.tu = 0.5; this.n.relay({ k: 'h', ...this.w.armada.pack() }); } }
  apply(p, a) { const [, x, z, yaw, speed, f, hp, lv, per, ay] = a; if (!fin(x, z, yaw, speed, hp) || p.local) return; p.net = { x, z, yaw, speed: Math.min(40, Math.abs(speed)), age: 0 }; p.boosting = !!(f & 1); p.shield = f & 8 ? 0.3 : 0; if (Number.isFinite(ay)) p.ayT = ay; if (!p.dead) p.hp = hp; if (lv > p.lv && lv <= 10) this.w.setLv(p, lv | 0); if (per >= 0) p.st.per = +per; if (p.dead && !(f & 4)) this.revive(p, a); }
  revive(p, a) { this.w.lahir(p, { x: a[1], z: a[2], yaw: a[3] }); p.hp = a[6]; p.speed = a[4]; p.net = { x: a[1], z: a[2], yaw: a[3], speed: a[4], age: 0 }; }
  recv(from, d) {   // pesan hanya berlaku untuk kapal milik pengirimnya
    const w = this.w, mine = (id) => this.o.get(id) === from, P = (id) => w.kapal.get(id), tuan = from === this.n.room?.host;
    switch (d.k) {
      case 's': if (Array.isArray(d.s)) for (const a of d.s.slice(0, 12)) if (Array.isArray(a) && mine(a[0])) this.apply(P(a[0]), a); if (tuan && Number.isFinite(d.t)) this.cb?.time(d.t); break;
      case 'w': if (mine(d.i) && Array.isArray(d.p) && fin(...d.p.slice(1))) this.revive(P(d.i), d.p); break;
      case 'g': { const p = P(d.i); if (mine(d.i) && !p.local && !p.dead && Array.isArray(d.p) && fin(...d.p) && w.bullets.length < 400) w.salvo(p, d.p[0], d.p[1], w.get(d.q) ? d.q : null, false); break; }
      case 'm': if (mine(d.o) && w.get(d.q) && w.missiles.length < 60 && d.l >= 0 && d.l <= 4) w.addRudal({ id: String(d.i), owner: d.o, target: d.q, lv: d.l | 0, side: d.s < 0 ? -1 : 1, local: false }); break;
      case 'e': { const m = w.missiles.find((m) => m.id === d.i); if (m && mine(m.owner) && fin(...(d.p || [NaN]))) w.akhirRudal(d.i, d.c, ...d.p); break; }
      case 'f': if (mine(d.i)) { w.addUmpan(P(d.i)); w.emit('flare', { p: P(d.i), local: false }); } break;
      case 'd': { const p = w.get(d.i), b = w.get(d.b), sah = b && (b.unit ? tuan : mine(d.b)), e = d.e; if (p?.local && sah && b.team !== p.team && d.v > 0) w.luka(p, Math.min(2500, d.v), d.b, HOW.includes(d.h) ? d.h : 'kanon', Array.isArray(e) && EF.includes(e[0]) && e[1] > 0 ? [e[0], Math.min(8, e[1]), e[2], e[3]] : null); break; }
      case 'c': { const p = P(d.i); if (mine(d.i) && !p.local && !p.dead && d.n >= 0 && d.n <= 2 && Array.isArray(d.p) && d.p.length === 2 && fin(...d.p)) { if (Array.isArray(d.w)) this.apply(p, d.w); w.jalankan(p, d.n | 0, w.get(d.q) ? d.q : null, d.p, d.a | 0, false); } break; }
      case 'h': if (tuan) w.armada?.apply(d); break;
      case 'u': { const u = w.units.get(d.i); if (tuan && u && !w.host) w.armada.mati(u, d.b); break; }
      case 'x': if (mine(d.i) && !P(d.i).dead) w.karam(P(d.i), d.b, d.h, Array.isArray(d.a) ? d.a.slice(0, 9) : []); if (Array.isArray(d.s)) for (const s of d.s) if (mine(s[0])) P(s[0]).deaths = s[2] | 0; break;
      case 'p': if (mine(d.i)) w.ambil(d.u, P(d.i)); break;
      case 'q': if (tuan) this.cb?.end(d.s, d.m); break;
    }
  }
}
