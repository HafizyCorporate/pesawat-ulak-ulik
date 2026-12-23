// Server online: kamar berkode, relay antar pemain, sekaligus menyajikan game (folder dist).
//   npm run build && npm run server   ->  http://IP-KOMPUTER:8787
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url'; import { WebSocketServer } from 'ws'; import { randomInt } from 'node:crypto';
const DIST = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.woff2': 'font/woff2', '.woff': 'font/woff', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.webmanifest': 'application/manifest+json' };
const MAX = 10, MODES = ['perang', 'tim', 'bebas', 'duel'], LEVELS = ['mudah', 'sedang', 'jago'], MAPS = ['karang', 'dermaga', 'beku', 'badai'], ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
const str = (s, n) => String(s ?? '').replace(/[<>&"'\u0000-\u001f]/g, '').trim().slice(0, n);
function profile(p) { p = p && typeof p === 'object' ? p : {}; const up = {}, acc = {}; for (const [k, m] of Object.entries({ gun: 5, missile: 4, flare: 3, armor: 3, engine: 3 })) up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(m, p.up?.[k] | 0)); for (const k of ['livery', 'layar', 'panji', 'haluan', 'shot', 'boom', 'jejak', 'asap', 'lampu', 'decal']) acc[k] = str(p.acc?.[k], 16); return { kapal: str(p.kapal, 16), gun: str(p.gun, 16), up, acc }; }
export function createServer({ port = 8787, host = '0.0.0.0', rate = 160 } = {}) {
  const rooms = new Map();
  const web = http.createServer((q, r) => {
    if (q.url === '/sehat') return r.end('ok'); let u; try { u = decodeURIComponent(q.url.split('?')[0]); } catch { r.writeHead(400); return r.end(); }
    const f = path.join(DIST, u === '/' ? 'index.html' : u); if (f !== DIST && !f.startsWith(DIST + path.sep)) { r.writeHead(403); return r.end(); }
    fs.stat(f, (e, s) => { if (e || !s.isFile()) { r.writeHead(404); return r.end('Tidak ada. Jalankan "npm run build" dulu.'); } r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'content-length': s.size, 'cache-control': u.includes('/assets/index') ? 'max-age=31536000' : 'no-cache' }); fs.createReadStream(f).pipe(r); });
  });
  const wss = new WebSocketServer({ server: web, maxPayload: 8192 }); let uid = 1;
  const send = (w, o) => w.readyState === 1 && w.bufferedAmount < 262144 && w.send(JSON.stringify(o));
  const all = (R, o, x) => { const s = JSON.stringify(o); for (const c of R.c) if (c !== x && c.readyState === 1 && c.bufferedAmount < 262144) c.send(s); };
  const info = (R) => { for (const c of R.c) send(c, { t: 'room', code: R.code, host: R.host, you: c.id, mode: R.mode, level: R.level, map: R.map, bots: R.bots, play: R.play, players: R.c.map((p) => ({ id: p.id, name: p.name, prof: p.prof })) }); };
  const leave = (w) => { const R = w.room; if (!R) return; w.room = null; R.c = R.c.filter((c) => c !== w); if (!R.c.length) return rooms.delete(R.code); if (R.host === w.id) R.host = R.c[0].id; all(R, { t: 'left', id: w.id, host: R.host }); info(R); };
  wss.on('connection', (w) => {
    w.id = 'p' + uid++; w.alive = true; w.tok = 90; w.last = Date.now(); w.on('pong', () => (w.alive = true)); w.on('error', () => {}); w.on('close', () => leave(w));
    w.on('message', (b) => {
      const n = Date.now(); w.tok = Math.min(rate * 1.5, w.tok + (n - w.last) * rate / 1000); w.last = n; if (--w.tok < 0) return; let m; try { m = JSON.parse(b); } catch { return; } if (!m || typeof m !== 'object') return; const R = w.room;
      if (m.t === 'r') { if (R?.play && m.d && typeof m.d === 'object') all(R, { t: 'r', from: w.id, d: m.d }, w); return; }
      if (m.t === 'ping') return send(w, { t: 'pong', n: +m.n || 0 });
      if (m.t === 'create' || m.t === 'join') {
        leave(w); w.name = str(m.name, 14) || 'Kapten'; w.prof = profile(m.prof); let r;
        if (m.t === 'create') { let c; do c = Array.from({ length: 4 }, () => ABC[randomInt(ABC.length)]).join(''); while (rooms.has(c)); r = { code: c, host: w.id, c: [], mode: 'perang', level: 'sedang', map: 'karang', bots: true, play: false }; rooms.set(c, r); }
        else { r = rooms.get(str(m.code, 4).toUpperCase()); if (!r) return send(w, { t: 'err', m: 'Kode kamar tidak ditemukan.' }); if (r.play) return send(w, { t: 'err', m: 'Pertandingan sedang berjalan. Tunggu ronde berikutnya.' }); if (r.c.length >= MAX) return send(w, { t: 'err', m: 'Kamar sudah penuh.' }); }
        r.c.push(w); w.room = r; return info(r);
      }
      if (!R) return; if (m.t === 'leave') return leave(w); if (m.t === 'prof') { w.prof = profile(m.prof); return info(R); }
      if (R.host !== w.id) return;
      if (m.t === 'set') { if (MODES.includes(m.mode)) R.mode = m.mode; if (LEVELS.includes(m.level)) R.level = m.level; if (MAPS.includes(m.map)) R.map = m.map; if (typeof m.bots === 'boolean') R.bots = m.bots; info(R); }
      else if (m.t === 'start' && !R.play) { if (R.c.length < 2 && !R.bots) return send(w, { t: 'err', m: 'Butuh minimal 2 pemain, atau nyalakan bot.' }); R.play = true; all(R, { t: 'start', host: R.host, mode: R.mode, level: R.level, map: R.map, seed: String(Math.random()).slice(2, 10), bots: R.bots, players: R.c.map((p) => ({ id: p.id, name: p.name, prof: p.prof })) }); }
      else if (m.t === 'end' && R.play) { R.play = false; info(R); }
    });
  });
  const beat = setInterval(() => { for (const w of wss.clients) { if (!w.alive) { w.terminate(); continue; } w.alive = false; w.ping(); } }, 10000);
  return new Promise((ok) => web.listen(port, host, () => ok({ port: web.address().port, rooms, close: () => { clearInterval(beat); for (const w of wss.clients) w.terminate(); return new Promise((k) => web.close(k)); } })));
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const s = await createServer({ port: +process.env.PORT || 8787 }); console.log(`Server jalan di port ${s.port}. Buka dari HP di Wi-Fi yang sama:`); for (const l of Object.values(os.networkInterfaces()).flat()) if (l.family === 'IPv4' && !l.internal) console.log(`  http://${l.address}:${s.port}`);
}
