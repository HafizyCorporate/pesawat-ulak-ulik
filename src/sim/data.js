// Semua data keseimbangan game: arena, peningkatan, aksesoris, mode. Pesawat & senjata ada di heroes.js.
import { JETS, WEAPON } from './heroes.js';
export { JETS, WEAPON, PERAN, ERA } from './heroes.js';
// Medan perang. musik = berkas di assets/musik
export const MAPS = {
  kota: { name: 'Kota Hancur', desc: 'Senja berasap, apartemen jebol, jembatan putus', musik: 'perang1', c: ['c9794a', '4a3f3a', 'e8a765'] },
  salju: { name: 'Garis Beku', desc: 'Pabrik bersalju, cerobong, hutan pinus, rel kereta', musik: 'perang3', c: ['cfd8e0', '6b7884', '8a4a3a'] },
  gurun: { name: 'Badai Gurun', desc: 'Kota lumpur, lengkung batu, kilang terbakar', musik: 'perang2', c: ['e0b070', '9a6238', 'f0d8a8'] },
  pelabuhan: { name: 'Pelabuhan Malam', desc: 'Ngarai kontainer, derek raksasa, kapal patah', musik: 'perang3', c: ['24405e', '8e3a2e', 'f0c070'] },
};
export const GUN = [null, { name: 'Laras standar', dmg: 1 }, { name: 'Laras krom', dmg: 1.06, cost: 250 }, { name: 'Amunisi penembus', dmg: 1.12, cost: 500 }, { name: 'Pendingin cair', dmg: 1.18, cost: 900 }, { name: 'Amunisi wolfram', dmg: 1.25, cost: 1500 }];
export const MISSILE = [{ name: 'Rudal latihan', n: 1, reload: 13, lock: 1.5, range: 52, cone: 0.42, speed: 44, turn: 2.0, dmg: 150, multi: 1 },
  { name: 'Rudal inframerah', kind: 'ir', n: 2, reload: 10, lock: 1.3, range: 58, cone: 0.44, speed: 47, turn: 2.3, dmg: 175, multi: 1, cost: 400 },
  { name: 'Rudal inframerah II', kind: 'ir', n: 3, reload: 9, lock: 1.1, range: 64, cone: 0.48, speed: 50, turn: 2.5, dmg: 190, multi: 1, cost: 800 },
  { name: 'Rudal radar', kind: 'radar', n: 3, reload: 8, lock: 0.9, range: 74, cone: 0.52, speed: 54, turn: 2.7, dmg: 210, multi: 1, cost: 1400 },
  { name: 'Rudal radar multi-kunci', kind: 'radar', n: 4, reload: 7, lock: 0.8, range: 80, cone: 0.58, speed: 56, turn: 2.8, dmg: 210, multi: 2, cost: 2400 }];
export const FLARE = [{ name: 'Suar darurat', n: 1, reload: 16, chance: 0.6 },
  { name: 'Suar', n: 2, reload: 12, chance: 0.75, cost: 300 }, { name: 'Suar ganda', n: 3, reload: 10, chance: 0.88, cost: 700 }, { name: 'Suar + chaff', n: 4, reload: 8, chance: 0.97, cost: 1300 }];
export const ARMOR = [{ name: 'Bodi standar', hp: 1 }, { name: 'Bodi diperkuat', hp: 1.07, cost: 350 }, { name: 'Pelat titanium', hp: 1.14, cost: 800 }, { name: 'Komposit penuh', hp: 1.22, cost: 1500 }];
export const ENGINE = [{ name: 'Mesin standar', k: 1 }, { name: 'Mesin tahap 1', k: 1.03, cost: 350 }, { name: 'Mesin tahap 2', k: 1.06, cost: 800 }, { name: 'Mesin tahap 3', k: 1.09, cost: 1500 }];
export const UPGRADES = { gun: GUN, missile: MISSILE, flare: FLARE, armor: ARMOR, engine: ENGINE };
export const UP_LABEL = { gun: 'Laras & amunisi', missile: 'Rudal pengunci', flare: 'Suar', armor: 'Bodi', engine: 'Mesin' };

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
export const CANOPY = {
  bening: { name: 'Bening', c: 'dfe9ee', idr: 0 }, emas: { name: 'Lapis emas', c: 'd9a03a', idr: 12000, note: 'seperti lapisan ITO pada F-16' }, asap: { name: 'Gelap asap', c: '3a4046', idr: 9000 }, biru: { name: 'Biru', c: '4d8fc4', idr: 9000 }, merah: { name: 'Merah', c: 'c23a3a', idr: 9000 }, hijau: { name: 'Hijau zamrud', c: '2f9f74', idr: 9000 }, ungu: { name: 'Cermin ungu', c: '7a4fd0', idr: 15000 }, api: { name: 'Cermin api', c: 'e8642a', idr: 15000 }, perak: { name: 'Cermin perak', c: 'b9c4cc', idr: 15000 },
};
export const STORES = {
  kosong: { name: 'Tanpa pod', idr: 0 },
  tank: { name: 'Tangki bahan bakar', idr: 12000, note: 'drop tank di bawah sayap dan perut' },
  pod: { name: 'Pod pembidik', idr: 15000, note: 'gaya Sniper / LITENING' },
  ecm: { name: 'Pod pengacau (ECM)', idr: 15000, note: 'gaya AN/ALQ-131' },
  cft: { name: 'Tangki konformal', idr: 25000, note: 'menempel di punggung badan' },
  roket: { name: 'Tabung roket', idr: 15000, note: 'gaya LAU-61, tujuh lubang' },
  bom: { name: 'Bom gantung', idr: 12000, note: 'gaya Mk 82, hanya hiasan' },
  kanon: { name: 'Kanon tempel', idr: 19000, note: 'gaya gun pod tiga laras' },
  sorot: { name: 'Lampu sorot', idr: 9000, note: 'dua lampu menyala di bawah sayap' },
};
export const TRAIL = {
  tidak: { name: 'Tanpa asap', idr: 0 }, putih: { name: 'Asap putih', c: ['f4f4f2', 'f4f4f2'], idr: 9000 }, merahputih: { name: 'Asap merah putih', c: ['d42a2a', 'f6f6f4'], idr: 15000 }, biru: { name: 'Asap biru', c: ['3f8fe0', '3f8fe0'], idr: 12000 }, pelangi: { name: 'Asap pelangi', c: ['e23b3b', '3f8fe0'], rainbow: true, idr: 25000 },
  hijau: { name: 'Asap hijau', c: ['46c06a', '46c06a'], idr: 12000 }, ungu: { name: 'Asap ungu', c: ['a05be0', 'a05be0'], idr: 12000 }, api: { name: 'Jejak api', c: ['ff8a2a', 'ff8a2a'], fr: 3, idr: 22000 }, bintang: { name: 'Taburan bintang', c: ['ffd84a', 'fff3c0'], fr: 4, idr: 25000 }, hati: { name: 'Taburan hati', c: ['ff5f8f', 'ff9fc0'], fr: 5, idr: 25000 },
  merah: { name: 'Asap merah', c: ['d42a2a', 'd42a2a'], idr: 12000 }, jingga: { name: 'Asap senja', c: ['f08a2c', 'f2c14a'], idr: 12000 }, hitam: { name: 'Asap hitam', c: ['1c1d1f', '1c1d1f'], idr: 9000 }, plasma: { name: 'Percik plasma', c: ['35e6ff', '9a5cff'], fr: 4, idr: 25000 },
};
export const DECAL = {
  tidak: { name: 'Tanpa gambar', idr: 0 }, hiu: { name: 'Mulut hiu', idr: 19000, note: 'seni hidung klasik' }, bintang: { name: 'Bintang', idr: 9000 }, petir: { name: 'Petir', idr: 9000 }, tengkorak: { name: 'Beruang pilot', idr: 12000 },
  mata: { name: 'Mata galak', idr: 12000 }, angka: { name: 'Nomor 07', idr: 6000 }, bebek: { name: 'Bebek karet', idr: 12000 }, mahkota: { name: 'Mahkota', idr: 9000 }, api: { name: 'Semburan api', idr: 15000 },
  bidik: { name: 'Lingkar sasaran', idr: 9000 }, garis: { name: 'Tanda kemenangan', idr: 12000, note: 'baris coretan ala pilot veteran' }, sayap: { name: 'Lencana sayap', idr: 15000 }, sekop: { name: 'As sekop', idr: 12000 },
};
// Tembakan: warna & bentuk saja, kekuatan kanon tetap sama. k: 0 pelacak, 1 laser, 2 bola plasma, 3 bintang, 4 api; s: suara
export const SHOT = {
  standar: { name: 'Peluru pelacak', c: ['ffb060'], k: 0, s: 'gun', idr: 0 },
  lasermerah: { name: 'Laser merah', c: ['ff2a1f'], k: 1, s: 'laser', idr: 0, note: 'hadiah gratis dari bengkel' },
  laserhijau: { name: 'Laser hijau', c: ['2cff5a'], k: 1, s: 'laser', idr: 19000 },
  laserbiru: { name: 'Laser biru', c: ['2f8cff'], k: 1, s: 'laser', idr: 19000 },
  laserungu: { name: 'Laser ungu', c: ['b04cff'], k: 1, s: 'laser2', idr: 22000 },
  laserpelangi: { name: 'Laser pelangi', c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], k: 1, s: 'laser2', idr: 39000 },
  plasma: { name: 'Bola plasma', c: ['35e6ff'], k: 2, s: 'plasma', idr: 29000 },
  plasmahijau: { name: 'Plasma asam', c: ['a8ff2a'], k: 2, s: 'plasma', idr: 29000 },
  api: { name: 'Semburan api', c: ['ff7a1f', 'ffb02a'], k: 4, s: 'api', idr: 29000 },
  es: { name: 'Pecahan es', c: ['bfefff', '7fd4ff'], k: 0, s: 'es', idr: 22000 },
  emas: { name: 'Pelacak emas', c: ['ffd23a'], k: 0, s: 'gun', idr: 12000 },
  hijau: { name: 'Pelacak hijau', c: ['7dff5a'], k: 0, s: 'gun', idr: 12000 },
  laserputih: { name: 'Laser putih', c: ['f2f6ff'], k: 1, s: 'laser', idr: 22000 },
  plasmamerah: { name: 'Plasma merah', c: ['ff3b4e'], k: 2, s: 'plasma', idr: 29000 },
  plasmaungu: { name: 'Plasma ungu', c: ['b45cff'], k: 2, s: 'plasma', idr: 29000 },
  apibiru: { name: 'Api biru', c: ['3f9cff', '7fe0ff'], k: 4, s: 'api', idr: 32000 },
  bintang: { name: 'Bintang jatuh', c: ['ffd23a', 'ff8ad0', '7fe0ff'], k: 3, s: 'plasma', idr: 29000 },
};
export const BOOM = {
  standar: { name: 'Ledakan biasa', idr: 0 }, kembangapi: { name: 'Kembang api', c: ['ff4a4a', 'ffd23a', '4affa0', '4aa8ff', 'e05cff'], idr: 25000 }, konfeti: { name: 'Konfeti', c: ['e8453c', 'f2b81f', '3fae62', '3f8fe0', 'e86fb0'], idr: 19000 },
  bintang: { name: 'Hujan bintang', c: ['ffd84a', 'fff0b0'], idr: 19000 }, hati: { name: 'Hati', c: ['ff4f86', 'ff9fc0'], idr: 19000 }, es: { name: 'Pecah es', c: ['bfefff', 'ffffff', '7fc8ff'], idr: 22000 }, plasma: { name: 'Gelombang plasma', c: ['35e6ff', '9a5cff'], idr: 29000 }, emas: { name: 'Hujan emas', c: ['ffd23a', 'ffb020', 'fff3c0'], idr: 29000 }, racun: { name: 'Ledakan asam', c: ['a8ff2a', '3cff7a'], idr: 22000 },
};
/** warna semburan mesin jet */
export const TURBO = {
  standar: { name: 'Api standar', idr: 0 }, biru: { name: 'Api biru', c: ['2a7dff', '9fd8ff'], idr: 15000 }, ungu: { name: 'Api ungu', c: ['7a2cff', 'e08aff'], idr: 15000 }, hijau: { name: 'Api hijau', c: ['1fd06a', 'c8ff6a'], idr: 15000 }, merahmuda: { name: 'Api merah muda', c: ['ff2f86', 'ffb0d0'], idr: 15000 }, emas: { name: 'Api emas', c: ['ff9d1f', 'ffe28a'], idr: 19000 }, putih: { name: 'Api putih', c: ['cfe2ff', 'ffffff'], idr: 19000 },
};
export const LAMPU = {
  tidak: { name: 'Tanpa lampu', idr: 0 }, navigasi: { name: 'Lampu navigasi', nav: 1, c: ['ff3020', '30ff60', 'ffffff'], idr: 9000, note: 'merah kiri, hijau kanan, putih ekor' }, strobo: { name: 'Strobo', nav: 2, c: ['ffffff', 'ffffff', 'ff4030'], idr: 12000 },
  neonbiru: { name: 'Neon biru', neon: 1, c: ['2aa0ff'], idr: 19000 }, neonungu: { name: 'Neon ungu', neon: 1, c: ['c04cff'], idr: 19000 }, neonhijau: { name: 'Neon hijau', neon: 1, c: ['3cff7a'], idr: 19000 }, neonpelangi: { name: 'Neon pelangi', neon: 2, c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], idr: 29000 },
  neonmerah: { name: 'Neon merah', neon: 1, c: ['ff2f3b'], idr: 19000 }, neonemas: { name: 'Neon emas', neon: 1, c: ['ffb52a'], idr: 19000 }, bidikbiru: { name: 'Laser bidik biru', beam: 1, c: ['2f8cff'], idr: 22000 },
  bidik: { name: 'Laser bidik', beam: 1, c: ['ff2a1f'], idr: 22000, note: 'garis laser dari hidung pesawat' }, bidikhijau: { name: 'Laser bidik hijau', beam: 1, c: ['2cff5a'], idr: 22000 },
};
export const ACC = { livery: LIVERY, canopy: CANOPY, stores: STORES, trail: TRAIL, decal: DECAL, shot: SHOT, boom: BOOM, lampu: LAMPU, turbo: TURBO };
export const ACC_LABEL = { livery: 'Cat', shot: 'Tembakan', boom: 'Ledakan', turbo: 'Api mesin', lampu: 'Lampu', canopy: 'Kanopi', stores: 'Pod', trail: 'Asap', decal: 'Gambar' };

// jalur: tank, menara, dan markas ikut bertempur
export const MODES = {
  perang: { name: 'Perang Jalur', desc: '5 lawan 5. Tiga jalur, tank, menara, hancurkan markas musuh', bots: 9, teams: true, jalur: true, time: 480 },
  tim: { name: 'Adu Regu', desc: '4 lawan 4. Rebutan 25 jatuhan', bots: 7, teams: true, goal: 25, time: 300 },
  bebas: { name: 'Bebas Tempur', desc: 'Kamu lawan 7 pesawat', bots: 7, teams: false, goal: 12, time: 270 },
  duel: { name: 'Duel', desc: 'Satu lawan satu', bots: 1, teams: false, goal: 5, time: 210 },
};
// turn: kelincahan bot, burst: rajin menembak, dmg: luka dari bot, skill: rajin pakai jurus
export const LEVELS = {
  mudah: { name: 'Mudah', err: 0.075, turn: 0.72, burst: 0.4, react: 1.1, flare: 0.35, msl: 0, fl: 0, gun: 1, dmg: 0.6, skill: 0.35, coin: 1 },
  sedang: { name: 'Sedang', err: 0.042, turn: 0.88, burst: 0.62, react: 0.6, flare: 0.65, msl: 1, fl: 1, gun: 2, dmg: 0.82, skill: 0.65, coin: 1.4 },
  jago: { name: 'Jago', err: 0.02, turn: 1, burst: 0.85, react: 0.3, flare: 0.92, msl: 2, fl: 2, gun: 3, dmg: 1, skill: 0.95, coin: 2 },
};
export const BOT_NAMES = ['Kapten Bubu', 'Letnan Momo', 'Mayor Tito', 'Kopral Gogo', 'Si Kumbang', 'Komet', 'Tornado', 'Badai', 'Sersan Kiko', 'Bravo Satu', 'Rambo', 'Mbak Jet'];

/** bersihkan profil dari pemain lain: hanya kunci yang dikenal */
export function cleanProfile(p) {
  const o = { jet: Object.hasOwn(JETS, p?.jet) ? p.jet : 'elang', up: {}, acc: {} }; o.gun = Object.hasOwn(WEAPON, p?.gun) ? p.gun : JETS[o.jet].gun;
  for (const [k, u] of Object.entries(UPGRADES)) o.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(u.length - 1, p?.up?.[k] | 0));
  for (const [k, g] of Object.entries(ACC)) o.acc[k] = Object.hasOwn(g, p?.acc?.[k]) ? p.acc[k] : Object.keys(g)[0];
  return o;
}
