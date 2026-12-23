// Daftar kapal perang, dari zaman dayung sampai siluman. Tiap kapal: peran, pasif, dua jurus, satu pamungkas, senjata bawaan.
// v = laju, t = kelincahan putar, hp = nyawa, p = panjang di arena, l = lebar.
// Jurus: nm = nama, k = jenis (lihat jurus.js), cd = jeda detik, bidik = cara membidik (arah / titik / diri), sisanya angka khusus.
export const PERAN = { petarung: { name: 'Petarung', c: 'ffb547' }, pembunuh: { name: 'Pemburu', c: 'ff5a5f' }, penembak: { name: 'Penembak jauh', c: '5ec8ff' }, pengendali: { name: 'Pengendali', c: 'c58bff' }, tank: { name: 'Tank', c: '7ddc8a' }, pendukung: { name: 'Pendukung', c: '5fe3d0' } };
export const ERA = { 1: 'Zaman dayung', 2: 'Zaman layar', 3: 'Zaman uap', 4: 'Perang Dunia II', 5: 'Modern', 6: 'Mutakhir' };
const K = (name, ref, th, era, peran, desc, v, t, hp, p, l, gun, price, ps, s1, s2, u, x = {}) => ({ name, ref, th, era, peran, desc, speed: v, turn: t, hp, pj: p, lb: l, gun, price, ps, sk: [s1, s2, u], ...x });
const s = (nm, k, cd, d, o) => ({ nm, k, cd, d, ...o }), P = (n, d, m) => ({ n, d, m }), dayung = { gerak: 'dayung' }, layar = { gerak: 'layar' }, selam = { selam: 1 };
export const KAPAL = {
  penjaga: K('Penjaga', 'gaya perusak kelas Fletcher', 1942, 4, 'petarung', 'Perusak serba bisa. Paling enak buat mulai.', 8.6, 0.92, 2750, 10, 1.9, 'meriam127', 0,
    P('Awak sigap', 'Menenggelamkan lawan memulihkan 20% nyawa.', { killheal: 0.2 }),
    s('Kipas torpedo', 'torpedo', 10, 'Lima torpedo menyebar. Bidik ke arah lawan bakal lewat.', { n: 5, dmg: 260, sebar: 0.34, v: 17, len: 52 }), s('Tabir asap', 'asap', 14, 'Asap tebal untuk bersembunyi bareng teman.', { r: 9, t: 8 }), s('Serbuan perusak', 'amuk', 40, 'Mesin penuh dan meriam 70% lebih cepat selama 7 detik.', { t: 7, rate: 1.7, dmg: 1.1, sp: 1.3 })),
  trirem: K('Trirem', 'gaya trireme Athena', -480, 1, 'petarung', 'Tiga tingkat dayung dan pelantak perunggu di haluan.', 9.4, 1.15, 2500, 8.6, 1.5, 'panah', 0,
    P('Pelantak perunggu', 'Tabrakan haluan melukai lawan jauh lebih parah.', { ram: 2.6 }),
    s('Seruduk', 'tabrak', 9, 'Mendayung sekuat tenaga dan menghantam apa pun di depan.', { sp: 24, t: 1.1, hit: 420, stun: 0.9 }), s('Pasukan hoplit', 'perisai', 13, 'Dinding perisai menahan 520 luka.', { v: 520, t: 5 }), s('Salamis', 'amuk', 38, 'Seluruh awak mengamuk 8 detik: lebih cepat, lebih sakit.', { t: 8, rate: 1.5, dmg: 1.25, sp: 1.35 }), dayung),
  naga: K('Kapal Naga', 'gaya longship Viking', 900, 1, 'pembunuh', 'Ramping, senyap, muncul dari kabut.', 9.8, 1.25, 2150, 8, 1.4, 'panah', 500,
    P('Anak kabut', 'Di dalam kabut melaju 25% lebih cepat.', { kabut: 1.25 }),
    s('Lempar kapak', 'sebar', 7, 'Hujan kapak jarak dekat.', { n: 9, dmg: 62, len: 17, sebar: 0.42 }), s('Menyusup kabut', 'halimun', 15, 'Tak terlihat 4 detik; pukulan pertama sesudahnya 60% lebih sakit.', { t: 4, sp: 1.25, amb: 1.6 }), s('Serbuan berserker', 'tabrak', 36, 'Melompat ke kapal lawan: luka besar dan lawan berhenti.', { sp: 30, t: 1.2, hit: 780, stun: 1.6 }), { ...dayung, layar: 1 }),
  kora: K('Kora-Kora', 'gaya perahu perang Maluku', 1600, 1, 'pendukung', 'Puluhan pendayung, tifa bertalu, menyemangati satu armada.', 9.2, 1.2, 2350, 8.6, 1.9, 'panah', 600,
    P('Irama tifa', 'Teman di dekatmu melaju 8% lebih cepat.', { iring: 1.08 }),
    s('Rempah penyembuh', 'pulih', 13, 'Memulihkan kamu dan teman di dekatmu.', { v: 480, r: 20 }), s('Tabuhan perang', 'angin', 15, 'Semua teman di dekatmu melaju 35% lebih cepat 5 detik.', { t: 5, sp: 1.35, r: 22 }), s('Hongi', 'kawan', 42, 'Empat perahu perang ikut bertempur 14 detik.', { n: 4, t: 14, dmg: 40 }), dayung),
  jung: K('Jung Majapahit', 'gaya jung Jawa', 1350, 1, 'tank', 'Raksasa kayu jati dengan cetbang di geladak.', 6.6, 0.62, 4300, 10.5, 2.8, 'cetbang', 900,
    P('Jati empat lapis', 'Luka berkurang 14%.', { arm: 0.86 }),
    s('Rentetan cetbang', 'sebar', 9, 'Dua belas cetbang menyalak bersamaan.', { n: 12, dmg: 70, len: 21, sebar: 0.5 }), s('Kait dan tarik', 'kait', 13, 'Melempar kait: lawan pertama yang kena ditarik ke arahmu.', { len: 30, v: 38, dmg: 240 }), s('Sumpah Palapa', 'kejut', 44, 'Gong raksasa: lawan di sekitar lambat dan jurusnya terkunci.', { r: 21, t: 3, dmg: 380, per: 900 }), layar),
  kura: K('Kura-Kura', 'gaya geobukseon', 1592, 2, 'tank', 'Beratap besi berduri, kepala naganya menyembur api.', 7.2, 0.8, 4100, 7.6, 2.5, 'bola', 1200,
    P('Atap duri', 'Memantulkan 14% luka ke penembak dekat.', { duri: 0.14 }),
    s('Napas naga', 'sembur', 9, 'Semburan api di depan selama 2,5 detik.', { t: 2.5, dps: 230, len: 15, sudut: 0.42 }), s('Tutup cangkang', 'perisai', 14, 'Perisai 800, tapi melambat.', { v: 800, t: 5, slow: 1 }), s('Formasi bangau', 'pusaran', 44, 'Membuat pusaran yang menarik lawan ke tengah.', { r: 17, t: 4, dps: 130 }), { ...dayung, layar: 1 }),
  galiung: K('Galiung', 'gaya galleon Armada', 1588, 2, 'tank', 'Benteng terapung berisi harta dan meriam.', 6.8, 0.6, 3900, 10, 2.7, 'bola', 800,
    P('Penuh muatan', 'Koin dan pengalaman +12%.', { xp: 1.12 }),
    s('Tembakan sisi', 'sisi', 10, 'Semua meriam di satu sisi menembak serempak.', { n: 10, dmg: 105, len: 30 }), s('Kapal api', 'torpedo', 14, 'Dua perahu terbakar hanyut ke arah lawan.', { n: 2, dmg: 520, sebar: 0.2, v: 9, len: 46, api: 1 }), s('Armada', 'artileri', 42, 'Kapal-kapal di cakrawala membombardir satu titik.', { n: 14, r: 11, dmg: 210, jeda: 1.5 }), layar),
  bajak: K('Bajak Laut', 'gaya sloop Karibia', 1715, 2, 'pembunuh', 'Kecil, licik, bendera hitam berkibar.', 9.6, 1.2, 2200, 7.6, 1.8, 'bola', 0,
    P('Perompak', 'Menyerap 9% luka yang kamu beri.', { steal: 0.09 }),
    s('Rantai peluru', 'sebar', 8, 'Peluru rantai merobek layar: lawan lambat 2,5 detik.', { n: 6, dmg: 85, len: 22, sebar: 0.3, efek: ['slow', 2.5] }), s('Kait perompak', 'kait', 12, 'Mengait lawan dan menariknya mendekat.', { len: 27, v: 40, dmg: 200 }), s('Tanpa ampun', 'sisi', 34, 'Tembakan sisi ganda; 60% lebih sakit ke lawan sekarat.', { n: 14, dmg: 115, len: 24, exec: 0.6 }), layar),
  tigadek: K('Tiga Dek', 'gaya HMS Victory', 1765, 2, 'penembak', 'Seratus empat meriam di tiga geladak.', 6.9, 0.58, 3500, 11, 2.8, 'bola', 1500,
    P('Awak terlatih', 'Isi ulang meriam 12% lebih cepat.', { rate: 1.12 }),
    s('Tembakan sisi', 'sisi', 9, 'Tiga geladak meriam menyalak bergelombang.', { n: 15, dmg: 95, len: 32 }), s('Memotong garis', 'angin', 14, 'Layar penuh: laju 40% lebih cepat 5 detik.', { t: 5, sp: 1.4, r: 0 }), s('Setiap awak', 'amuk', 42, 'Meriam dua kali lebih cepat selama 7 detik.', { t: 7, rate: 2, dmg: 1.05 }), layar),
  monitor: K('Monitor', 'gaya USS Monitor', 1862, 3, 'tank', 'Rakit besi dengan satu kubah putar. Susah sekali kena.', 6.9, 0.85, 3800, 8.4, 2.2, 'dahlgren', 700,
    P('Badan rendah', 'Peluang 20% peluru lawan memantul.', { dodge: 0.2 }),
    s('Lambung besi', 'perisai', 12, 'Perisai 700 selama 6 detik.', { v: 700, t: 6 }), s('Peluru baja', 'rel', 10, 'Satu peluru penembus lurus.', { dmg: 520, len: 34 }), s('Duel besi', 'tantang', 40, 'Lawan sekitar dipaksa membidikmu; lukamu berkurang separuh.', { r: 22, t: 4, arm: 0.5 }), {}),
  gentar: K('Gentar', 'gaya HMS Dreadnought', 1906, 3, 'penembak', 'Kapal tempur modern pertama. Yang lain langsung kuno.', 7.2, 0.55, 3600, 12.5, 2.5, 'meriam305', 1400,
    P('Meriam seragam', 'Jarak tembak 12% lebih jauh.', { range: 1.12 }),
    s('Salvo besar', 'artileri', 10, 'Delapan peluru besar di satu titik.', { n: 8, r: 5, dmg: 190, jeda: 1.3 }), s('Pengukur jarak', 'radar', 14, 'Lawan terlihat dan lebih gampang luka 6 detik.', { t: 6, amp: 1.18 }), s('Hujan baja', 'artileri', 42, 'Dua puluh peluru besar bergelombang.', { n: 20, r: 11, dmg: 200, jeda: 1.4 }), {}),
  bismut: K('Badai Besi', 'gaya Bismarck', 1940, 4, 'penembak', 'Cepat untuk ukuran raksasa. Salvonya ditakuti.', 7.6, 0.55, 3850, 13.5, 2.8, 'meriam380', 1900,
    P('Salvo telak', 'Peluang 14% luka kritis 1,7x.', { crit: 0.14 }),
    s('Peluru penembus', 'rel', 9, 'Tembakan lurus menembus semua sasaran.', { dmg: 560, len: 48 }), s('Mesin penuh', 'angin', 15, 'Laju 35% lebih cepat 5 detik.', { t: 5, sp: 1.35, r: 0 }), s('Badai besi', 'amuk', 42, 'Meriam 80% lebih cepat 8 detik.', { t: 8, rate: 1.8, dmg: 1.15 }), {}),
  yamato: K('Sang Raksasa', 'gaya Yamato', 1941, 4, 'tank', 'Kapal tempur terbesar yang pernah ada. Meriamnya 46 cm.', 6.5, 0.45, 5000, 14.5, 3.3, 'meriam460', 2600,
    P('Sabuk baja 41 cm', 'Luka berkurang 15%.', { arm: 0.85 }),
    s('Peluru sarang lebah', 'artileri', 10, 'Peluru pecah menyebar di satu titik.', { n: 9, r: 7, dmg: 170, jeda: 1.4 }), s('Tak tergoyahkan', 'perisai', 15, 'Perisai 950 dan kebal didorong.', { v: 950, t: 6 }), s('Sembilan meriam', 'sisi', 46, 'Sembilan meriam 46 cm sekaligus. Laut pun terbelah.', { n: 9, dmg: 330, len: 52, r: 4.4, besar: 1 }), {}),
  serigala: K('Serigala Laut', 'gaya U-boat Tipe VII', 1941, 4, 'pembunuh', 'Berburu dari bawah permukaan.', 7.9, 0.85, 2100, 9, 1.4, 'geladak88', 1300,
    P('Pemburu senyap', 'Torpedo 15% lebih sakit.', { trp: 1.15 }),
    s('Menyelam', 'selam', 13, 'Di bawah air 6 detik: peluru lewat begitu saja, torpedo dan ranjau tetap kena.', { t: 6, sp: 0.95 }), s('Dua torpedo', 'torpedo', 8, 'Dua torpedo cepat.', { n: 2, dmg: 380, sebar: 0.06, v: 21, len: 58 }), s('Kawanan serigala', 'torpedo', 38, 'Delapan torpedo dari segala arah ke sasaran.', { n: 8, dmg: 330, v: 19, len: 60, kepung: 1 }), selam),
  nyamuk: K('Nyamuk', 'gaya kapal PT Elco', 1942, 4, 'pembunuh', 'Kayu lapis, tiga mesin pesawat, empat torpedo.', 11.4, 1.45, 1850, 6, 1.7, 'kanon40', 400,
    P('Susah dibidik', 'Peluang 18% peluru lawan meleset.', { dodge: 0.18 }),
    s('Lepas torpedo', 'torpedo', 7, 'Dua torpedo ke depan.', { n: 2, dmg: 330, sebar: 0.08, v: 20, len: 46 }), s('Gas penuh', 'angin', 9, 'Melesat 60% lebih cepat 3 detik.', { t: 3, sp: 1.6, r: 0 }), s('Sengatan', 'torpedo', 32, 'Enam torpedo rapat.', { n: 6, dmg: 330, sebar: 0.22, v: 22, len: 50 }), { kebut: 1 }),
  induk: K('Induk Elang', 'gaya kapal induk Enterprise', 1938, 4, 'pengendali', 'Lapangan terbang terapung, dari laut ke udara.', 7.3, 0.5, 3300, 13.5, 3, 'kanon40', 1800,
    P('Patroli udara', 'Pandanganmu 25% lebih jauh.', { lihat: 1.25 }),
    s('Pengebom tukik', 'udara', 10, 'Empat pesawat membom satu titik.', { n: 4, jenis: 'bom', dmg: 270, r: 5 }), s('Pesawat torpedo', 'udara', 13, 'Tiga pesawat melepas torpedo ke arah bidikan.', { n: 3, jenis: 'torpedo', dmg: 340 }), s('Serangan fajar', 'udara', 44, 'Sepuluh pesawat menyerbu sekaligus.', { n: 10, jenis: 'bom', dmg: 270, r: 5.5 }), {}),
  rawat: K('Bakti Husada', 'gaya kapal rumah sakit KRI', 2022, 5, 'pendukung', 'Putih bersih dengan palang di lambung. Penyelamat armada.', 7.6, 0.68, 3200, 12, 2.6, 'kanon30', 700,
    P('Tim medis', 'Teman di dekatmu pulih pelan-pelan.', { aura: 26 }),
    s('Gelombang pulih', 'pulih', 11, 'Memulihkan banyak nyawa semua teman di dekatmu.', { v: 620, r: 24 }), s('Pelindung armada', 'perisai', 15, 'Perisai untuk semua teman di dekatmu.', { v: 480, t: 5, r: 22 }), s('Helikopter SAR', 'selamat', 46, 'Teman yang paling parah pulih separuh nyawa dan kebal 2 detik, di mana pun dia.', { heal: 0.5, t: 2 }), {}),
  perisai: K('Perisai Langit', 'gaya Arleigh Burke', 1991, 5, 'petarung', 'Radar segala arah dan 96 tabung rudal.', 8.5, 0.82, 2950, 11.5, 2.2, 'meriam127', 1500,
    P('Kubah pertahanan', 'Menembak jatuh rudal dan pesawat di dekatmu.', { ciws: 1 }),
    s('Rudal antikapal', 'rudal', 9, 'Tiga rudal mengejar sasaran.', { n: 3, dmg: 210 }), s('Mata Aegis', 'radar', 14, 'Semua lawan terlihat 6 detik, luka +15%.', { t: 6, amp: 1.15 }), s('Peluncuran penuh', 'rudal', 42, 'Dua belas rudal ke semua lawan terdekat.', { n: 12, dmg: 200, sebar: 1 }), {}),
  nuklir: K('Beruang Kutub', 'gaya Kirov', 1980, 5, 'penembak', 'Penjelajah nuklir penuh rudal raksasa.', 7.8, 0.52, 3750, 14, 2.9, 'meriam130', 2300,
    P('Hulu ledak berat', 'Luka rudal +18%.', { msl: 1.18 }),
    s('Rudal Granit', 'rudal', 10, 'Dua rudal raksasa berkecepatan tinggi.', { n: 2, dmg: 390, far: 1, besar: 1 }), s('Pengacau', 'kejut', 14, 'Gelombang elektronik: jurus lawan terkunci 2,5 detik.', { r: 19, t: 2.5, dmg: 180 }), s('Hujan Granit', 'rudal', 44, 'Delapan rudal raksasa.', { n: 8, dmg: 330, sebar: 1, far: 1, besar: 1 }), {}),
  bantalan: K('Bantalan', 'gaya hovercraft Zubr', 1988, 5, 'petarung', 'Melayang di atas air dengan tiga baling-baling raksasa.', 11, 1.05, 2700, 8.5, 3.6, 'roketmulti', 1100,
    P('Bantalan udara', 'Kebal ranjau dan torpedo lebih sering meleset.', { apung: 1 }),
    s('Roket Ogon', 'artileri', 9, 'Dua belas roket ke satu titik.', { n: 12, r: 6.5, dmg: 105, jeda: 0.9 }), s('Hantam bantalan', 'tabrak', 11, 'Menerjang dan mendorong lawan.', { sp: 27, t: 0.9, hit: 300, stun: 0.6, dorong: 1 }), s('Pendaratan', 'kawan', 42, 'Menurunkan lima perahu serbu 13 detik.', { n: 5, t: 13, dmg: 44 }), { kebut: 1, hover: 1 }),
  nagapasa: K('Nagapasa', 'gaya kapal selam Nagapasa', 2017, 6, 'pembunuh', 'Kapal selam diesel yang nyaris tanpa suara.', 8, 0.88, 2250, 9.5, 1.6, 'rudalkecil', 2000,
    P('Lapisan kedap', 'Baru terlihat dari jarak dekat.', { hide: 0.62 }),
    s('Menyelam dalam', 'selam', 12, 'Di bawah air 7 detik.', { t: 7, sp: 1.05 }), s('Torpedo pandu', 'torpedo', 9, 'Dua torpedo yang membelok mengejar.', { n: 2, dmg: 370, sebar: 0.1, v: 18, len: 60, pandu: 1.1 }), s('Rudal bawah air', 'rudal', 38, 'Empat rudal melesat dari dalam laut.', { n: 4, dmg: 360, far: 1, exec: 0.4 }), selam),
  klewang: K('Klewang', 'gaya trimaran KRI Klewang', 2012, 6, 'pembunuh', 'Trimaran siluman bertubuh tajam, bercorak digital.', 10.6, 1.25, 2050, 8.6, 2.6, 'rudalkecil', 1700,
    P('Sudut siluman', 'Baru terlihat dari jarak dekat; rudal lawan sering meleset.', { hide: 0.68, slip: 0.35 }),
    s('Rudal ganda', 'rudal', 8, 'Dua rudal cepat.', { n: 2, dmg: 260 }), s('Mode siluman', 'halimun', 13, 'Tak terlihat 5 detik.', { t: 5, sp: 1.25, amb: 1.4 }), s('Tebasan klewang', 'tabrak', 34, 'Melesat menembus barisan, menebas semua yang dilewati.', { sp: 34, t: 1.2, hit: 640, tembus: 1 }), { kebut: 1 }),
  siluman: K('Hantu Laut', 'gaya Zumwalt', 2016, 6, 'penembak', 'Seperti piramida dari masa depan. Senjatanya meriam rel.', 8, 0.66, 3150, 13, 2.5, 'rel', 2800,
    P('Bayangan radar', 'Terlihat sebesar perahu nelayan: baru tampak dari dekat.', { hide: 0.7 }),
    s('Tembakan rel', 'rel', 8, 'Menembus semua yang ada di garis lurus.', { dmg: 480, len: 62 }), s('Kapal hantu', 'halimun', 15, 'Tak terlihat 5 detik.', { t: 5, sp: 1.15 }), s('Garis kematian', 'rel', 40, 'Tembakan rel terkuat, melintasi seluruh arena.', { dmg: 1250, len: 110, besar: 1, exec: 0.4 }), {}),
  adidaya: K('Adidaya', 'gaya kapal induk Gerald Ford', 2017, 6, 'pengendali', 'Kota terapung. Ketapel magnet, jet siluman, laser.', 7.1, 0.45, 3950, 15, 3.6, 'laser', 3000,
    P('Pertahanan laser', 'Menembak jatuh rudal dan pesawat di dekatmu.', { ciws: 1, lihat: 1.2 }),
    s('Serangan jet', 'udara', 10, 'Tiga jet membom satu titik dengan cepat.', { n: 3, jenis: 'bom', dmg: 350, r: 5.5, jet: 1 }), s('Medan kejut', 'kejut', 15, 'Jurus lawan di dekatmu terkunci 2,5 detik.', { r: 19, t: 2.5, dmg: 190 }), s('Kuasa udara', 'udara', 46, 'Dua belas jet meratakan satu wilayah.', { n: 12, jenis: 'bom', dmg: 330, r: 6, jet: 1 }), {}),
  otonom: K('Otonom', 'gaya drone laut', 2023, 6, 'pengendali', 'Tanpa awak, tanpa takut. Laut jadi ladang jebakan.', 9.6, 1.15, 2300, 9, 2.6, 'tesla', 2200,
    P('Tanpa awak', 'Jeda jurus 14% lebih pendek.', { cdr: 0.86 }),
    s('Ladang ranjau', 'ranjau', 10, 'Empat ranjau di belakangmu.', { n: 4, dmg: 300, r: 5 }), s('Kawanan drone', 'kawan', 17, 'Tiga drone tempur 9 detik.', { n: 3, t: 9, dmg: 38 }), s('Pusaran listrik', 'pusaran', 42, 'Pusaran bermuatan listrik menarik dan menyengat lawan.', { r: 18, t: 4.5, dps: 150, listrik: 1 }), {}),
};
for (const k of Object.values(KAPAL)) k.stat = [Math.round((k.speed - 5.4) / 0.6), Math.round((k.turn - 0.3) / 0.115), Math.round((k.hp - 1500) / 350)].map((v) => Math.max(1, Math.min(10, v)));

/** warna khas tiap kapal: [lambung, garis air bawah, geladak/bangunan atas, layar atau aksen], bahan lambung, pola */
const CAT = {
  penjaga: ['7d8a92', '5b2420', '6f7b82', 'c9ced1'], trirem: ['7a4b2a', '2b1d14', 'a9814f', 'b8372a'], naga: ['5b3a22', '2a1a10', '8a6238', 'b5302a'], kora: ['8b3a22', '2a1a12', 'c08a3e', 'e0b23c'], jung: ['6b3f22', '2c1c12', '94683a', 'b98a52'],
  kura: ['5a3a22', '241812', '3f4a45', 'c0a25a'], galiung: ['6e4524', '2a1a10', '9c7440', 'e2d6b8'], bajak: ['3a2a20', '1a1310', '7a5835', '26262a'], tigadek: ['2a2624', '5a3a22', 'd0a040', 'e6dfca'], monitor: ['3a3f42', '4a2a20', '4b5053', 'c0b090'],
  gentar: ['676f74', '5a2420', '8a7450', '9aa0a3'], bismut: ['8f989d', '4a2220', '8d7a58', '2b2f33'], yamato: ['5f6a70', '5e2520', '94805a', 'c9ced1'], serigala: ['6a747a', '34393d', '4b5257', '8d979c'], nyamuk: ['55614c', '4a2a20', '6b745a', 'b0b59a'],
  induk: ['56626c', '4a2320', '4a4f56', 'e8e8e0'], rawat: ['eef0ee', '8a2a26', 'dfe3e2', 'c8261e'], perisai: ['9aa4a9', '7a2a24', '8b959a', 'dfe3e5'], nuklir: ['7f8b92', '6a2622', '8a4a38', 'cfd5d8'], bantalan: ['66727a', '1c1e20', '7c878d', 'c9ced1'],
  nagapasa: ['24282b', '3a1c1a', '1e2123', '3a4044'], klewang: ['4a5a66', '1a1e22', '35424c', '7f93a0'], siluman: ['747e84', '2f3336', '6b757b', '8a949a'], adidaya: ['8d979c', '6e2824', '3f4449', 'f0c030'], otonom: ['aab2b6', '3a1c1a', '8f989c', 'e8762a'],
};
for (const [k, c] of Object.entries(CAT)) KAPAL[k].cat = { c, p: k === 'klewang' ? 6 : 0 };

// Senjata utama. dmg per peluru, n jumlah laras penuh, isi = detik antar salvo, v laju peluru, len jarak, sp sebaran, r ledakan
// sudut: 'putar' = kubah (haluan/buritan hanya sebagian laras), 'sisi' = meriam lambung (kuat dari samping), 'bebas' = semua arah
// j = bentuk peluru: panah bola peluru besar roket rudal laser rel petir
export const SENJATA = {
  meriam127: { name: 'Meriam 127 mm', desc: 'Cepat dan tepat. Pilihan aman.', dmg: 62, n: 4, isi: 1.9, v: 34, len: 34, sp: 0.6, r: 1.7, sudut: 'putar', j: 'peluru', s: 'mkecil', price: 0 },
  panah: { name: 'Pemanah dan balista', desc: 'Rapat dan cepat, jaraknya pendek.', dmg: 34, n: 7, isi: 1.5, v: 27, len: 24, sp: 1.1, r: 1.2, sudut: 'bebas', j: 'panah', s: 'panah', price: 0 },
  cetbang: { name: 'Cetbang', desc: 'Meriam putar perunggu Nusantara, menyebar dari dekat.', dmg: 47, n: 6, isi: 1.9, v: 27, len: 25, sp: 1.3, r: 1.7, sudut: 'bebas', j: 'bola', s: 'cetbang', price: 400 },
  bola: { name: 'Meriam lambung', desc: 'Dahsyat dari samping, ompong dari depan.', dmg: 60, n: 8, isi: 3, v: 28, len: 28, sp: 1.2, r: 1.6, sudut: 'sisi', j: 'bola', s: 'mkuno', price: 300 },
  dahlgren: { name: 'Meriam Dahlgren', desc: 'Dua laras gemuk di kubah putar.', dmg: 190, n: 2, isi: 3.1, v: 27, len: 28, sp: 0.7, r: 2.3, sudut: 'bebas', j: 'bola', s: 'mkuno', price: 700 },
  geladak88: { name: 'Meriam geladak 88 mm', desc: 'Ringan dan cepat diisi.', dmg: 108, n: 1, isi: 1.35, v: 34, len: 30, sp: 0.5, r: 1.7, sudut: 'bebas', j: 'peluru', s: 'mkecil', price: 300 },
  kanon30: { name: 'Kanon 30 mm', desc: 'Rentetan tepat jarak dekat.', dmg: 19, n: 5, isi: 0.75, v: 46, len: 27, sp: 0.7, r: 1.1, sudut: 'bebas', j: 'kecil', s: 'kanon', price: 0 },
  kanon40: { name: 'Bofors 40 mm', desc: 'Berondongan yang tak putus-putus.', dmg: 25, n: 5, isi: 0.85, v: 44, len: 29, sp: 0.8, r: 1.2, sudut: 'bebas', j: 'kecil', s: 'kanon', price: 500 },
  meriam130: { name: 'Meriam kembar 130 mm', desc: 'Otomatis, dua laras, isi ulang singkat.', dmg: 82, n: 2, isi: 1.3, v: 38, len: 36, sp: 0.5, r: 1.8, sudut: 'putar', j: 'peluru', s: 'mkecil', price: 900 },
  meriam305: { name: 'Meriam 305 mm', desc: 'Berat dan jauh. Hadapkan sisi kapal untuk salvo penuh.', dmg: 128, n: 6, isi: 4.6, v: 30, len: 42, sp: 1.5, r: 2.7, sudut: 'putar', j: 'besar', s: 'mbesar', price: 1000 },
  meriam380: { name: 'Meriam 380 mm', desc: 'Delapan laras. Sekali salvo, laut bergolak.', dmg: 132, n: 8, isi: 5.4, v: 31, len: 45, sp: 1.6, r: 2.9, sudut: 'putar', j: 'besar', s: 'mbesar', price: 1500 },
  meriam460: { name: 'Meriam 460 mm', desc: 'Terbesar di dunia, paling lama diisi.', dmg: 152, n: 9, isi: 7, v: 29, len: 47, sp: 1.9, r: 3.3, sudut: 'putar', j: 'besar', s: 'mbesar', price: 2000 },
  roketmulti: { name: 'Peluncur roket', desc: 'Delapan roket melengkung, sebarannya lebar.', dmg: 58, n: 8, isi: 3.2, v: 26, len: 32, sp: 2.1, r: 2.3, sudut: 'bebas', j: 'roket', s: 'roket', price: 900 },
  rudalkecil: { name: 'Rudal ringan', desc: 'Satu per satu, tapi sedikit mengejar.', dmg: 178, n: 1, isi: 2.2, v: 25, len: 37, sp: 0.2, r: 2, sudut: 'bebas', j: 'rudal', turn: 1, s: 'rudal', price: 1200 },
  laser: { name: 'Laser tempur', desc: 'Seketika sampai, tak bisa dihindari. Jaraknya pendek.', dmg: 122, n: 1, isi: 1.3, len: 28, sudut: 'bebas', j: 'laser', langsung: 1, s: 'laser', price: 1600, c: 'ff4a3a' },
  tesla: { name: 'Meriam petir', desc: 'Sambaran yang meloncat ke dua sasaran lain.', dmg: 132, n: 1, isi: 1.55, len: 25, sudut: 'bebas', j: 'petir', langsung: 1, chain: 2, s: 'petir', price: 1500, c: '8fe9ff' },
  rel: { name: 'Meriam rel', desc: 'Peluru secepat kilat yang menembus.', dmg: 330, n: 1, isi: 3.5, len: 50, sudut: 'bebas', j: 'rel', langsung: 1, tembus: 1, s: 'rel', price: 2000, c: 'bfe6ff' },
};
for (const w of Object.values(SENJATA)) w.stat = [Math.round(w.dmg * w.n / w.isi / 22), Math.round(w.len / 5), Math.round(8.5 / (w.isi + 0.1))].map((v) => Math.max(1, Math.min(10, v)));
/** senjata yang masuk akal dipasang di kapal itu, menurut zamannya */
export const COCOK = { panah: [1, 2], cetbang: [1, 2, 3], bola: [1, 2, 3], dahlgren: [2, 3], geladak88: [3, 4, 5, 6], kanon40: [3, 4, 5, 6], kanon30: [4, 5, 6], meriam127: [3, 4, 5, 6], meriam130: [4, 5, 6], meriam305: [3, 4, 5], meriam380: [4, 5], meriam460: [4, 5], roketmulti: [4, 5, 6], rudalkecil: [5, 6], laser: [5, 6], tesla: [5, 6], rel: [5, 6] };
export const bisaPasang = (kapal, senjata) => KAPAL[kapal].gun === senjata || ((COCOK[senjata] || []).includes(KAPAL[kapal].era) && !(/meriam(305|380|460)/.test(senjata) && KAPAL[kapal].pj < 11));
