# Pesawat Ulak-Ulik

Game perang pesawat 5 lawan 5 untuk HP (Android dan iOS) dan browser. Tiga jalur, tank, menara, markas, dan 25 pesawat dengan jurus masing-masing. Dibuat dengan Three.js dan dibungkus Capacitor. Medan dan pesawat dimodelkan lewat skrip Blender, dengan cahaya path tracing yang disimpan ke lightmap supaya tetap ringan di HP.

## Coba sekarang

| Cara | Langkah |
| --- | --- |
| APK Android | `npm install && npm run android`, lalu `cd android && ./gradlew assembleDebug` (JDK 21 dan Android SDK 36). Hasilnya `android/app/build/outputs/apk/debug/app-debug.apk`. Workflow "APK Android" di tab **Actions** melakukan hal yang sama |
| Browser | `npm install` lalu `npm run dev` |
| Main bareng satu Wi-Fi | `npm run build && npm run server`, lalu buka alamat yang tampil dari tiap HP |
| iPhone | Butuh Mac: `npm run ios`, buka `ios/App/App.xcodeproj` di Xcode |

Butuh Node 22 ke atas. Perintah lain: `npm test` (simulasi, AI, dan online), `npm run android` (sinkron ke proyek Android).

## Isi game

- **Mode:** Perang Jalur (5 lawan 5, hancurkan markas), Adu Regu (4 lawan 4), Bebas Tempur (8 pesawat), Duel. Lawan AI punya tiga tingkat.
- **Medan perang:** Kota Hancur, Garis Beku, Badai Gurun, Pelabuhan Malam. Bangunan bisa dipakai berlindung, dan awan asap (hijau di peta kecil) menyembunyikan pesawat dari lawan.
- **Pesawat:** 25 buah dari 1916 sampai sekarang, dalam enam peran. Tiap pesawat punya satu pasif, dua jurus, dan satu pamungkas yang terbuka di level 3. Bentuknya meniru gaya pesawat asli, namanya nama sendiri.
- **Aturan jalur:** menara luar harus jatuh sebelum menara dalam, lalu markas. Tanpa tank kawan di dekatnya, bangunan hanya kena 40% luka.
- **Senjata:** 10 senjata utama (senapan mesin sampai laser, plasma, petir, dan meriam rel), ditambah lima bagian yang bisa ditingkatkan: laras, rudal, suar, bodi, mesin.
- **Aksesoris:** 9 kelompok. Hanya mengubah tampilan, jadi online tetap adil.
- **Kamera:** taktis (dari atas), jauh, sedang, dekat, dan kokpit.
- **Auto lock dan tembak otomatis** bisa diatur di Setelan.
- **Online:** kamar berkode sampai 10 pemain, sisa tempat diisi bot. Kalau tuan rumah keluar, pemain lain mengambil alih.

### Kendali

| | Layar sentuh | Stik (DualSense, Xbox) | Papan ketik |
| --- | --- | --- | --- |
| Arah | tuas kiri | stik kiri | WASD / panah |
| Tembak, turbo | tombol merah, panah ganda | R2, L2 | Spasi, Shift |
| Jurus 1, 2, pamungkas | tombol jurus | kotak, segitiga, lingkaran atau R1 | 1, 2, 3 |
| Rudal, suar | tombol kecil | L1, silang | E, F |
| Kamera, papan skor, jeda | kanan atas | R3, Share, Options | V, Tab, Esc |

## Sebelum rilis ke toko aplikasi

1. **Pembayaran masih mode tes**, tidak ada uang yang ditagih. Sambungkan Google Play Billing / StoreKit di `src/game/billing.js`, dan verifikasi pembelian di server.
2. **Server online** perlu di-hosting dengan TLS (`wss://`). Setelah itu matikan `cleartext` di `capacitor.config.json` dan `usesCleartextTraffic` di `AndroidManifest.xml`.
3. **Anti-curang:** server hanya meneruskan pesan dan tiap HP menghitung pesawatnya sendiri. Cukup untuk main dengan teman, belum untuk pertandingan berhadiah.
4. APK di atas adalah versi debug. Rilis butuh kunci tanda tangan sendiri.

## Struktur

| Folder | Isi |
| --- | --- |
| `src/sim` | Fisika, senjata, rudal, AI. Tanpa grafis, jadi bisa dites di Node |
| `src/game` | Tampilan 3D, efek, suara, jaringan, simpanan |
| `src/ui` | Menu dan toko |
| `server` | Server kamar online |
| `tools` | Skrip pembuat aset |

### Membuat ulang aset

```sh
python -m venv bl && bl/bin/pip install bpy pillow scipy opencv-python-headless mido   # Python 3.13
bl/bin/python tools/blender/tekstur_perang.py kerja/texp
bl/bin/python tools/blender/langit.py kerja/hdr kerja/texp        # HDRI Poly Haven yang namanya tertulis di skrip itu
bl/bin/python tools/blender/build_jets.py kerja/final
node tools/build-assets.mjs kerja jets && node tools/build-assets.mjs kerja tex
# tiap medan: kota, salju, gurun, pelabuhan (angka: ukuran lightmap, sampel)
bl/bin/python tools/blender/arena_kota.py kerja/texp kerja/ar_kota 4096 24
bl/bin/python tools/blender/lightmap.py kerja/ar_kota/lm_raw.npy public/assets/maps/kota/lightmap.webp 82
node tools/build-assets.mjs kerja arena:kota=kerja/ar_kota
# suara perang dan musik (butuh fluidsynth, FluidR3_GM.sf2, ffmpeg)
python tools/suara.py kerja/suara public/assets/suara
python tools/musik.py kerja/musik public/assets/musik
```

`src/sim/heroes.js` memuat pesawat dan senjata, `src/sim/skill.js` jurusnya, dan `src/sim/data.js` medan, mode, peningkatan, serta aksesoris.

## Kredit

- Tekstur foto dan langit dari [Poly Haven](https://polyhaven.com) (CC0); namanya ada di `tools/blender/tekstur_perang.py` dan `tools/blender/langit.py`.
- Musik dibunyikan dengan soundfont FluidR3 GM (lisensi MIT) oleh Frank Wen.
- Font Hanken Grotesk berlisensi OFL.
- Ikon dan splash dibuat oleh `tools/ikon.py`. Aset lain dibuat dari nol oleh skrip di `tools/`.
