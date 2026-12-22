# Pesawat Ulak-Ulik

Game tempur pesawat mainan di dalam rumah, untuk HP (Android dan iOS) dan browser. Dibuat dengan Three.js dan dibungkus Capacitor. Ruangan dan pesawat dimodelkan lewat skrip Blender, dengan cahaya path tracing yang disimpan ke lightmap supaya tetap ringan di HP.

## Coba sekarang

| Cara | Langkah |
| --- | --- |
| APK Android | `npm install && npm run android`, lalu `cd android && ./gradlew assembleDebug` (JDK 21 dan Android SDK 36). Hasilnya `android/app/build/outputs/apk/debug/app-debug.apk`. Workflow "APK Android" di tab **Actions** melakukan hal yang sama |
| Browser | `npm install` lalu `npm run dev` |
| Main bareng satu Wi-Fi | `npm run build && npm run server`, lalu buka alamat yang tampil dari tiap HP |
| iPhone | Butuh Mac: `npm run ios`, buka `ios/App/App.xcodeproj` di Xcode |

Butuh Node 22 ke atas. Perintah lain: `npm test` (simulasi, AI, dan online), `npm run android` (sinkron ke proyek Android).

## Isi game

- **Mode:** duel, bebas tempur (5 pesawat), tim 3 lawan 3. Lawan AI punya tiga tingkat.
- **Arena:** kamar anak, kamar mandi, dapur, ruang keluarga (malam), garasi. Semua benda di dalamnya bisa ditabrak.
- **Pesawat:** 10 buah. Jet: Elang (gaya F-16), Garuda (Rafale), Rajawali (Su-35), Siluman (F-22), Badak (A-10). Baling-baling: Capung (biplane), Cocor Merah (P-51), Tukan (Super Tucano), Kilat Kembar (P-38). Helikopter: Belalang (Apache).
- **Auto lock:** lawan yang terlihat di depan otomatis dikunci dan peluru mengejar titik di depannya. Bisa dibuat ringan atau dimatikan. Tembak otomatis ada di Setelan (bawaan: mati).
- **Kamera:** jauh, sedang, dekat, dan kokpit dengan jam serta radar yang hidup.
- **Senjata:** mulai dari kanon biasa. Rudal pengunci dan flare dibuka memakai koin hasil bertempur.
- **Aksesoris berbayar:** 8 kelompok (tembakan laser/plasma/api, cat, ledakan, lampu, kanopi, pod, asap, gambar hidung). Hanya mengubah tampilan, jadi online tetap adil.
- **Musik:** tiga lagu pertempuran, lagu menu, dan penutup menang/kalah, digubah di `tools/musik.py`.
- **Online:** kamar berkode sampai 6 pemain, sisa tempat diisi bot. Kalau tuan rumah keluar, pemain lain mengambil alih bot.

Kontrol komputer: WASD arah, Spasi tembak, Shift dorong, E rudal, F flare, V kamera.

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
bl/bin/python tools/blender/textures.py kerja/tex
bl/bin/python tools/blender/photo_textures.py kerja/tex
bl/bin/python tools/blender/textures_arena.py kerja/tex
bl/bin/python tools/blender/build_jets.py kerja/jets
node tools/build-assets.mjs kerja jets && node tools/build-assets.mjs kerja tex
# tiap arena: room (kamar anak), mandi, dapur, keluarga, garasi
bl/bin/python tools/blender/build_mandi.py kerja/tex kerja/bk_mandi 4096 24
bl/bin/python tools/blender/lightmap.py kerja/bk_mandi/lm_raw.npy public/assets/maps/mandi/lightmap.webp 84
node tools/build-assets.mjs kerja arena:mandi=kerja/bk_mandi
# musik (butuh fluidsynth, FluidR3_GM.sf2, ffmpeg)
python tools/musik.py kerja/musik public/assets/musik
```

`src/sim/data.js` memuat daftar arena, pesawat, dan aksesoris.

## Kredit

- Tekstur foto dari [Poly Haven](https://polyhaven.com) (CC0); daftar namanya ada di `tools/blender/photo_textures.py` dan `tools/blender/textures_arena.py`.
- Pemandangan luar jendela memakai HDRI "park" dari paket `@pmndrs/assets` (CC0) dan HDRI Poly Haven (CC0).
- Musik dibunyikan dengan soundfont FluidR3 GM (lisensi MIT) oleh Frank Wen.
- Font Saira berlisensi OFL.
- Ikon dan splash dibuat oleh `tools/ikon.py`. Aset lain dibuat dari nol oleh skrip di `tools/`.
