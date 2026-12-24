// Petunjuk langkah berikutnya: satu kalimat pendek dan satu panah di air, supaya pemain selalu tahu harus ke mana dan menembak siapa.
import { jrk } from '../sim/dunia.js';
export const LABEL = { torpedo: 'Torpedo', asap: 'Asap', amuk: 'Mengamuk', tabrak: 'Tabrak', perisai: 'Perisai', sebar: 'Sebar', halimun: 'Menghilang', pulih: 'Perbaiki', angin: 'Ngebut', kawan: 'Bantuan', kait: 'Kait', kejut: 'Kejut', sembur: 'Api', pusaran: 'Pusaran', sisi: 'Meriam sisi', artileri: 'Hujan peluru', rel: 'Tembus', tantang: 'Tantang', radar: 'Radar', selam: 'Menyelam', udara: 'Pesawat', selamat: 'Tolong', rudal: 'Rudal', ranjau: 'Ranjau' };
const dekat = (p, L, m = 1e9) => { let b = null; for (const q of L) { const d = jrk(p, q); if (d < m) { m = d; b = q; } } return b; };
/** { teks, ke: {x, z} | null, hijau } menurut keadaan pertandingan sekarang */
export function pandu(m) {
  const { w, p } = m, g = p.gt && w.get(p.gt), U = [...w.units.values()].filter((u) => !u.dead);
  if (p.hp < p.maxHp * 0.32) { const b = dekat(p, [...w.pickups.filter((k) => k.ready && k.kind === 'obat'), ...U.filter((u) => u.kind === 'markas' && u.team === p.team)]); if (b && !(b.kind === 'markas' && jrk(p, b) < 24)) return { teks: 'Lambung menipis. Mundur ikuti panah hijau', ke: b, hijau: true }; }
  if (g) {
    if (g.kind === 'menara' || g.kind === 'markas') { if (!w.armada.dikawal(g)) return { teks: 'Benteng masih kuat. Tunggu perahu biru datang dulu' }; }
    if (m.t - (m.tembakT ?? 0) > 2.5) return { teks: 'Musuh sudah dibidik. Tekan Tembak' }; if (w.larasKe(p, g.x, g.z) < 1) return { teks: 'Miringkan kapal, semua meriam ikut menembak' }; return {};
  }
  const lihat = (q) => w.terlihat(p, q), k = dekat(p, w.musuh(p).filter(lihat), 62) || dekat(p, U.filter((u) => u.team !== p.team && u.kind === 'perahu' && lihat(u)), 80) || dekat(p, U.filter((u) => u.team !== p.team && u.kind === 'menara' && !u.kebal)) || dekat(p, w.musuh(p).filter(lihat)) || { x: 0, z: 0 };
  return { teks: k.kind === 'menara' ? 'Ikuti panah merah ke benteng musuh' : 'Ikuti panah merah ke musuh', ke: k };
}
