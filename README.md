# Pesawat Ulak-Ulik

Game tempur pesawat mainan di kamar anak, untuk HP (Android dan iOS) dan browser. Dibuat dengan Three.js dan dibungkus Capacitor. Kamar dan pesawat dimodelkan lewat skrip Blender, dengan cahaya path tracing yang disimpan ke lightmap supaya tetap ringan di HP.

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
- **Pesawat:** Elang (gaya F-16), Garuda (gaya Rafale), Rajawali (gaya Su-35), Siluman (gaya F-22).
- **Senjata:** mulai dari kanon biasa. Rudal pengunci dan flare dibuka memakai koin hasil bertempur.
- **Aksesoris berbayar:** cat, kanopi, pod dan tangki, asap, gambar hidung. Hanya mengubah tampilan, jadi online tetap adil.
- **Online:** kamar berkode sampai 6 pemain, sisa tempat diisi bot. Kalau tuan rumah keluar, pemain lain mengambil alih bot.

Kontrol komputer: WASD arah, Spasi tembak, Shift dorong, E rudal, F flare.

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
python -m venv bl && bl/bin/pip install bpy pillow scipy opencv-python-headless   # Python 3.13
bl/bin/python tools/blender/textures.py kerja/tex
bl/bin/python tools/blender/photo_textures.py kerja/tex
bl/bin/python tools/blender/build_jets.py kerja/jets
bl/bin/python tools/blender/build_room.py kerja/tex kerja/roomfull 4096 32
bl/bin/python tools/blender/lightmap.py kerja/roomfull/lm_raw.npy public/assets/lightmap.webp
node tools/build-assets.mjs kerja
```

Pemandangan luar jendela (`outside.py`) memakai HDRI "park" dari paket `@pmndrs/assets` (CC0). Tekstur lantai, kayu birch, dan kain berasal dari [Poly Haven](https://polyhaven.com) (CC0): `wood_floor`, `oak_veneer_01`, `rough_linen`. Ikon dan splash dibuat oleh `tools/ikon.py`. Aset lain dibuat dari nol oleh skrip di `tools/`. Font Saira berlisensi OFL.
