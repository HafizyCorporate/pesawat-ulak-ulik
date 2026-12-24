# Kapal Ulak-Ulik

Game perang kapal laut 5 lawan 5 untuk HP (Android dan iOS) dan browser. Tiga jalur, konvoi, benteng, pangkalan, dan 25 kapal perang dari zaman dayung sampai kapal siluman, masing-masing dengan jurusnya sendiri. Dibuat dengan Three.js dan dibungkus Capacitor. Kapal dan medan dimodelkan lewat skrip Blender, dengan cahaya path tracing yang disimpan ke lightmap supaya tetap ringan di HP.

## Coba sekarang

| Cara | Langkah |
| --- | --- |
| APK Android | `npm install && npm run android`, lalu `cd android && ./gradlew assembleDebug` (JDK 21 dan Android SDK 36). Hasilnya `android/app/build/outputs/apk/debug/app-debug.apk`. Workflow "APK Android" di tab **Actions** melakukan hal yang sama |
| Browser | `npm install` lalu `npm run dev` |
| Main bareng satu Wi-Fi | `npm run build && npm run server`, lalu buka alamat yang tampil dari tiap HP |
| iPhone | Butuh Mac: `npm run ios`, buka `ios/App/App.xcodeproj` di Xcode |

Butuh Node 22 ke atas. Perintah lain: `npm test` (kapal, medan, AI, online, dan suara).

## Isi game

- **Mode:** Perang Jalur (5 lawan 5, hancurkan pangkalan), Adu Armada, Semua Lawan Semua, Duel. Lawan AI punya tiga tingkat.
- **Medan:** Karang Rempah, Dermaga Hancur, Laut Beku, Malam Badai. Pulau dan reruntuhan bisa dipakai berlindung, dan kabut menyembunyikan kapal dari lawan sampai ia menembak.
- **Kapal:** 25 buah dalam enam zaman dan enam peran. Tiap kapal punya satu pasif, dua jurus, dan satu pamungkas yang terbuka di level 3. Bentuk dan ceritanya merujuk ke kapal sungguhan, sebagian besar namanya nama sendiri.
- **Tempo:** kapal punya bobot, jadi belok butuh waktu. Kapal hanya bergerak selama tuas digeser, dan mengerem begitu tuas dilepas. Semua meriam baru menembak penuh kalau lambung dihadapkan ke lawan. Peluru meriam melengkung dan torpedo bisa dihindari.
- **Aturan jalur:** benteng luar harus jatuh sebelum benteng dalam, lalu pangkalan. Tanpa konvoi kawan di dekatnya, bangunan hanya kena 40% luka.
- **Senjata:** 17 senjata utama (balista, cetbang, meriam lambung, meriam 460 mm, sampai laser dan meriam rel), ditambah lima bagian yang bisa ditingkatkan: meriam, rudal, umpan, zirah, mesin. Tiap kapal hanya bisa memasang senjata yang cocok.
- **Aksesoris:** 126 pilihan dalam 10 kelompok. Hanya mengubah tampilan, jadi online tetap adil.
- **Kamera:** taktis (dari atas), jauh, dekat, dan anjungan.
- **Bidikan:** musuh terdekat dibidik otomatis dan ditandai, dengan garis putus-putus ke tempat peluru jatuh. Meriam hanya menembak kalau tombolnya ditekan. Tembak otomatis bisa dinyalakan dari menu jeda.
- **Petunjuk:** satu kalimat pendek dan panah di air menunjukkan langkah berikutnya. Bisa dimatikan dari menu jeda.
- **Online:** kamar berkode sampai 10 pemain, sisa tempat diisi bot. Kalau tuan rumah keluar, pemain lain mengambil alih.

### Kendali

| | Layar sentuh | Stik (DualSense, Xbox) | Papan ketik |
| --- | --- | --- | --- |
| Arah | tuas kiri | stik kiri | WASD / panah |
| Tembak | ketuk untuk satu salvo, tahan untuk terus menembak | R2 | Spasi |
| Mesin penuh | tombol baling-baling | L2 | Shift |
| Jurus 1, 2, pamungkas | ketuk, atau tahan dan geser untuk membidik | kotak, segitiga, lingkaran | 1, 2, 3 |
| Ganti sasaran | tombol sasaran, atau ketuk kapalnya | R1 | Q |
| Rudal, umpan | tombol kecil | L1, silang | E, F |
| Peringkat kill, mati, assist | ketuk skor di atas | Share | Tab |
| Kamera, jeda | kanan atas | R3, Options | V, Esc |

## Sebelum rilis ke toko aplikasi

1. **Pembayaran masih mode tes**, tidak ada uang yang ditagih. Sambungkan Google Play Billing / StoreKit di `src/game/billing.js`, dan verifikasi pembelian di server.
2. **Server online** perlu di-hosting dengan TLS (`wss://`). Setelah itu matikan `cleartext` di `capacitor.config.json` dan `usesCleartextTraffic` di `AndroidManifest.xml`.
3. **Anti-curang:** server hanya meneruskan pesan dan tiap HP menghitung kapalnya sendiri. Cukup untuk main dengan teman, belum untuk pertandingan berhadiah.
4. **Lisensi suara:** sebagian besar rekaman efek berlisensi CC BY-SA 3.0, jadi daftar pembuatnya harus ikut dicantumkan. Lihat `LISENSI-SUARA.md`.
5. APK di atas adalah versi debug. Rilis butuh kunci tanda tangan sendiri.

## Struktur

| Folder | Isi |
| --- | --- |
| `src/sim` | Gerak kapal, meriam, torpedo, rudal, jurus, armada, AI. Tanpa grafis, jadi bisa dites di Node |
| `src/game` | Tampilan 3D, laut, efek, suara, jaringan, simpanan |
| `src/ui` | Menu, toko, dan tampilan saat bertanding |
| `server` | Server kamar online |
| `tools` | Skrip pembuat aset |

`src/sim/kapal.js` memuat kapal dan senjata, `src/sim/jurus.js` jurusnya, dan `src/sim/data.js` medan, mode, peningkatan, serta aksesoris.

### Membuat ulang aset

```sh
python -m venv bl && bl/bin/pip install bpy pillow scipy opencv-python-headless mido   # Python 3.13
bl/bin/python tools/blender/tekstur_laut.py kerja/texl
bl/bin/python tools/blender/langit.py kerja/hdr kerja/texl        # HDRI Poly Haven yang namanya tertulis di skrip itu
for f in kayu besi lain; do bl/bin/python tools/blender/kapal_$f.py kerja/kapal; done
node tools/build-assets.mjs kerja kapal && node tools/build-assets.mjs kerja tex
# tiap medan: karang, dermaga, beku, badai (angka: ukuran lightmap, sampel)
bl/bin/python tools/blender/laut_karang.py kerja/texl kerja/l_karang 4096 24
bl/bin/python tools/blender/lightmap.py kerja/l_karang/lm_raw.npy public/assets/maps/karang/lightmap.webp 82
node tools/build-assets.mjs kerja laut:karang=kerja/l_karang
# suara dan musik (butuh ffmpeg, fluidsynth, FluidR3_GM.sf2; sumber rekaman ada di LISENSI-SUARA.md)
python tools/suara.py kerja/sumber kerja/suara public/assets/suara
python tools/radio.py kerja/model kerja/awak public/assets/suara     # model VoxCPM2, tanpa GPU sekitar setengah jam
python tools/musik.py kerja/musik public/assets/musik
```

## Kredit

- Tekstur foto dan langit dari [Poly Haven](https://polyhaven.com) (CC0); namanya ada di `tools/blender/tekstur_laut.py` dan `tools/blender/langit.py`.
- Rekaman suara: lihat [LISENSI-SUARA.md](LISENSI-SUARA.md).
- Font Hanken Grotesk berlisensi OFL.
- Aset lain dibuat dari nol oleh skrip di `tools/`.
