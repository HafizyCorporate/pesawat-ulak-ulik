"""Suara awak kapal: suara saraf (neural) Indonesia, lalu sentuhan tipis pengeras suara anjungan.
python radio.py <folder_model_piper> <folder_kerja> <folder_keluar>
Model: rhasspy/piper-voices id_ID-news_tts-medium, dijalankan sherpa-onnx."""
import sys, os, json, subprocess, numpy as np, sherpa_onnx, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
M, W, OUT = sys.argv[1:4]; SR = 44100; os.makedirs(W, exist_ok=True)
def lp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), output='sos'), x)
def hp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), 'high', output='sos'), x)
KATA = dict(
    mulai=['Semua awak, ke pos tempur! Kawal konvoi, dan hancurkan pangkalan musuh.', 'Mesin siap, meriam siap. Ayo berangkat, Kapten!', 'Kapten di anjungan. Armada, maju!'],
    rudal=['Rudal datang! Lepas umpan!', 'Awas, ada rudal ke arah kita!'], kiriman=['Peti emas muncul di tengah laut. Rebut duluan!', 'Ada peti emas. Jangan sampai keduluan!'],
    harta=['Kapal harta terlihat! Tenggelamkan, dan rebut isinya.'], hartakita=['Kapal harta milik kita! Bala bantuan segera datang.'], hartalawan=['Kapal hartanya direbut musuh. Hati-hati, mereka jadi lebih kuat.'],
    ulti=['Jurus pamungkas siap, Kapten!', 'Pamungkas siap. Tinggal tunggu perintah!'], serbu=['Bentengnya terbuka. Serbu sekarang!', 'Jalannya sudah terbuka. Maju, maju!'],
    markaskita=['Pangkalan kita diserang! Cepat kembali!', 'Kapten, pangkalan kita ditembaki!'], menarakita=['Satu benteng kita jatuh.', 'Kita kehilangan satu benteng!'], menara=['Benteng musuh hancur! Bagus sekali.', 'Satu benteng musuh sudah runtuh!'],
    rontok=['Kapal kita tenggelam. Tenang, kita kirim yang baru.', 'Kita kena! Tinggalkan kapal!'], pertama=['Tenggelam! Itu yang pertama.'], jatuh1=['Kapal musuh tenggelam!', 'Kena telak! Musuh karam.', 'Satu lagi ke dasar laut.'], jatuh2=['Dua kapal sekaligus!', 'Dua kapal, beruntun!'], jatuh3=['Tiga kapal! Luar biasa, Kapten!'], jatuh4=['Penguasa lautan! Tidak ada yang bisa menahan kita!'],
    teman=['Kapal teman tenggelam.', 'Satu kawan kita karam.'], menang=['Pangkalan musuh hancur. Kita menang, Kapten!'], kalah=['Pangkalan kita jatuh. Armada, mundur.'])
V = f'{M}/'; K = lambda ls: sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=V + 'id_ID-news_tts-medium.onnx', tokens=V + 'tokens.txt', data_dir=V + 'espeak-ng-data', noise_scale=.72, noise_scale_w=.95, length_scale=ls), num_threads=4)))
def rapi(x, sr):
    e = np.nonzero(np.abs(x) > .02 * np.abs(x).max())[0]; x = x[max(0, e[0] - 400):e[-1] + 1200]; return resample_poly(x.astype(float), 44100, sr)
def anjungan(x): # penyaring pengeras suara ringan + pantulan ruang kecil, tetap suara orang
    x = hp(x, 140); x = x / np.abs(x).max(); n = 1764; env = np.sqrt(np.convolve(x * x, np.ones(n) / n, 'same')) + 1e-4; x = x * np.minimum(3.2, (.16 / env) ** .45); x = x / np.abs(x).max(); x = x + .22 * hp(x, 2200); x = np.tanh(x * 1.5); y = lp(x, 3800); o = np.zeros(len(x) + 9000)
    o[:len(x)] = x
    for d, k in ((.011, .16), (.019, .12), (.031, .09), (.047, .06), (.071, .035)): i = int(d * 44100); o[i:i + len(y)] += y * k
    return o
T = {}; A = [np.zeros(int(.1 * SR))]; A[0][int(.05 * SR):int(.05 * SR) + 40] = .95; at = .1; tts = {ls: K(ls) for ls in (.92, 1.)}
for k, L in KATA.items():
    for i, kata in enumerate(L):
        best = None
        for coba in range(3): # tiga ucapan, ambil yang nadanya paling hidup
            r = tts[1. if k in ('mulai', 'kalah', 'rontok', 'harta') else .92].generate(kata); x = rapi(np.array(r.samples, dtype=np.float32).reshape(-1), int(r.sample_rate)); f = []
            for j in range(0, len(x) - 2048, 1024):
                w = x[j:j + 2048] * np.hanning(2048)
                if np.abs(w).max() < .08: continue
                c = np.fft.irfft(np.abs(np.fft.rfft(w, 4096)) ** 2); lo, hi = SR // 380, SR // 110; q = lo + c[lo:hi].argmax()
                if c[q] > .4 * c[0]: f.append(12 * np.log2(SR / q / 200))
            v = np.std(f) if len(f) > 5 else 0
            if best is None or v > best[0]: best = (v, x)
        x = anjungan(best[1]); x = x / np.abs(x).max() * .9; T[f'r_{k}{i + 1}' if not k[-1].isdigit() else f'r_{k}_{i + 1}'] = [round(at, 4), round(len(x) / SR, 4)]; print(k, i + 1, round(len(x) / SR, 2), 'dtk, naik-turun nada', round(best[0], 1)); A += [x, np.zeros(int(.06 * SR))]; at += len(x) / SR + int(.06 * SR) / SR
sf.write(f'{W}/radio.wav', np.concatenate(A), SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/radio.wav', '-b:a', '80k', f'{OUT}/radio.mp3'], check=True); json.dump(dict(tanda=.05, s=T), open(f'{OUT}/radio.json', 'w')); print(round(at, 1), 'dtk', os.path.getsize(f'{OUT}/radio.mp3') // 1024, 'KB')
