# Ulak-Ulik

Aplikasi tanya jawab AI (Claude) yang memakai kunci API milikmu sendiri. Bisa dibuka di laptop dan HP.

## Cara menjalankan

Butuh [Node.js](https://nodejs.org) 20.12 atau lebih baru.

1. Pasang:
   ```bash
   npm install
   cp .env.example .env
   ```
2. Buat kunci di https://platform.claude.com/settings/keys, lalu isi di file `.env`:
   ```
   ANTHROPIC_API_KEY=kunci-kamu
   ```
3. Jalankan, lalu buka http://127.0.0.1:3000:
   ```bash
   npm start
   ```

## Dibuka dari HP atau orang lain

Isi di `.env`, lalu jalankan ulang:

```
HOST=0.0.0.0
APP_PASSWORD=kata-sandi-yang-panjang
```

Dari HP di Wi-Fi yang sama, buka `http://ALAMAT-IP-KOMPUTER:3000`. Kalau dipasang di internet, pakai HTTPS supaya kata sandinya tidak terbaca di jaringan.

## Kunci dan biaya

- Kunci hanya dibaca server dari `.env`. File itu tidak ikut ke Git dan kuncinya tidak pernah dikirim ke browser.
- Setiap pertanyaan memotong saldo API pemilik kunci, termasuk pertanyaan dari orang yang kamu beri kata sandi. Pasang batas pemakaian di Claude Console.
- Model diatur lewat `MODEL` di `.env`. Harga per 1 juta token (Desember 2026):

  | MODEL | Masuk | Keluar |
  |---|---|---|
  | `claude-opus-5-6` (bawaan) | $4 | $20 |
  | `claude-sonnet-5-6` | $2 | $10 |
  | `claude-haiku-5-5` | mulai $0,10 | mulai $0,50 |

- Riwayat obrolan tersimpan di browser masing-masing perangkat. Isi obrolan dikirim ke API Claude untuk dijawab.

## Tes

```bash
npm test
```

Tes memakai API tiruan, jadi tidak memotong saldo.
