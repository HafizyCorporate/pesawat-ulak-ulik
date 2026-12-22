// Semua data keseimbangan game: pesawat, senjata, aksesoris, mode.
export const JETS = {
  elang: { name: 'Elang', ref: 'gaya F-16', desc: 'Mesin tunggal, kecil dan lincah. Cocok untuk pemula.', speed: 12.5, boost: 19, turn: 1.95, hp: 100, price: 0, stat: [6, 8, 6] },
  garuda: { name: 'Garuda', ref: 'gaya Rafale', desc: 'Sayap delta dengan canard, paling cepat berbelok.', speed: 12.2, boost: 18.6, turn: 2.18, hp: 95, price: 900, stat: [6, 10, 5] },
  rajawali: { name: 'Rajawali', ref: 'gaya Su-35', desc: 'Badan besar, dua mesin, tahan banyak tembakan.', speed: 13, boost: 20, turn: 1.82, hp: 130, price: 1400, stat: [8, 7, 9] },
  siluman: { name: 'Siluman', ref: 'gaya F-22', desc: 'Lebih sulit dikunci rudal lawan (waktu kunci +40%).', speed: 13.6, boost: 21.5, turn: 1.98, hp: 105, stealth: 1.4, price: 2200, stat: [10, 8, 6] },
  capung: { name: 'Capung', ref: 'gaya biplane Perang Dunia I', kind: 'prop', desc: 'Sayap dua tingkat, pelan tapi paling gesit di ruang sempit.', speed: 9.8, boost: 14.6, turn: 2.6, hp: 85, price: 0, stat: [3, 10, 4] },
  cocor: { name: 'Cocor Merah', ref: 'gaya P-51 Mustang', kind: 'prop', desc: 'Legenda baling-baling: kencang, gesit, enam laras di sayap.', speed: 11.6, boost: 17.4, turn: 2.28, hp: 95, price: 500, stat: [5, 9, 5] },
  tukan: { name: 'Tukan', ref: 'gaya Super Tucano', kind: 'prop', desc: 'Turboprop dua kursi, seimbang di semua hal.', speed: 11.4, boost: 17.0, turn: 2.16, hp: 110, price: 700, stat: [5, 8, 7] },
  kilat: { name: 'Kilat Kembar', ref: 'gaya P-38 Lightning', kind: 'prop', desc: 'Dua mesin, dua ekor. Meriamnya lurus di hidung.', speed: 12.1, boost: 18.2, turn: 1.98, hp: 115, price: 1000, stat: [6, 7, 7] },
  belalang: { name: 'Belalang', ref: 'gaya helikopter Apache', kind: 'heli', desc: 'Helikopter tempur. Lambat, tapi berputar nyaris di tempat.', speed: 9.6, boost: 14.4, turn: 2.45, hp: 125, price: 1300, stat: [3, 9, 8] },
  badak: { name: 'Badak', ref: 'gaya A-10 Thunderbolt', kind: 'serang', desc: 'Berat dan tebal. Kanon hidungnya 15% lebih sakit.', speed: 11.0, boost: 16.0, turn: 1.8, hp: 160, gunK: 1.15, price: 1600, stat: [4, 6, 10] },
};
// Arena: semua benda di dalamnya bisa ditabrak. musik = berkas di assets/musik
export const MAPS = {
  kamar: { name: 'Kamar anak', desc: 'Sore hangat di antara mainan dan istana balok', musik: 'perang1', c: ['e7b27a', '8fb7c9', 'c98a5b'] },
  mandi: { name: 'Kamar mandi', desc: 'Bathtub berbusa, bebek karet, ubin mengilap', musik: 'perang2', c: ['5fa3a6', 'f1eee6', '3b4046'] },
  dapur: { name: 'Dapur', desc: 'Matahari terbenam, panci gantung, rak bumbu', musik: 'perang1', c: ['b8502e', '8fa889', 'f0dcb8'] },
  keluarga: { name: 'Ruang keluarga', desc: 'Malam hari: perapian menyala, kota di jendela', musik: 'perang3', c: ['2f4858', '9a5a34', 'e08a3c'] },
  garasi: { name: 'Garasi', desc: 'Mobil tua, meja kerja, pintu terbuka separuh', musik: 'perang2', c: ['8a4a3a', '2f7f86', '9aa0a5'] },
};
export const GUN = [null,
  { name: 'Kanon 20 mm', dmg: 5, rate: 11, cool: 0.42 }, { name: 'Kanon 20 mm Mk2', dmg: 6, rate: 12, cool: 0.48, cost: 250 },
  { name: 'Kanon 25 mm', dmg: 7, rate: 12.5, cool: 0.54, cost: 500 }, { name: 'Kanon 27 mm', dmg: 8, rate: 13.5, cool: 0.6, cost: 900 }, { name: 'Kanon 30 mm', dmg: 9.5, rate: 14.5, cool: 0.66, cost: 1500 }];
export const MISSILE = [{ name: 'Belum punya rudal', n: 0 },
  { name: 'Rudal inframerah', kind: 'ir', n: 2, reload: 9, lock: 1.6, range: 34, cone: 0.36, speed: 25, turn: 2.5, dmg: 50, multi: 1, cost: 400 },
  { name: 'Rudal inframerah II', kind: 'ir', n: 3, reload: 8, lock: 1.25, range: 40, cone: 0.42, speed: 27, turn: 2.8, dmg: 55, multi: 1, cost: 800 },
  { name: 'Rudal radar', kind: 'radar', n: 4, reload: 7, lock: 1.0, range: 50, cone: 0.48, speed: 30, turn: 3.0, dmg: 62, multi: 1, cost: 1400 },
  { name: 'Rudal radar multi-kunci', kind: 'radar', n: 6, reload: 5.5, lock: 0.9, range: 55, cone: 0.55, speed: 31, turn: 3.1, dmg: 62, multi: 2, cost: 2400 }];
export const FLARE = [{ name: 'Belum punya flare', n: 0 },
  { name: 'Flare', n: 2, reload: 11, chance: 0.75, cost: 300 }, { name: 'Flare ganda', n: 3, reload: 9, chance: 0.88, cost: 700 }, { name: 'Flare + chaff', n: 5, reload: 7, chance: 0.97, cost: 1300 }];
export const ARMOR = [{ name: 'Bodi standar', hp: 1 }, { name: 'Bodi diperkuat', hp: 1.15, cost: 350 }, { name: 'Pelat titanium', hp: 1.3, cost: 800 }, { name: 'Komposit penuh', hp: 1.45, cost: 1500 }];
export const ENGINE = [{ name: 'Mesin standar', k: 1 }, { name: 'Mesin tahap 1', k: 1.05, cost: 350 }, { name: 'Mesin tahap 2', k: 1.1, cost: 800 }, { name: 'Mesin tahap 3', k: 1.15, cost: 1500 }];
export const UPGRADES = { gun: GUN, missile: MISSILE, flare: FLARE, armor: ARMOR, engine: ENGINE };
export const UP_LABEL = { gun: 'Kanon', missile: 'Rudal pengunci', flare: 'Flare', armor: 'Bodi', engine: 'Mesin' };

// Aksesoris: berbayar, murni tampilan (tidak menambah kekuatan, supaya online tetap adil).
// c = [dasar, corak1, corak2, bawah], p = pola corak
export const LIVERY = {
  polos: { name: 'Abu standar', c: ['8f9aa3', '7d8891', '7d8891', 'a9b2b8'], p: 0, idr: 0 },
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
  krom: { name: 'Krom', c: ['d5d9dc', 'c4c9cd', 'e3e6e8', 'c9ced1'], p: 0, idr: 49000, metal: 1, gloss: 0.32 },
};
export const CANOPY = {
  bening: { name: 'Bening', c: 'dfe9ee', idr: 0 }, emas: { name: 'Lapis emas', c: 'd9a03a', idr: 12000, note: 'seperti lapisan ITO pada F-16' }, asap: { name: 'Gelap asap', c: '3a4046', idr: 9000 }, biru: { name: 'Biru', c: '4d8fc4', idr: 9000 }, merah: { name: 'Merah', c: 'c23a3a', idr: 9000 }, hijau: { name: 'Hijau zamrud', c: '2f9f74', idr: 9000 }, ungu: { name: 'Cermin ungu', c: '7a4fd0', idr: 15000 },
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
};
export const DECAL = {
  tidak: { name: 'Tanpa gambar', idr: 0 }, hiu: { name: 'Mulut hiu', idr: 19000, note: 'seni hidung klasik' }, bintang: { name: 'Bintang', idr: 9000 }, petir: { name: 'Petir', idr: 9000 }, tengkorak: { name: 'Beruang pilot', idr: 12000 },
  mata: { name: 'Mata galak', idr: 12000 }, angka: { name: 'Nomor 07', idr: 6000 }, bebek: { name: 'Bebek karet', idr: 12000 }, mahkota: { name: 'Mahkota', idr: 9000 }, api: { name: 'Semburan api', idr: 15000 },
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
  bintang: { name: 'Bintang jatuh', c: ['ffd23a', 'ff8ad0', '7fe0ff'], k: 3, s: 'plasma', idr: 29000 },
};
export const BOOM = {
  standar: { name: 'Ledakan biasa', idr: 0 }, kembangapi: { name: 'Kembang api', c: ['ff4a4a', 'ffd23a', '4affa0', '4aa8ff', 'e05cff'], idr: 25000 }, konfeti: { name: 'Konfeti', c: ['e8453c', 'f2b81f', '3fae62', '3f8fe0', 'e86fb0'], idr: 19000 },
  bintang: { name: 'Hujan bintang', c: ['ffd84a', 'fff0b0'], idr: 19000 }, hati: { name: 'Hati', c: ['ff4f86', 'ff9fc0'], idr: 19000 }, es: { name: 'Pecah es', c: ['bfefff', 'ffffff', '7fc8ff'], idr: 22000 }, plasma: { name: 'Gelombang plasma', c: ['35e6ff', '9a5cff'], idr: 29000 },
};
export const LAMPU = {
  tidak: { name: 'Tanpa lampu', idr: 0 }, navigasi: { name: 'Lampu navigasi', nav: 1, c: ['ff3020', '30ff60', 'ffffff'], idr: 9000, note: 'merah kiri, hijau kanan, putih ekor' }, strobo: { name: 'Strobo', nav: 2, c: ['ffffff', 'ffffff', 'ff4030'], idr: 12000 },
  neonbiru: { name: 'Neon biru', neon: 1, c: ['2aa0ff'], idr: 19000 }, neonungu: { name: 'Neon ungu', neon: 1, c: ['c04cff'], idr: 19000 }, neonhijau: { name: 'Neon hijau', neon: 1, c: ['3cff7a'], idr: 19000 }, neonpelangi: { name: 'Neon pelangi', neon: 2, c: ['ff3b3b', 'ffb52a', '46e06a', '3f9cff', 'b45cff'], idr: 29000 },
  bidik: { name: 'Laser bidik', beam: 1, c: ['ff2a1f'], idr: 22000, note: 'garis laser dari hidung pesawat' }, bidikhijau: { name: 'Laser bidik hijau', beam: 1, c: ['2cff5a'], idr: 22000 },
};
export const ACC = { livery: LIVERY, canopy: CANOPY, stores: STORES, trail: TRAIL, decal: DECAL, shot: SHOT, boom: BOOM, lampu: LAMPU };
export const ACC_LABEL = { shot: 'Tembakan', livery: 'Cat', boom: 'Ledakan', lampu: 'Lampu', canopy: 'Kanopi', stores: 'Pod', trail: 'Asap', decal: 'Gambar' };

export const MODES = {
  duel: { name: 'Duel', desc: '1 lawan 1', bots: 1, teams: false, goal: 5, time: 180 },
  bebas: { name: 'Bebas tempur', desc: 'Kamu lawan 4 pesawat', bots: 4, teams: false, goal: 12, time: 240 },
  tim: { name: 'Tim 3 lawan 3', desc: '2 teman AI, 3 lawan', bots: 5, teams: true, goal: 15, time: 240 },
};
export const LEVELS = {
  mudah: { name: 'Mudah', err: 0.10, turn: 0.72, burst: 0.4, react: 1.1, flare: 0.35, msl: 0, fl: 0, gun: 1, coin: 1 },
  sedang: { name: 'Sedang', err: 0.055, turn: 0.88, burst: 0.62, react: 0.6, flare: 0.65, msl: 1, fl: 1, gun: 2, coin: 1.4 },
  jago: { name: 'Jago', err: 0.024, turn: 1, burst: 0.85, react: 0.3, flare: 0.92, msl: 2, fl: 2, gun: 3, coin: 2 },
};
export const BOT_NAMES = ['Kapten Bubu', 'Letnan Momo', 'Mayor Tito', 'Kopral Gogo', 'Si Kumbang', 'Komet', 'Tornado', 'Badai'];

/** bersihkan profil dari pemain lain: hanya kunci yang dikenal */
export function cleanProfile(p) {
  const o = { jet: Object.hasOwn(JETS, p?.jet) ? p.jet : 'elang', up: {}, acc: {} };
  for (const [k, u] of Object.entries(UPGRADES)) o.up[k] = Math.max(k === 'gun' ? 1 : 0, Math.min(u.length - 1, p?.up?.[k] | 0));
  for (const [k, g] of Object.entries(ACC)) o.acc[k] = Object.hasOwn(g, p?.acc?.[k]) ? p.acc[k] : Object.keys(g)[0];
  return o;
}
