// Semua data keseimbangan game: laut, peningkatan, aksesoris, mode. Kapal & senjata ada di kapal.js.
import { KAPAL, SENJATA, bisaPasang } from './kapal.js';
export { KAPAL, SENJATA, PERAN, ERA, COCOK, bisaPasang } from './kapal.js';
// Medan laut. musik = berkas di assets/musik
export const MAPS = {
  karang: { name: 'Karang Rempah', desc: 'Pulau tropis, benteng tua, laguna dangkal', musik: 'perang2', c: ['2fa8a0', 'e8d7a0', '3c7a45'] },
  dermaga: { name: 'Dermaga Hancur', desc: 'Senja di pelabuhan bekas perang, bangkai kapal terbakar', musik: 'perang1', c: ['c9794a', '4a3f3a', 'e8a765'] },
  beku: { name: 'Laut Beku', desc: 'Gunung es, pangkalan kutub yang ditinggalkan', musik: 'perang3', c: ['cfe3ee', '5f8298', '8a4a3a'] },
  badai: { name: 'Malam Badai', desc: 'Mercusuar, kuburan kapal, kabut dan kilat', musik: 'perang3', c: ['1b2c44', '3c5168', 'f0c070'] },
};
export const GUN = [null, { name: 'Laras standar', dmg: 1 }, { name: 'Laras tempa', dmg: 1.06, cost: 250 }, { name: 'Mesiu halus', dmg: 1.12, cost: 500 }, { name: 'Juru tembak ahli', dmg: 1.18, cost: 900 }, { name: 'Amunisi penembus', dmg: 1.25, cost: 1500 }];
// rudal pengunci baru ada setelah dipasang di galangan
export const MISSILE = [{ name: 'Belum terpasang', n: 0, reload: 99, lock: 9, range: 0, speed: 20, turn: 1, dmg: 0, multi: 1 },
  { name: 'Roket pengunci', n: 1, reload: 16, lock: 2, range: 44, speed: 24, turn: 1.9, dmg: 230, multi: 1, cost: 400 },
  { name: 'Rudal pencari panas', n: 2, reload: 14, lock: 1.7, range: 48, speed: 26, turn: 2.2, dmg: 250, multi: 1, cost: 800 },
  { name: 'Rudal radar', n: 2, reload: 12, lock: 1.4, range: 54, speed: 28, turn: 2.5, dmg: 285, multi: 1, cost: 1400 },
  { name: 'Rudal radar kembar', n: 4, reload: 11, lock: 1.2, range: 58, speed: 30, turn: 2.6, dmg: 250, multi: 2, cost: 2400 }];
export const FLARE = [{ name: 'Belum terpasang', n: 0, reload: 99, chance: 0 }, { name: 'Umpan suar', n: 1, reload: 18, chance: 0.75, cost: 300 }, { name: 'Umpan ganda', n: 2, reload: 15, chance: 0.88, cost: 700 }, { name: 'Umpan pintar', n: 3, reload: 12, chance: 0.97, cost: 1300 }];
export const ARMOR = [{ name: 'Lambung standar', hp: 1 }, { name: 'Lambung diperkuat', hp: 1.07, cost: 350 }, { name: 'Sabuk pelindung', hp: 1.14, cost: 800 }, { name: 'Lapis komposit', hp: 1.22, cost: 1500 }];
export const ENGINE = [{ name: 'Pendorong standar', k: 1 }, { name: 'Pendorong tahap 1', k: 1.04, cost: 350 }, { name: 'Pendorong tahap 2', k: 1.08, cost: 800 }, { name: 'Pendorong tahap 3', k: 1.12, cost: 1500 }];
export const UPGRADES = { gun: GUN, missile: MISSILE, flare: FLARE, armor: ARMOR, engine: ENGINE };
export const UP_LABEL = { gun: 'Meriam & amunisi', missile: 'Rudal pengunci', flare: 'Umpan', armor: 'Lambung', engine: 'Pendorong' };

// Aksesoris: berbayar, murni tampilan (tidak menambah kekuatan, supaya online tetap adil).
// c = [dasar, corak1, corak2, bawah], p = pola corak
export const LIVERY = {
  polos: { name: 'Warna asli', c: ['8f9aa3', '7d8891', '7d8891', 'a9b2b8'], p: 0, idr: 0 },
  duaabu: { name: 'Dua abu', c: ['7a868f', '5e6971', '5e6971', 'a4adb3'], p: 1, idr: 0 },
  rimba: { name: 'Rimba', c: ['6d7350', '3f4a33', '6b5638', '9aa29b'], p: 1, idr: 15000 },
  gurun: { name: 'Gurun', c: ['c3a67c', '9a7650', 'ddcaa4', 'c9cdc9'], p: 1, idr: 15000 },
  laut: { name: 'Laut biru', c: ['5b8bab', '2f5d80', '93b7c9', 'a9c0cc'], p: 2, idr: 19000 },
  serpih: { name: 'Serpih agresor', c: ['8ea6b4', '35495a', 'd8dfe2', 'b2bfc6'], p: 3, idr: 25000 },
  harimau: { name: 'Harimau', c: ['d9892b', '1b1a19', '1b1a19', 'e9d9b6'], p: 4, idr: 35000, metal: 0.1 },
  merahputih: { name: 'Merah putih', c: ['c22a2a', 'f0eeea', 'f0eeea', 'f0eeea'], p: 5, idr: 35000, gloss: 0.25 },
  malam: { name: 'Hitam malam', c: ['1d2024', '282c31', '14161a', '22252a'], p: 1, idr: 29000, gloss: 0.1 },
  digital: { name: 'Digital', c: ['8b9690', '4f5f5a', '2f3a3a', 'aab3ae'], p: 6, idr: 25000 },
  zebra: { name: 'Zebra kejut', c: ['f1efe8', '17191b', '17191b', 'd9d8d2'], p: 7, idr: 29000 },
  api: { name: 'Lidah api', c: ['17181b', 'e2491f', 'f5b32a', '222428'], p: 8, idr: 39000, gloss: 0.25 },
  batik: { name: 'Batik parang', c: ['5a3420', 'e4c48a', 'a8662f', '6b4129'], p: 9, idr: 39000 },
  karbon: { name: 'Serat karbon', c: ['1b1d20', '2f3337', '101214', '1b1d20'], p: 10, idr: 35000, gloss: 0.3 },
  balap: { name: 'Balap', c: ['f3f2ee', 'd4242a', '17191b', 'f3f2ee'], p: 11, idr: 35000, gloss: 0.3 },
  lebah: { name: 'Lebah', c: ['f2b81f', '1a1a1a', '1a1a1a', 'f2b81f'], p: 12, idr: 25000, gloss: 0.2 },
  galaksi: { name: 'Galaksi', c: ['1b1440', '6a2f8f', 'e8dcff', '241a52'], p: 13, idr: 45000, gloss: 0.28 },
  permen: { name: 'Permen', c: ['f08bb4', 'ffffff', 'ffffff', '9fd8e6'], p: 12, idr: 19000, gloss: 0.25 },
  elangmerah: { name: 'Merah skuadron', c: ['b3201f', '8f1717', 'c93a35', 'c9ced1'], p: 1, idr: 19000, gloss: 0.15 },
  emas: { name: 'Emas', c: ['e0ae45', 'cf9a30', 'f0c766', 'd6a23c'], p: 0, idr: 59000, metal: 1, gloss: 0.3 },
  salju: { name: 'Kabut salju', c: ['e4e9ec', 'b5c0c7', '8d9aa3', 'dfe5e8'], p: 1, idr: 15000 },
  puing: { name: 'Puing kota', c: ['80807c', '4b4c4b', 'a59d90', 'a3a29d'], p: 6, idr: 19000 },
  piksel: { name: 'Hutan piksel', c: ['5d6b3f', '2f3d27', '86794f', '98a08a'], p: 6, idr: 25000 },
  veteran: { name: 'Veteran 1944', c: ['596043', '474d36', '6b7150', '9fa8ac'], p: 1, idr: 19000 },
  laguna: { name: 'Laguna', c: ['2f8f96', '11555f', '7fd0c6', 'a5cfd0'], p: 2, idr: 19000 },
  serpihmerah: { name: 'Serpih merah', c: ['30353a', 'b3261e', '777f86', '4a4f54'], p: 3, idr: 29000 },
  macanputih: { name: 'Macan putih', c: ['e9e6dc', '22252a', '22252a', 'f3f1ea'], p: 4, idr: 35000, gloss: 0.15 },
  apibiru: { name: 'Lidah api biru', c: ['12151b', '1f63e0', '6fd6ff', '1d2127'], p: 8, idr: 39000, gloss: 0.25 },
  megamendung: { name: 'Batik biru', c: ['12295a', '8fc3e8', '3a6cb5', '1c3a73'], p: 9, idr: 39000 },
  karbonmerah: { name: 'Karbon merah', c: ['3a1114', '641b1f', '1c0809', '2a0d0f'], p: 10, idr: 39000, gloss: 0.3 },
  neon: { name: 'Neon malam', c: ['101318', '19e0c1', 'e0278f', '15181e'], p: 11, idr: 45000, gloss: 0.3 },
  nebula: { name: 'Nebula merah', c: ['2d0d1f', 'a3243d', 'ffd9b0', '3a1226'], p: 13, idr: 45000, gloss: 0.28 },
  tembaga: { name: 'Tembaga', c: ['b8714a', 'a5623e', 'cc8860', 'a9694a'], p: 0, idr: 49000, metal: 1, gloss: 0.28 },
  krom: { name: 'Krom', c: ['d5d9dc', 'c4c9cd', 'e3e6e8', 'c9ced1'], p: 0, idr: 49000, metal: 1, gloss: 0.32 },
};
/** warna layar kapal zaman layar dan dayung; di kapal modern jadi warna bangunan atas */
export const LAYAR = {
  asli: { name: 'Asli', idr: 0 }, hitam: { name: 'Bajak hitam', c: '1c1b1e', idr: 12000 }, merah: { name: 'Merah saga', c: 'a3221f', idr: 12000 }, gading: { name: 'Gading', c: 'eee3c6', idr: 9000 }, biru: { name: 'Biru samudra', c: '1f4f86', idr: 12000 }, zamrud: { name: 'Zamrud', c: '1d6b4f', idr: 12000 }, ungu: { name: 'Ungu raja', c: '55307f', idr: 15000 }, emas: { name: 'Kuning emas', c: 'd29a2c', idr: 15000 }, jingga: { name: 'Jingga', c: 'd2622a', idr: 9000 },
};
/** panji di tiang: motif buatan sendiri */
export const PANJI = {
  tim: { name: 'Panji regu', idr: 0 }, merahputih: { name: 'Merah putih', idr: 0 }, tengkorak: { name: 'Bajak laut', idr: 12000, note: 'tengkorak dan pedang silang' }, naga: { name: 'Naga laut', idr: 15000 }, jangkar: { name: 'Jangkar', idr: 9000 }, bintang: { name: 'Bintang utara', idr: 9000 }, gurita: { name: 'Gurita', idr: 15000 }, ombak: { name: 'Ombak', idr: 9000 }, api: { name: 'Lidah api', idr: 12000 }, matahari: { name: 'Matahari', idr: 12000, note: 'gaya panji Majapahit' },
};
/** hiasan haluan */
export const HALUAN = {
  tidak: { name: 'Polos', idr: 0 }, naga: { name: 'Kepala naga', idr: 25000, note: 'ukiran haluan gaya kapal utara' }, singa: { name: 'Singa emas', idr: 25000, note: 'gaya kapal garis abad 18' }, duyung: { name: 'Putri duyung', idr: 19000 }, tanduk: { name: 'Pelantak baja', idr: 15000 }, garuda: { name: 'Sayap garuda', idr: 29000 }, lentera: { name: 'Lentera haluan', idr: 12000 },
};
/** jejak buih di belakang kapal */
export const JEJAK = {
  buih: { name: 'Buih laut', idr: 0 }, biru: { name: 'Plankton biru', c: ['1fb6ff'], idr: 19000, note: 'seperti bioluminesensi malam' }, hijau: { name: 'Plankton hijau', c: ['3cff9a'], idr: 19000 }, emas: { name: 'Serbuk emas', c: ['ffc23a'], idr: 22000 }, merah: { name: 'Bara', c: ['ff4a24'], idr: 22000 }, ungu: { name: 'Kabut ungu', c: ['b45cff'], idr: 22000 }, merahputih: { name: 'Merah putih', c: ['ff3b3b', 'ffffff'], idr: 19000 }, pelangi: { name: 'Pelangi', c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], idr: 29000 },
};
export const DECAL = {
  tidak: { name: 'Tanpa gambar', idr: 0 }, hiu: { name: 'Mulut hiu', idr: 19000, note: 'seni haluan klasik' }, bintang: { name: 'Bintang', idr: 9000 }, petir: { name: 'Petir', idr: 9000 }, tengkorak: { name: 'Beruang nakhoda', idr: 12000 },
  mata: { name: 'Mata galak', idr: 12000 }, angka: { name: 'Nomor 07', idr: 6000 }, bebek: { name: 'Bebek karet', idr: 12000 }, mahkota: { name: 'Mahkota', idr: 9000 }, api: { name: 'Semburan api', idr: 15000 },
  bidik: { name: 'Lingkar sasaran', idr: 9000 }, garis: { name: 'Tanda kemenangan', idr: 12000, note: 'baris coretan ala awak veteran' }, sayap: { name: 'Lencana perwira', idr: 15000 }, sekop: { name: 'As sekop', idr: 12000 },
};
// Tembakan: warna & bentuk saja, kekuatan kanon tetap sama. k: 0 pelacak, 1 laser, 2 bola plasma, 3 bintang, 4 api; s: suara
// Tembakan: warna & bentuk saja, kekuatan meriam tetap sama. k: 0 biasa, 1 laser, 2 bola plasma, 3 bintang, 4 api
export const SHOT = {
  standar: { name: 'Peluru biasa', c: ['ffb060'], k: 0, idr: 0 }, pelacak: { name: 'Pelacak hijau', c: ['7dff5a'], k: 0, idr: 0, note: 'hadiah gratis dari galangan' }, emas: { name: 'Pelacak emas', c: ['ffd23a'], k: 0, idr: 12000 }, api: { name: 'Bola api', c: ['ff7a1f', 'ffb02a'], k: 4, idr: 29000 }, apibiru: { name: 'Api biru', c: ['3f9cff', '7fe0ff'], k: 4, idr: 32000 },
  laserhijau: { name: 'Laser hijau', c: ['2cff5a'], k: 1, idr: 19000 }, laserbiru: { name: 'Laser biru', c: ['2f8cff'], k: 1, idr: 19000 }, laserungu: { name: 'Laser ungu', c: ['b04cff'], k: 1, idr: 22000 }, laserputih: { name: 'Laser putih', c: ['f2f6ff'], k: 1, idr: 22000 }, laserpelangi: { name: 'Laser pelangi', c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], k: 1, idr: 39000 },
  plasma: { name: 'Bola plasma', c: ['35e6ff'], k: 2, idr: 29000 }, plasmahijau: { name: 'Plasma asam', c: ['a8ff2a'], k: 2, idr: 29000 }, plasmamerah: { name: 'Plasma merah', c: ['ff3b4e'], k: 2, idr: 29000 }, plasmaungu: { name: 'Plasma ungu', c: ['b45cff'], k: 2, idr: 29000 }, es: { name: 'Pecahan es', c: ['bfefff', '7fd4ff'], k: 0, idr: 22000 }, bintang: { name: 'Bintang jatuh', c: ['ffd23a', 'ff8ad0', '7fe0ff'], k: 3, idr: 29000 },
};
export const BOOM = {
  standar: { name: 'Ledakan biasa', idr: 0 }, kembangapi: { name: 'Kembang api', c: ['ff4a4a', 'ffd23a', '4affa0', '4aa8ff', 'e05cff'], idr: 25000 }, konfeti: { name: 'Konfeti', c: ['e8453c', 'f2b81f', '3fae62', '3f8fe0', 'e86fb0'], idr: 19000 },
  bintang: { name: 'Hujan bintang', c: ['ffd84a', 'fff0b0'], idr: 19000 }, hati: { name: 'Hati', c: ['ff4f86', 'ff9fc0'], idr: 19000 }, es: { name: 'Pecah es', c: ['bfefff', 'ffffff', '7fc8ff'], idr: 22000 }, plasma: { name: 'Gelombang plasma', c: ['35e6ff', '9a5cff'], idr: 29000 }, emas: { name: 'Hujan emas', c: ['ffd23a', 'ffb020', 'fff3c0'], idr: 29000 }, racun: { name: 'Ledakan asam', c: ['a8ff2a', '3cff7a'], idr: 22000 },
};
/** warna semburan mesin jet */
/** warna asap cerobong dan semburan mesin */
export const ASAP = {
  standar: { name: 'Asap biasa', idr: 0 }, putih: { name: 'Uap putih', c: 'f0f0ee', idr: 9000 }, hitam: { name: 'Batu bara', c: '161616', idr: 9000 }, merah: { name: 'Merah', c: 'd42a2a', idr: 12000 }, biru: { name: 'Biru', c: '3f8fe0', idr: 12000 }, hijau: { name: 'Hijau', c: '46c06a', idr: 12000 }, ungu: { name: 'Ungu', c: 'a05be0', idr: 12000 }, jingga: { name: 'Senja', c: 'f08a2c', idr: 12000 },
};
export const LAMPU = {
  tidak: { name: 'Tanpa lampu', idr: 0 }, navigasi: { name: 'Lampu navigasi', nav: 1, c: ['ff3020', '30ff60', 'ffffff'], idr: 9000, note: 'merah kiri, hijau kanan, putih buritan' }, lentera: { name: 'Lentera minyak', nav: 1, c: ['ffa040', 'ffa040', 'ffb860'], idr: 9000 }, strobo: { name: 'Strobo', nav: 2, c: ['ffffff', 'ffffff', 'ff4030'], idr: 12000 },
  neonbiru: { name: 'Garis neon biru', neon: 1, c: ['2aa0ff'], idr: 19000 }, neonungu: { name: 'Garis neon ungu', neon: 1, c: ['c04cff'], idr: 19000 }, neonhijau: { name: 'Garis neon hijau', neon: 1, c: ['3cff7a'], idr: 19000 }, neonmerah: { name: 'Garis neon merah', neon: 1, c: ['ff2f3b'], idr: 19000 }, neonemas: { name: 'Garis neon emas', neon: 1, c: ['ffb52a'], idr: 19000 }, neonpelangi: { name: 'Neon pelangi', neon: 2, c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], idr: 29000 },
  sorot: { name: 'Lampu sorot', beam: 1, c: ['fff1d0'], idr: 22000, note: 'menyapu laut di depan haluan' },
};
export const ACC = { livery: LIVERY, layar: LAYAR, panji: PANJI, haluan: HALUAN, shot: SHOT, boom: BOOM, jejak: JEJAK, asap: ASAP, lampu: LAMPU, decal: DECAL };
export const ACC_LABEL = { livery: 'Cat', layar: 'Layar', panji: 'Panji', haluan: 'Haluan', shot: 'Tembakan', boom: 'Ledakan', jejak: 'Jejak', asap: 'Asap', lampu: 'Lampu', decal: 'Gambar' };

// jalur: konvoi, benteng, dan pangkalan ikut bertempur
export const MODES = {
  perang: { name: 'Perang Jalur', desc: '5 lawan 5. Tiga jalur laut, kawal konvoi, robohkan benteng, hancurkan pangkalan musuh', bots: 9, teams: true, jalur: true, time: 600 },
  tim: { name: 'Adu Armada', desc: '4 lawan 4. Rebutan 20 kapal karam', bots: 7, teams: true, goal: 20, time: 360 },
  bebas: { name: 'Semua Lawan Semua', desc: 'Kamu lawan 7 kapal', bots: 7, teams: false, goal: 9, time: 330 },
  duel: { name: 'Duel', desc: 'Satu lawan satu', bots: 1, teams: false, goal: 4, time: 300 },
};
// err: melesetnya bidikan, react: detik sebelum menghindar, skill: rajin pakai jurus, dmg: luka dari bot
export const LEVELS = {
  mudah: { name: 'Mudah', err: 0.06, react: 1.4, flare: 0.3, msl: 0, fl: 0, gun: 1, dmg: 0.58, skill: 0.35, coin: 1 },
  sedang: { name: 'Sedang', err: 0.03, react: 0.8, flare: 0.65, msl: 1, fl: 1, gun: 2, dmg: 0.82, skill: 0.65, coin: 1.4 },
  jago: { name: 'Jago', err: 0.012, react: 0.35, flare: 0.92, msl: 2, fl: 2, gun: 3, dmg: 1, skill: 0.95, coin: 2 },
};
export const BOT_NAMES = ['Kapten Bubu', 'Laksamana Momo', 'Mualim Tito', 'Kelasi Gogo', 'Si Kepiting', 'Ombak Tiga', 'Juragan Jaring', 'Badai Timur', 'Sersan Kiko', 'Jangkar Satu', 'Bang Karang', 'Mbak Samudra'];

/** bersihkan profil dari pemain lain: hanya kunci yang dikenal */
export function cleanProfile(p) {
  const o = { kapal: Object.hasOwn(KAPAL, p?.kapal) ? p.kapal : 'penjaga', up: {}, acc: {} }; o.gun = Object.hasOwn(SENJATA, p?.gun) && bisaPasang(o.kapal, p.gun) ? p.gun : KAPAL[o.kapal].gun;
  for (const [k, u] of Object.entries(UPGRADES)) o.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(u.length - 1, p?.up?.[k] | 0));
  for (const [k, g] of Object.entries(ACC)) o.acc[k] = Object.hasOwn(g, p?.acc?.[k]) ? p.acc[k] : Object.keys(g)[0];
  return o;
}
