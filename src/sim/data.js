// Semua data keseimbangan game: pesawat, senjata, aksesoris, mode.
export const JETS = {
  elang: { name: 'Elang', ref: 'gaya F-16', desc: 'Mesin tunggal, kecil dan lincah. Cocok untuk pemula.', speed: 12.5, boost: 19, turn: 1.95, hp: 100, price: 0, stat: [6, 8, 6] },
  garuda: { name: 'Garuda', ref: 'gaya Rafale', desc: 'Sayap delta dengan canard, paling cepat berbelok.', speed: 12.2, boost: 18.6, turn: 2.18, hp: 95, price: 900, stat: [6, 10, 5] },
  rajawali: { name: 'Rajawali', ref: 'gaya Su-35', desc: 'Badan besar, dua mesin, tahan banyak tembakan.', speed: 13, boost: 20, turn: 1.82, hp: 130, price: 1400, stat: [8, 7, 9] },
  siluman: { name: 'Siluman', ref: 'gaya F-22', desc: 'Lebih sulit dikunci rudal lawan (waktu kunci +40%).', speed: 13.6, boost: 21.5, turn: 1.98, hp: 105, stealth: 1.4, price: 2200, stat: [10, 8, 6] },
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
  krom: { name: 'Krom', c: ['d5d9dc', 'c4c9cd', 'e3e6e8', 'c9ced1'], p: 0, idr: 49000, metal: 1, gloss: 0.32 },
};
export const CANOPY = {
  bening: { name: 'Bening', c: 'dfe9ee', idr: 0 }, emas: { name: 'Lapis emas', c: 'd9a03a', idr: 12000, note: 'seperti lapisan ITO pada F-16' }, asap: { name: 'Gelap asap', c: '3a4046', idr: 9000 }, biru: { name: 'Biru', c: '4d8fc4', idr: 9000 },
};
export const STORES = {
  kosong: { name: 'Tanpa pod', idr: 0 },
  tank: { name: 'Tangki bahan bakar', idr: 12000, note: 'drop tank di bawah sayap dan perut' },
  pod: { name: 'Pod pembidik', idr: 15000, note: 'gaya Sniper / LITENING' },
  ecm: { name: 'Pod pengacau (ECM)', idr: 15000, note: 'gaya AN/ALQ-131' },
  cft: { name: 'Tangki konformal', idr: 25000, note: 'menempel di punggung badan' },
};
export const TRAIL = {
  tidak: { name: 'Tanpa asap', idr: 0 }, putih: { name: 'Asap putih', c: ['f4f4f2', 'f4f4f2'], idr: 9000 }, merahputih: { name: 'Asap merah putih', c: ['d42a2a', 'f6f6f4'], idr: 15000 }, biru: { name: 'Asap biru', c: ['3f8fe0', '3f8fe0'], idr: 12000 }, pelangi: { name: 'Asap pelangi', c: ['e23b3b', '3f8fe0'], rainbow: true, idr: 25000 },
};
export const DECAL = {
  tidak: { name: 'Tanpa gambar', idr: 0 }, hiu: { name: 'Mulut hiu', idr: 19000, note: 'seni hidung klasik' }, bintang: { name: 'Bintang', idr: 9000 }, petir: { name: 'Petir', idr: 9000 }, tengkorak: { name: 'Beruang pilot', idr: 12000 },
};
export const ACC = { livery: LIVERY, canopy: CANOPY, stores: STORES, trail: TRAIL, decal: DECAL };
export const ACC_LABEL = { livery: 'Cat', canopy: 'Kanopi', stores: 'Pod', trail: 'Asap', decal: 'Gambar' };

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
