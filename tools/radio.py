"""Suara awak kapal: dua tokoh (kapten dan petugas radio) yang diucapkan model VoxCPM2 (Apache-2.0), lalu sentuhan tipis pengeras suara anjungan.
python radio.py <folder_model> <folder_kerja> <folder_keluar> [jumlah_ucapan] [r_nama,... yang direkam satu kali lagi]
<folder_model> berisi vox/ (openbmb/VoxCPM2) dan whis/ (openai/whisper-small, untuk memeriksa ucapannya jelas). Butuh torch, voxcpm, transformers, librosa, ffmpeg.
Suara kedua tokoh dibuat dari uraian tertulis, tidak meniru orang sungguhan. Berhenti di tengah jalan tidak apa-apa: ucapan yang sudah jadi dipakai lagi."""
import sys, os, re, glob, json, subprocess, difflib, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
M, W, OUT = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 2; LAGI = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else set(); SR = 44100; os.makedirs(W, exist_ok=True)
def lp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), output='sos'), x)
def hp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), 'high', output='sos'), x)
TOKOH = dict(k=(1, 'A very deep, low-pitched adult male voice, relaxed bass baritone, warm and slightly hoarse, talking quietly', 'Saya kapten kapal ini. Sudah dua puluh tahun saya di laut, dan saya belum pernah kehilangan awak.'),
    r=(4, 'A young adult man, low baritone voice, calm and clear, talking quietly', 'Saya petugas radio di kapal ini. Semua pesan dari armada lewat ke saya dulu, baru ke anjungan.'))
TEGAS, GENTING, BANGGA, BERAT = 'firm, confident, steady pace, deep voice, not shouting', 'urgent and tense, deep voice, clear', 'satisfied, proud, smiling, deep voice', 'heavy, tired, serious, low voice'
KATA = dict(   # kunci: tokoh, gaya, ucapan
    mulai=('k', TEGAS, 'Semua awak, ke pos tempur! Kawal konvoi, hancurkan pangkalan musuh!', 'Oke, dengar semua. Mesin siap, meriam siap. Ayo berangkat!', 'Angkat jangkar! Armada, maju perlahan!'),
    rudal=('r', GENTING, 'Rudal datang! Lepas umpan, cepat!', 'Awas, ada rudal ke arah kita!'), kiriman=('r', TEGAS, 'Ada peti emas di tengah laut. Rebut duluan!', 'Kapten, peti emasnya muncul. Jangan sampai keduluan!'),
    harta=('r', GENTING, 'Kapal harta terlihat! Tenggelamkan, ambil isinya!',), hartakita=('k', BANGGA, 'Kapal harta milik kita! Bala bantuan sudah di jalan.'), hartalawan=('k', BERAT, 'Kapal hartanya direbut musuh. Hati-hati, mereka jadi lebih kuat.'),
    ulti=('r', TEGAS, 'Jurus pamungkas siap, Kapten!', 'Pamungkas siap. Tinggal tunggu perintah.'), serbu=('k', TEGAS, 'Bentengnya sudah terbuka. Serbu sekarang!', 'Jalannya terbuka! Maju, maju, maju!'),
    markaskita=('r', GENTING, 'Pangkalan kita diserang! Cepat kembali!', 'Kapten, pangkalan kita ditembaki!'), menarakita=('r', BERAT, 'Satu benteng kita jatuh.', 'Kapten, kita kehilangan satu benteng.'), menara=('k', BANGGA, 'Benteng musuh hancur! Bagus sekali!', 'Nah, runtuh juga. Lanjut ke benteng berikutnya!'),
    rontok=('k', BERAT, 'Kapal kita tenggelam. Tenang, kita kirim yang baru.', 'Kita kena! Tinggalkan kapal!'), pertama=('k', BANGGA, 'Tenggelam! Itu yang pertama.'), jatuh1=('k', BANGGA, 'Kapal musuh tenggelam!', 'Kena telak! Musuh karam!', 'Satu lagi ke dasar laut.'), jatuh2=('k', BANGGA, 'Dua kapal sekaligus!', 'Dua kapal, berturut-turut!'), jatuh3=('r', BANGGA, 'Tiga kapal! Luar biasa, Kapten!'), jatuh4=('r', BANGGA, 'Penguasa lautan! Tidak ada yang bisa menahan kita!'),
    teman=('r', BERAT, 'Kapal teman tenggelam.', 'Satu kawan kita karam.'), menang=('k', BANGGA, 'Pangkalan musuh hancur. Kita menang! Kerja bagus, semuanya!'), kalah=('k', BERAT, 'Pangkalan kita jatuh. Semua kapal, mundur.'))
import torch, librosa; torch.set_num_threads(os.cpu_count()); vox = None
def ucap(teks, seed, keluar, **k):
    global vox
    if os.path.isfile(keluar): return
    if vox is None: from voxcpm import VoxCPM; vox = VoxCPM.from_pretrained(M + '/vox', load_denoiser=False, optimize=False, device='cpu', local_files_only=True)
    torch.manual_seed(seed); w = vox.generate(text=teks, cfg_value=2., inference_timesteps=10, **k); sf.write(keluar + '.wav', w, vox.tts_model.sample_rate); os.replace(keluar + '.wav', keluar); print('ucap', os.path.basename(keluar), round(len(w) / vox.tts_model.sample_rate, 1), flush=True)
nm = lambda k, i: f'r_{k}{i + 1}' if not k[-1].isdigit() else f'r_{k}_{i + 1}'
for t, (s, d, x) in TOKOH.items(): ucap(f'({d}){x}', s, f'{W}/tokoh_{t}.wav')
for n in range(N + bool(LAGI)):
    for k, (t, g, *L) in KATA.items():
        for i, x in enumerate(L):
            if n < N or nm(k, i) in LAGI: ucap(f'({g})' + (x if g in (GENTING, BANGGA) and n % 2 == 0 else x.replace('!', '.')), 100 * n + 11, f'{W}/{nm(k, i)}.{n}.wav', reference_wav_path=f'{W}/tokoh_{t}.wav')
vox = None; from transformers import WhisperForConditionalGeneration as WG, WhisperProcessor as WP; P, Q = WP.from_pretrained(M + '/whis', local_files_only=True), WG.from_pretrained(M + '/whis', local_files_only=True).eval()
bersih = lambda s: re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')).replace('konvoy', 'konvoi').replace('post ', 'pos ')
def nilai(f, teks, g0):   # kejelasan (mesin pendengar menangkap kata yang sama) dan hidupnya nada
    x, sr = sf.read(f); y = librosa.resample(x.astype(np.float32), orig_sr=sr, target_sr=16000)
    with torch.no_grad(): h = P.batch_decode(Q.generate(P(y, sampling_rate=16000, return_tensors='pt').input_features, language='id', task='transcribe', max_new_tokens=60), skip_special_tokens=True)[0].strip()
    f0, v, _ = librosa.pyin(y, fmin=60, fmax=420, sr=16000, frame_length=1024); f0 = f0[v & ~np.isnan(f0)]; g = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 5 else 0; c = difflib.SequenceMatcher(None, bersih(teks), bersih(h)).ratio()
    pj = len(y) / 16000 / (len(teks) / 14 + .3); return c * 3 + min(g, 4) * .12 - max(0, pj - 1.7) - max(0, .8 - pj) * 2 - max(0, np.median(f0) - (400 if g0 == GENTING else 190)) / 120 if len(f0) else -9, c, g, float(np.median(f0)) if len(f0) else 0, h, x, sr
def rapi(x, sr): e = np.nonzero(np.abs(x) > .02 * np.abs(x).max())[0]; x = x[max(0, e[0] - 500):e[-1] + 2600]; return resample_poly(x.astype(float), 441, sr // 100) if sr != SR else x
def anjungan(x): # penyaring pengeras suara ringan + pantulan ruang kecil, tetap suara orang
    x = hp(x, 95); x = x / np.abs(x).max(); n = 1764; env = np.sqrt(np.convolve(x * x, np.ones(n) / n, 'same')) + 1e-4; x = x * np.minimum(2.6, (.18 / env) ** .35); x = x / np.abs(x).max(); x = np.tanh((x + .15 * hp(x, 2200)) * 1.35); y = lp(x, 3600); o = np.zeros(len(x) + 9000); o[:len(x)] = x
    for d, k in ((.011, .12), (.019, .09), (.031, .07), (.047, .045), (.071, .03)): i = int(d * SR); o[i:i + len(y)] += y * k
    return o
T, A, at = {}, [np.zeros(int(.1 * SR))], .1; A[0][int(.05 * SR):int(.05 * SR) + 40] = .95
for k, (t, g, *L) in KATA.items():
    for i, x in enumerate(L):
        b = max((nilai(f, x, g) for f in sorted(glob.glob(f'{W}/{nm(k, i)}.[0-9].wav'))), key=lambda r: r[0]); y = anjungan(rapi(b[5], b[6])); y = y / np.abs(y).max() * .9; T[nm(k, i)] = [round(at, 4), round(len(y) / SR, 4)]; A += [y, np.zeros(int(.06 * SR))]; at += len(y) / SR + int(.06 * SR) / SR
        print(nm(k, i), t, f'{len(y) / SR:.1f} dtk, jelas {b[1]:.2f}, nada {b[3]:.0f} Hz ±{b[2]:.1f} | {b[4]}', flush=True)
sf.write(f'{W}/radio.wav', np.concatenate(A), SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/radio.wav', '-b:a', '96k', f'{OUT}/radio.mp3'], check=True); json.dump(dict(tanda=.05, s=T), open(f'{OUT}/radio.json', 'w')); print(round(at, 1), 'dtk', os.path.getsize(f'{OUT}/radio.mp3') // 1024, 'KB')
