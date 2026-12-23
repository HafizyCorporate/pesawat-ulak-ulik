// Daftar pesawat. Tiap pesawat: peran, pasif, dua jurus, satu pamungkas, senjata bawaan.
// v = kecepatan, b = kecepatan turbo, t = kelincahan, hp = nyawa.
// Jurus: nm = nama, k = jenis (lihat skill.js), cd = jeda dalam detik, sisanya angka khusus jenis itu.
export const PERAN = { penyerang: { name: 'Penyerang', c: 'ffb547' }, pembunuh: { name: 'Pembunuh', c: 'ff5a5f' }, penembak: { name: 'Penembak jitu', c: '5ec8ff' }, pengebom: { name: 'Pengebom', c: 'c58bff' }, tank: { name: 'Tank', c: '7ddc8a' }, pendukung: { name: 'Pendukung', c: '5fe3d0' } };
export const ERA = { 1: 'Perang Dunia I', 2: 'Perang Dunia II', 3: 'Awal era jet', 4: 'Perang Dingin', 5: 'Modern', 6: 'Siluman' };
const J = (name, ref, th, era, peran, desc, v, b, t, hp, gun, price, ps, s1, s2, u, x = {}) => ({ name, ref, th, era, peran, desc, speed: v, boost: b, turn: t, hp, gun, price, ps, sk: [s1, s2, u], ...x });
const s = (nm, k, cd, d, o) => ({ nm, k, cd, d, ...o }), P = (n, d, m) => ({ n, d, m }), prop = { kind: 'prop' }, heli = { kind: 'heli' }, serang = { kind: 'serang' };
export const JETS = {
  elang: J('Elang', 'gaya F-16', 1978, 5, 'penyerang', 'Mesin tunggal yang serba bisa. Paling enak buat mulai.', 17, 27, 1.7, 1050, 'senapan', 0,
    P('Darah muda', 'Menjatuhkan lawan memulihkan 25% nyawa.', { killheal: 0.25 }),
    s('Rentetan rudal', 'salvo', 9, 'Tiga rudal kecil mengejar sasaran.', { n: 3, dmg: 75 }), s('Dorongan turbo', 'kilat', 8, 'Melesat ke depan dan kebal sesaat.', { sp: 62, t: 0.5 }), s('Badai peluru', 'amuk', 38, 'Laju tembak naik 80% selama 6 detik.', { t: 6, rate: 1.8, dmg: 1.15 })),
  garuda: J('Garuda', 'gaya Rafale', 1986, 5, 'penyerang', 'Sayap delta dengan canard, raja belokan tajam.', 17, 27, 1.95, 980, 'senapan', 900,
    P('Belokan maut', 'Peluang 18% peluru lawan meleset.', { dodge: 0.18 }),
    s('Kobra balik', 'manuver', 11, 'Jungkir balik, muncul di belakang lawan, dan lepas dari kuncian.', { r: 46 }), s('Roket kembar', 'roket', 8, 'Enam roket lurus ke depan.', { n: 6, dmg: 62, r: 3 }), s('Hujan rudal', 'salvo', 40, 'Sepuluh rudal menyebar ke semua lawan terdekat.', { n: 10, dmg: 92, sebar: 1 })),
  rajawali: J('Rajawali', 'gaya Su-35', 2008, 5, 'tank', 'Badan besar dua mesin, jago adu depan.', 16.5, 26, 1.6, 1420, 'meriam', 1400,
    P('Rangka titanium', 'Luka berkurang 12%.', { arm: 0.88 }),
    s('Perisai depan', 'perisai', 13, 'Perisai 420 selama 5 detik.', { v: 420, t: 5 }), s('Rudal pemburu', 'salvo', 10, 'Dua rudal berat.', { n: 2, dmg: 140 }), s('Kobra Pugachev', 'emp', 42, 'Gelombang kejut: lawan di dekatmu lambat dan senjatanya macet.', { r: 24, t: 2.6, dmg: 220 })),
  siluman: J('Siluman', 'gaya F-22', 2005, 6, 'pembunuh', 'Datang tanpa terlihat, pergi tanpa jejak.', 18, 29, 1.75, 950, 'senapan', 2200,
    P('Lapisan penyerap', 'Dikunci rudal 40% lebih lama.', { stealth: 1.4 }),
    s('Mode hantu', 'halimun', 14, 'Tak terlihat 4 detik dan lebih cepat.', { t: 4, sp: 1.2 }), s('Rudal ruang dalam', 'salvo', 9, 'Dua rudal cepat.', { n: 2, dmg: 125 }), s('Eksekusi', 'rel', 36, 'Satu tembakan penembus, 60% lebih sakit ke lawan sekarat.', { dmg: 430, len: 95, exec: 0.6 })),
  capung: J('Capung', 'gaya biplane Camel', 1917, 1, 'pembunuh', 'Sayap dua tingkat. Kecil, pelan, susah kena.', 14.5, 23, 2.35, 820, 'senapan', 0,
    P('Kain dan kayu', 'Peluang 22% peluru lawan meleset.', { dodge: 0.22 }),
    s('Lingkar maut', 'manuver', 9, 'Muncul di ekor lawan terdekat.', { r: 34 }), s('Granat tangan', 'bom', 7, 'Tiga granat ke bawah.', { n: 3, dmg: 105, r: 5 }), s('Tarian capung', 'amuk', 34, 'Lebih lincah, lebih cepat menembak 6 detik.', { t: 6, rate: 1.5, dmg: 1.1, turn: 1.35, sp: 1.25 }), prop),
  tripel: J('Baron', 'gaya Fokker Dr.I', 1917, 1, 'penyerang', 'Tiga tingkat sayap, warisan sang baron merah.', 14, 22.5, 2.3, 880, 'gatling', 400,
    P('Haus duel', 'Menyerap 8% luka yang kamu beri.', { steal: 0.08 }),
    s('Sergap', 'kilat', 7, 'Menukik cepat dan kebal sesaat.', { sp: 52, t: 0.5 }), s('Peluru panas', 'amuk', 12, 'Tembakan 45% lebih sakit 4 detik.', { t: 4, rate: 1, dmg: 1.45 }), s('Sirkus terbang', 'kawan', 38, 'Tiga pengawal kecil ikut menembak 10 detik.', { n: 3, t: 10, dmg: 17 }), prop),
  camar: J('Camar', 'gaya Spitfire', 1938, 2, 'penyerang', 'Sayap elips yang anggun, delapan laras.', 15.5, 25, 2.1, 940, 'gatling', 600,
    P('Pertahanan pulau', 'Luka 15% lebih besar saat nyawamu di bawah separuh.', { lowdmg: 1.15 }),
    s('Belokan elips', 'manuver', 10, 'Berbalik ke belakang lawan.', { r: 40 }), s('Suar pengalih', 'suar', 11, 'Kebal rudal 3 detik dan pulih sedikit.', { t: 3, v: 140 }), s('Jam terbaik', 'amuk', 36, 'Peluru deras 7 detik.', { t: 7, rate: 1.7, dmg: 1.15 }), prop),
  cocor: J('Cocor Merah', 'gaya P-51 Mustang', 1942, 2, 'penembak', 'Pengawal jarak jauh dengan enam laras.', 16, 25.5, 1.95, 960, 'senapan', 0,
    P('Mata tajam', 'Jarak tembak 15% lebih jauh.', { range: 1.15 }),
    s('Roket sayap', 'roket', 8, 'Empat roket lurus ke depan.', { n: 4, dmg: 85, r: 3.2 }), s('Tangki cadangan', 'kilat', 9, 'Dorongan panjang.', { sp: 54, t: 0.8 }), s('Pengawalan', 'radar', 34, 'Semua lawan terlihat dan lebih gampang luka 8 detik.', { t: 8, amp: 1.25 }), prop),
  kunang: J('Kunang', 'gaya A6M Zero', 1940, 2, 'pembunuh', 'Ringan sekali: lincah, tapi tipis.', 16, 25, 2.25, 830, 'meriam', 500,
    P('Bobot ringan', 'Jeda jurus 12% lebih pendek.', { cdr: 0.88 }),
    s('Lompatan', 'kilat', 6, 'Melesat pendek, jedanya singkat.', { sp: 58, t: 0.38 }), s('Bom torpedo', 'bom', 9, 'Satu bom besar.', { n: 1, dmg: 300, r: 6.5 }), s('Serbuan fajar', 'halimun', 32, 'Hilang 3,5 detik; tembakan sesudahnya 50% lebih sakit.', { t: 3.5, sp: 1.35, amb: 1.5 }), prop),
  gagak: J('Gagak', 'gaya Ju 87 Stuka', 1936, 2, 'pengebom', 'Sirene menukiknya bikin merinding.', 14.5, 23, 1.7, 1080, 'meriam', 700,
    P('Penghancur atap', 'Luka ke menara dan markas +30%.', { bld: 1.3 }),
    s('Bom tukik', 'bom', 8, 'Dua bom berat tepat di bawah sasaran.', { n: 2, dmg: 210, r: 6 }), s('Sirene Yerikho', 'emp', 14, 'Lawan sekitar panik: lambat 2,2 detik.', { r: 20, t: 2.2, dmg: 90, siren: 1 }), s('Karpet bom', 'bom', 40, 'Sembilan bom beruntun.', { n: 9, dmg: 190, r: 6 }), prop),
  kilat: J('Kilat Kembar', 'gaya P-38 Lightning', 1941, 2, 'penembak', 'Dua mesin, dua ekor, meriam lurus di hidung.', 16, 25.5, 1.8, 1040, 'meriam', 1000,
    P('Hidung meriam', 'Peluang 15% luka kritis 1,7x.', { crit: 0.15 }),
    s('Dua petir', 'rel', 8, 'Tembakan penembus jarak jauh.', { dmg: 210, len: 85 }), s('Suar pengalih', 'suar', 12, 'Kebal rudal 3 detik.', { t: 3, v: 120 }), s('Badai petir', 'sinar', 38, 'Sinar petir terus-menerus 3 detik.', { t: 3, dps: 330, len: 52 }), prop),
  tukan: J('Tukan', 'gaya Super Tucano', 2003, 5, 'pendukung', 'Turboprop dua kursi, sahabat pasukan darat.', 15.5, 24.5, 2.0, 1060, 'senapan', 700,
    P('Teknisi lapangan', 'Teman di dekatmu pulih pelan-pelan.', { aura: 9 }),
    s('Kotak perbaikan', 'pulih', 12, 'Pulihkan kamu dan teman di dekatmu.', { v: 240, r: 26 }), s('Tandai sasaran', 'radar', 13, 'Lawan terlihat dan lebih gampang luka 5 detik.', { t: 5, amp: 1.15 }), s('Panggil artileri', 'artileri', 40, 'Hujan peluru artileri di titik sasaran.', { n: 9, r: 11, dmg: 150, jeda: 1 }), prop),
  walet: J('Walet', 'gaya Me 262', 1944, 3, 'pembunuh', 'Jet tempur pertama yang turun ke medan perang.', 17.5, 28, 1.75, 1010, 'meriam', 900,
    P('Selangkah di depan', 'Turbo hemat 35%.', { boost: 0.65 }),
    s('Roket sarang', 'roket', 8, 'Delapan roket kecil menyebar.', { n: 8, dmg: 48, r: 2.6 }), s('Sambar', 'kilat', 7, 'Menyambar sangat cepat; yang kesenggol luka.', { sp: 70, t: 0.45, hit: 160 }), s('Empat meriam', 'amuk', 36, 'Meriam 60% lebih sakit 6 detik.', { t: 6, rate: 1.15, dmg: 1.6 })),
  pedang: J('Pedang', 'gaya F-86 Sabre', 1949, 3, 'penyerang', 'Sayap menyapu, duelis gang jet pertama.', 17, 26.5, 1.9, 1000, 'gatling', 1000,
    P('Radar bidik', 'Peluang 12% luka kritis 1,7x.', { crit: 0.12 }),
    s('Tebasan', 'kilat', 8, 'Terjang ke depan, melukai yang dilewati.', { sp: 60, t: 0.5, hit: 180 }), s('Sidewinder pertama', 'salvo', 9, 'Dua rudal pencari panas.', { n: 2, dmg: 115 }), s('Gang jet', 'amuk', 36, 'Semua serba cepat 7 detik.', { t: 7, rate: 1.5, dmg: 1.2, sp: 1.2 })),
  tombak: J('Tombak', 'gaya MiG-21', 1959, 4, 'pembunuh', 'Pipa bersayap yang melesat lurus seperti tombak.', 18, 30, 1.55, 960, 'meriam', 1200,
    P('Terjang', 'Luka +12% selama turbo.', { boostdmg: 1.12 }),
    s('Tombak api', 'kilat', 7, 'Lesatan jauh yang melukai.', { sp: 74, t: 0.5, hit: 210 }), s('Rudal kembar', 'salvo', 9, 'Dua rudal.', { n: 2, dmg: 120 }), s('Tusukan akhir', 'rel', 34, 'Sinar penembus lurus 100 satuan.', { dmg: 470, len: 100 })),
  macan: J('Macan', 'gaya F-14 Tomcat', 1974, 4, 'penembak', 'Sayap ayun dan rudal jarak jauh legendaris.', 17.5, 28, 1.65, 1080, 'gatling', 1800,
    P('Jarak Phoenix', 'Luka rudal +20%.', { msl: 1.2 }),
    s('Rudal Phoenix', 'salvo', 9, 'Satu rudal raksasa, jangkauannya jauh.', { n: 1, dmg: 290, far: 1 }), s('Sayap ayun', 'amuk', 12, 'Lebih cepat dan lincah 4 detik.', { t: 4, rate: 1.1, dmg: 1.1, sp: 1.3, turn: 1.25 }), s('Zona bahaya', 'salvo', 42, 'Enam rudal ke enam sasaran.', { n: 6, dmg: 170, sebar: 1, far: 1 })),
  camarlaut: J('Camar Laut', 'gaya Harrier', 1969, 4, 'pendukung', 'Bisa diam di udara, jago menjaga menara.', 16, 25, 1.95, 1080, 'meriam', 1500,
    P('Semburan bawah', 'Berputar lebih cepat saat melambat.', { hoverturn: 1.35 }),
    s('Diam di udara', 'hover', 11, 'Mengambang 4 detik: tembakan +35%, luka berkurang.', { t: 4, amp: 1.35, arm: 0.7 }), s('Tabir asap', 'asap', 13, 'Awan asap untuk bersembunyi sama teman.', { r: 10, t: 8 }), s('Bom tandan', 'bom', 38, 'Tujuh bom menyebar.', { n: 7, dmg: 185, r: 6 })),
  badak: J('Badak', 'gaya A-10 Warthog', 1976, 4, 'tank', 'Kanon terbang berlapis bak titanium.', 15, 23, 1.5, 1650, 'gatling', 1600,
    P('Bak titanium', 'Luka berkurang 15%.', { arm: 0.85 }),
    s('BRRRT', 'amuk', 11, 'Kanon tujuh laras menggila 3 detik.', { t: 3, rate: 1.9, dmg: 1.2, brrt: 1 }), s('Rudal Maverick', 'salvo', 10, 'Dua rudal; dobel ke bangunan dan tank.', { n: 2, dmg: 130, bld: 2 }), s('Tak bisa mati', 'perisai', 40, 'Perisai 900 dan pulih 20% nyawa.', { v: 900, t: 7, heal: 0.2 }), serang),
  belalang: J('Belalang', 'gaya helikopter Apache', 1986, 5, 'penembak', 'Berputar di tempat, menunggu di balik gedung.', 13.5, 21, 2.3, 1220, 'penghancur', 1300,
    P('Pemburu tank', 'Luka ke tank dan bangunan +25%.', { bld: 1.25 }),
    s('Hellfire', 'salvo', 8, 'Tiga rudal; dobel ke tank.', { n: 3, dmg: 85, bld: 2 }), s('Mengendap', 'hover', 10, 'Diam 4 detik: tembakan +30%.', { t: 4, amp: 1.3, arm: 0.8 }), s('Badai Hydra', 'roket', 36, 'Dua puluh roket beruntun.', { n: 20, dmg: 62, r: 3.4 }), heli),
  kinjeng: J('Kinjeng', 'gaya V-22 Osprey', 2007, 5, 'pendukung', 'Baling-baling miring, bengkel terbang untuk tim.', 14.5, 23.5, 1.7, 1260, 'sebar', 1700,
    P('Kru medis', 'Teman di dekatmu pulih pelan-pelan.', { aura: 8 }),
    s('Pasukan medis', 'pulih', 13, 'Pulihkan banyak nyawa kamu dan teman.', { v: 260, r: 28 }), s('Perisai regu', 'perisai', 14, 'Perisai untuk semua teman di dekatmu.', { v: 260, t: 5, r: 28 }), s('Turunkan drone', 'kawan', 38, 'Empat drone bersenjata 12 detik.', { n: 4, t: 12, dmg: 17 }), prop),
  gajah: J('Gajah', 'gaya AC-130 gunship', 1968, 4, 'pengebom', 'Benteng terbang dengan meriam howitzer di samping.', 12.5, 19, 1.15, 2050, 'granat', 2400,
    P('Dek meriam', 'Senjata samping menembak sendiri lawan terdekat.', { samping: 22 }),
    s('Howitzer 105', 'artileri', 9, 'Tiga peluru besar di titik sasaran.', { n: 3, r: 4, dmg: 190, jeda: 0.7 }), s('Sayap malaikat', 'suar', 13, 'Hujan suar: kebal rudal 4 detik.', { t: 4, v: 200 }), s('Neraka dari langit', 'artileri', 44, 'Lima belas peluru besar.', { n: 15, r: 13, dmg: 190, jeda: 0.8 }), { ...prop, besar: 1 }),
  hantu: J('Hantu Hitam', 'gaya SR-71 Blackbird', 1966, 4, 'penembak', 'Tercepat di langit. Lihat dulu, tembak belakangan.', 19.5, 33, 1.45, 1000, 'rel', 2000,
    P('Mach 3', 'Rudal lawan 30% lebih sering meleset.', { slip: 0.3 }),
    s('Mata langit', 'radar', 12, 'Semua lawan terlihat 6 detik, luka +18%.', { t: 6, amp: 1.18 }), s('Mach 3', 'kilat', 8, 'Lesatan paling jauh.', { sp: 88, t: 0.6 }), s('Tombak langit', 'rel', 36, 'Sinar penembus terjauh.', { dmg: 500, len: 130 })),
  pari: J('Pari', 'gaya B-2 Spirit', 1997, 6, 'pengebom', 'Sayap terbang siluman, isinya bom semua.', 14.5, 22, 1.35, 1250, 'plasma', 2600,
    P('Bayangan', 'Baru kelihatan dari jarak dekat.', { hide: 0.62, stealth: 1.5 }),
    s('Bom pandu', 'bom', 9, 'Empat bom jatuh berurutan.', { n: 4, dmg: 150, r: 5.5 }), s('Lenyap', 'halimun', 15, 'Tak terlihat 5 detik.', { t: 5, sp: 1.15 }), s('Muatan penuh', 'artileri', 44, 'Dua belas bom besar di satu titik.', { n: 12, r: 10, dmg: 215, jeda: 0.9 })),
  cakra: J('Cakra', 'gaya F-35', 2015, 6, 'penembak', 'Otak elektronik yang melihat ke segala arah.', 17, 27, 1.75, 1010, 'laser', 2500,
    P('Helm pintar', 'Mengunci rudal 40% lebih cepat.', { lock: 1.4, stealth: 1.2 }),
    s('Sinar tempur', 'sinar', 10, 'Laser terus-menerus 1,6 detik.', { t: 1.6, dps: 210, len: 55 }), s('Pengacau sinyal', 'emp', 14, 'Senjata lawan macet 2 detik.', { r: 22, t: 2, dmg: 110 }), s('Jaringan tempur', 'salvo', 40, 'Delapan rudal ke semua arah.', { n: 8, dmg: 110, sebar: 1, any: 1 })),
  tawon: J('Tawon', 'gaya drone MQ-9', 2007, 5, 'pendukung', 'Tanpa pilot, tanpa rasa takut. Suka bikin jebakan.', 14.5, 23, 1.85, 900, 'tesla', 1100,
    P('Tanpa pilot', 'Jeda jurus 15% lebih pendek.', { cdr: 0.85 }),
    s('Ranjau udara', 'ranjau', 9, 'Tiga ranjau melayang di belakangmu.', { n: 3, dmg: 125, r: 6 }), s('Kawanan', 'kawan', 17, 'Dua drone kecil 7 detik.', { n: 2, t: 7, dmg: 15 }), s('Jaring listrik', 'emp', 38, 'Medan listrik besar: macet 3 detik.', { r: 30, t: 3, dmg: 240 }), { ...prop, belakang: 1 }),
};
for (const j of Object.values(JETS)) j.stat = [Math.round((j.speed - 11) / 0.85), Math.round((j.turn - 1) / 0.135), Math.round((j.hp - 700) / 135)].map((v) => Math.max(1, Math.min(10, v)));

/** cat bawaan tiap pesawat, mengikuti warna khas aslinya. c = [dasar, corak1, corak2, bawah], p = pola */
const CAT = {
  elang: ['8f9aa3 6b7781 6b7781 aeb6bb', 1], garuda: ['56616d 4a545f 4a545f 6d7883', 0], rajawali: ['6f9ab8 35597a b4cbd8 c3d2da', 1], siluman: ['6d767e 555d65 555d65 7e878e', 1], capung: ['5f5836 4c4629 4c4629 cdbd92', 0], tripel: ['b81f1c 9a1715 9a1715 8fb0bd', 0], camar: ['565c39 6d4f33 565c39 9db4bd', 1], cocor: ['d3d8dc c22a2a c22a2a c4cacf', 0, 1], kunang: ['bcc0a4 a9ad92 a9ad92 c9ccbb', 0], gagak: ['4d5743 343b33 343b33 8fb1c2', 3],
  kilat: ['676d48 53583a 53583a a3aaad', 0], tukan: ['60703f 3a482c 8c7c50 a9b1ab', 1], walet: ['87926f 4d5a47 6a7560 a6bac0', 1], pedang: ['cfd4d7 e0b12f e0b12f c0c6ca', 0, 1], tombak: ['aeb7bd 9aa4ab 9aa4ab 9fb3bf', 0, 0.55], macan: ['c9ced1 b4babe b4babe e4e6e6', 0], camarlaut: ['3f5a4c 5c6467 5c6467 a5afb2', 1], badak: ['5b6c50 39463a 71776a 5b6c50', 1], belalang: ['525a3b 434a30 434a30 525a3b', 0], kinjeng: ['8d979e 7a848b 7a848b a7b0b5', 0],
  gajah: ['5b636b 4d545b 4d545b 6b737b', 0], hantu: ['202329 191b20 191b20 24272d', 0], pari: ['454b53 3a4047 3a4047 4d545c', 0], cakra: ['818a91 6a737a 6a737a 8d969c', 1], tawon: ['b3babe a2a9ae a2a9ae c4cacd', 0],
};
for (const [k, [c, p, metal]] of Object.entries(CAT)) JETS[k].cat = { c: c.split(' '), p, metal, gloss: metal ? 0.2 : 0.08 };

// Senjata utama. dmg per peluru, rate per detik, v kecepatan peluru, len jarak, sp sebaran, h panas per tembakan
// k tampilan peluru: 0 pelacak 1 laser 2 bola 4 api; r = ledakan; bld = pengali ke bangunan
export const WEAPON = {
  senapan: { name: 'Senapan mesin 20 mm', desc: 'Seimbang dan gampang dipakai.', dmg: 17.5, rate: 9.5, v: 135, len: 54, sp: 0.011, h: 0.022, s: 'senapan', price: 0 },
  gatling: { name: 'Gatling enam laras', desc: 'Deras sekali, tapi cepat panas dan agak menyebar.', dmg: 8.6, rate: 20, v: 135, len: 47, sp: 0.02, h: 0.0155, s: 'gatling', price: 600 },
  meriam: { name: 'Meriam 30 mm', desc: 'Pelan dan berat, pelurunya meledak kecil.', dmg: 48, rate: 3.7, v: 120, len: 58, sp: 0.007, h: 0.06, r: 1.6, s: 'meriam', price: 700, big: 1.5 },
  sebar: { name: 'Meriam sebar', desc: 'Delapan butir sekaligus. Mengerikan dari dekat.', dmg: 15.5, n: 8, rate: 1.6, v: 110, len: 27, sp: 0.075, h: 0.11, s: 'sebar', price: 800 },
  penghancur: { name: 'Roket mini', desc: 'Roket berpemandu ringan, dobel ke tank dan bangunan.', dmg: 56, rate: 2.5, v: 70, len: 56, sp: 0.01, h: 0.09, r: 2.8, bld: 1.8, k: 4, turn: 1.6, s: 'roket', price: 900, big: 1.6 },
  granat: { name: 'Howitzer 40 mm', desc: 'Peluru melengkung dengan ledakan lebar.', dmg: 78, rate: 1.7, v: 74, len: 60, sp: 0.01, h: 0.12, r: 4, g: 9, bld: 1.35, s: 'granat', price: 900, big: 2 },
  laser: { name: 'Laser denyut', desc: 'Nyaris selalu kena: pelurunya secepat kilat.', dmg: 14, rate: 9, v: 300, len: 50, sp: 0.003, h: 0.028, k: 1, s: 'laser', price: 1200, c: '46c8ff' },
  plasma: { name: 'Meriam plasma', desc: 'Bola plasma lambat yang sedikit mengejar.', dmg: 82, rate: 1.9, v: 66, len: 56, sp: 0.006, h: 0.1, r: 2.6, k: 2, turn: 1.1, s: 'plasma', price: 1400, c: '9a7bff', big: 1.7 },
  tesla: { name: 'Senapan petir', desc: 'Sambaran yang meloncat ke dua sasaran lain.', dmg: 27, rate: 3.4, len: 30, h: 0.055, chain: 2, tembus: 1, s: 'tesla', price: 1500, c: '8fe9ff' },
  rel: { name: 'Meriam rel', desc: 'Satu tembakan penembus jarak sangat jauh.', dmg: 195, rate: 0.9, len: 92, h: 0.21, pierce: 1, tembus: 1, s: 'rel', price: 1800, c: 'bfe6ff' },
};
for (const w of Object.values(WEAPON)) w.stat = [Math.min(10, Math.round(w.dmg * (w.n || 1) * w.rate / 17)), Math.min(10, Math.round(w.len / 9.2)), Math.min(10, Math.max(1, Math.round(w.rate / 2)))];
