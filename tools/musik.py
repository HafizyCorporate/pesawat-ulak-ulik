"""Musik latar: digubah di sini (MIDI), dibunyikan FluidSynth + FluidR3_GM (lisensi MIT) -> mp3.
python musik.py <folder_kerja> <folder_keluar>    Tiap lagu berulang mulus: dirender 2 putaran, diambil putaran kedua."""
import sys, os, subprocess, random, mido
W, OUT = sys.argv[1], sys.argv[2]; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True); SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; TB = 480
N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def nt(s): return 12 * (int(s[-1]) + 1) + N[s[0]] + s.count('#') - s.count('b')
Q = {'': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), 'sus': (0, 5, 7)}
def ch(s): r = s[:2] if len(s) > 1 and s[1] in '#b' else s[:1]; return nt(r + '0') % 12, Q[s[len(r):]]
class Song:
    def __init__(s, bpm, bars, chords): s.bpm, s.bars, s.L = bpm, bars, bars * 4; s.ch = [chords[i % len(chords)] for i in range(bars)]; s.ev = []; s.prog = {}; s.r = random.Random(4)
    def inst(s, c, prog, vol, pan=64, rev=70): s.prog[c] = (prog, vol, pan, rev)
    def n(s, c, t, d, p, v): s.ev.append((c, t + s.r.uniform(0, .012), d, p, max(1, min(127, int(v + s.r.uniform(-5, 5))))))
    def mel(s, c, bar, txt, v=95, oc=0, gap=.94):
        t = bar * 4
        for w in txt.split():
            a, d = w.split(':'); d = float(d)
            if a != '-': [s.n(c, t, d * gap, nt(q) + 12 * oc, v + (7 if t % 4 == 0 else 0)) for q in a.split('+')]
            t += d
    def pad(s, c, a, b, base, v, inv=0):
        for i in range(a, b): r, q = ch(s.ch[i]); [s.n(c, i * 4, 3.96, base + (r + k - base) % 12 + 0, v) for k in q]
    def bass(s, c, a, b, base, pat, v):
        for i in range(a, b): r, q = ch(s.ch[i]); [s.n(c, i * 4 + t, d, base + (r - base) % 12 + o, v * k) for t, d, o, k in pat]
    def arp(s, c, a, b, base, step, pat, v, acc=(0,)):
        for i in range(a, b):
            r, q = ch(s.ch[i]); root = base + (r - base) % 12; P = [root, root + q[1], root + q[2], root + 12, root + 12 + q[1]]
            for k in range(int(4 / step)): s.n(c, i * 4 + k * step, step * .62, P[pat[k % len(pat)]], v + (20 if k % len(pat) in acc else 0))
    def drum(s, a, b, hits, c=9):
        for i in range(a, b): [s.n(c, i * 4 + t, .2, p, v) for p, t, v in hits]
    def roll(s, bar, beat, n, p, v0, v1, step=.125, c=9): [s.n(c, bar * 4 + beat + k * step, .1, p, v0 + (v1 - v0) * k / n) for k in range(n)]
    def save(s, name, loop=True, kb=112, tail=0):
        f = mido.MidiFile(ticks_per_beat=TB); tr = mido.MidiTrack(); f.tracks.append(tr); ev = [(0, 0, mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(s.bpm)))]
        for c, (p, vol, pan, rev) in s.prog.items(): ev += [(0, 1, mido.Message('program_change', channel=c, program=p)), (0, 1, mido.Message('control_change', channel=c, control=7, value=vol)), (0, 1, mido.Message('control_change', channel=c, control=10, value=pan)), (0, 1, mido.Message('control_change', channel=c, control=91, value=rev))]
        for k in range(3 if loop else 1):
            for c, t, d, p, v in s.ev:
                if k == 2 and t > 2: continue
                a = int((t + k * s.L) * TB); ev += [(a, 3, mido.Message('note_on', channel=c, note=p, velocity=v)), (a + max(20, int(d * TB)), 2, mido.Message('note_off', channel=c, note=p))]
        ev.sort(key=lambda e: (e[0], e[1])); t = 0
        for a, _, m in ev: tr.append(m.copy(time=a - t)); t = a
        f.save(f'{W}/{name}.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '.55', '-R', '1', '-o', 'synth.reverb.room-size=.72', '-o', 'synth.reverb.level=.55', '-o', 'synth.polyphony=512', '-r', '44100', '-F', f'{W}/{name}.wav', SF, f'{W}/{name}.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sec = s.L * 60 / s.bpm; cut = ['-ss', f'{sec - .1:.4f}', '-t', f'{sec + .3:.4f}'] if loop else ['-t', f'{sec + tail:.3f}']
        fil = 'acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=2,equalizer=f=70:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1:g=1.5,loudnorm=I=-16:TP=-1.5:LRA=9' + ('' if loop else f',afade=t=out:st={sec + tail - 1.2:.2f}:d=1.2')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/{name}.wav', *cut, '-af', fil, '-ar', '44100', '-b:a', f'{kb}k', f'{OUT}/{name}.mp3'], check=True); print(name, f'{sec:.4f} dtk', os.path.getsize(f'{OUT}/{name}.mp3') // 1024, 'KB', flush=True)
def orkes(s): s.inst(0, 48, 92, 50); s.inst(1, 61, 100, 74); s.inst(2, 60, 96, 40); s.inst(3, 43, 105, 64); s.inst(4, 52, 78, 64, 90); s.inst(5, 47, 112, 64); s.inst(6, 116, 118, 64); s.inst(7, 44, 74, 84); s.inst(8, 57, 92, 88); s.inst(9, 48, 100, 64); s.inst(10, 72, 66, 54); s.inst(11, 45, 88, 44)
MARS = [(38, 0, 92), (38, .75, 55), (38, 1, 80), (38, 1.5, 58), (38, 1.75, 58), (38, 2, 92), (38, 2.75, 55), (38, 3, 80), (38, 3.25, 50), (38, 3.5, 62), (38, 3.75, 66), (36, 0, 100), (36, 2, 92)]
TAIKO = [(45, 0, 118), (45, .75, 78), (45, 1.5, 98), (45, 2, 112), (45, 2.75, 78), (45, 3, 92), (45, 3.5, 88)]
def taiko(s, a, b, h=TAIKO): s.drum(a, b, h, 6)
# 1. Serbu: mars cepat, d minor
s = Song(134, 32, 'Dm Dm Bb C Dm F Gm A Dm Dm Bb C Dm Bb Gm A F C Dm Bb F C Gm A Dm Dm Bb C Dm Bb A A'.split()); orkes(s)
s.arp(0, 0, 32, 50, .5, [0, 0, 2, 0, 3, 0, 2, 1], 74, (0, 4)); s.arp(3, 0, 32, 38, .5, [0, 0, 0, 0, 2, 0, 0, 0], 80, (0, 3, 6)); s.arp(11, 8, 32, 62, .25, [0, 2, 3, 2, 4, 2, 3, 2], 52, (0, 4)); taiko(s, 0, 32); s.drum(4, 32, MARS)
T1 = 'D4:1.5 E4:.5 F4:1 A4:1 G4:1.5 F4:.5 E4:1 D4:1 Bb3:1.5 D4:.5 F4:1 Bb4:1 A4:2 G4:1 E4:1 D4:1.5 E4:.5 F4:1 A4:1 C5:1.5 Bb4:.5 A4:1 F4:1 G4:1.5 A4:.5 Bb4:1 G4:1 A4:3 -:1'
s.mel(2, 0, T1, 84); s.mel(1, 8, T1.replace('C5:1.5', 'D5:1.5'), 104); s.mel(8, 8, T1, 82, -1)
T2 = 'C5:2 A4:1 F4:1 G4:2 E4:1 C4:1 D4:1.5 F4:.5 A4:1 D5:1 Bb4:3 C5:1 C5:2 A4:1 C5:1 E5:1.5 D5:.5 C5:1 G4:1 Bb4:1.5 A4:.5 G4:1 D5:1 C#5:3 A4:1'
s.mel(0, 16, T2, 96, 1); s.mel(2, 16, T2, 96); s.pad(4, 16, 24, 60, 74); s.mel(10, 16, T2, 62, 1)
T3 = 'D5:1 D5:.5 D5:.5 F5:1 E5:.5 D5:.5 A4:2 D5:1 E5:1 F5:1.5 E5:.5 D5:1 Bb4:1 C5:2 E5:2 D5:1 D5:.5 D5:.5 F5:1 E5:.5 D5:.5 F5:1.5 G5:.5 F5:1 D5:1 E5:1 E5:.5 E5:.5 C#5:1 A4:1 A4:1 A4:.5 A4:.5 C#5:1 E5:1'
s.mel(1, 24, T3, 108); s.mel(8, 24, T3, 90, -1); s.pad(4, 24, 32, 60, 86); s.pad(7, 0, 32, 57, 48)
for b in (0, 8, 16, 24): s.n(9, b * 4, 1, 49, 112); s.n(5, b * 4, 2, 38, 118)
for b in (7, 15, 23, 31): s.roll(b, 2, 16, 38, 40, 108); s.roll(b, 2, 8, 41, 60, 120, .25, 5)
s.save('perang1')
# 2. Kejar: pengejaran, e minor, aksen 3+3+2
s = Song(152, 36, 'Em Em C D Em Em Am B Em Em C D Em G Am B C D Em Em C D B B Am Em C G Am Em B B Em C D B'.split()); orkes(s); s.inst(12, 38, 80, 64, 10); s.inst(13, 30, 46, 96, 40)
s.arp(0, 0, 36, 52, .25, [0, 0, 3, 0, 0, 3, 0, 2, 0, 0, 3, 0, 0, 3, 2, 1], 60, (0, 3, 6, 8, 11, 14)); s.arp(3, 0, 36, 40, .5, [0, 0, 0, 0, 0, 0, 2, 3], 84, (0, 3, 6)); s.arp(12, 8, 36, 28, .25, [0, 0, 0, 0], 66, (0,))
TK = [(45, 0, 120), (45, .75, 104), (45, 1.5, 112), (45, 2, 118), (45, 2.75, 104), (45, 3.5, 112), (50, 3.75, 80)]; taiko(s, 0, 36, TK); KT = [(36, 0, 112), (36, .75, 96), (36, 1.5, 104), (36, 2.5, 100), (38, 1, 108), (38, 3, 112), (38, 3.75, 58)] + [(42, i * .5, 58 + 18 * (i % 2 == 0)) for i in range(8)]; s.drum(8, 24, KT); s.drum(28, 36, KT); s.drum(4, 8, [(42, i * .5, 60) for i in range(8)])
U1 = 'E4:.75 E4:.75 G4:.5 F#4:1 E4:1 B4:3 A4:.5 G4:.5 G4:.75 G4:.75 E4:.5 C5:1 B4:1 A4:3 F#4:1 E4:.75 E4:.75 G4:.5 F#4:1 E4:1 D5:1.5 B4:.5 G4:2 C5:.75 C5:.75 B4:.5 A4:1 C5:1 B4:3 D#4:1'
s.mel(8, 0, U1, 88, -1); s.mel(1, 8, U1, 108); s.mel(2, 8, U1, 86); s.mel(13, 8, U1, 74, -1)
U2 = 'E5:2 D5:1 C5:1 D5:2 A4:1 F#4:1 G4:1.5 A4:.5 B4:2 E5:3 F#5:1 G5:2 E5:1 C5:1 F#5:2 D5:1 A4:1 B4:4 D#5:2 F#5:2'
s.mel(0, 16, U2, 98, 0); s.mel(2, 16, U2, 96, -1); s.pad(4, 16, 24, 59, 80)
s.mel(2, 24, 'A4:1.5 B4:.5 C5:2 B4:3 G4:1 E4:1.5 G4:.5 C5:2 B4:4 A4:1.5 B4:.5 C5:1 E5:1 G5:2 E5:2 F#5:4 D#5:2 B4:2', 92); s.pad(7, 24, 32, 55, 66); s.mel(1, 32, 'E5:.75 E5:.75 G5:.5 F#5:1 E5:1 E5:.75 E5:.75 G5:.5 A5:1 G5:1 F#5:.75 F#5:.75 A5:.5 G5:1 F#5:1 B5:2 F#5:1 D#5:1', 112); s.pad(4, 32, 36, 59, 92)
for b in (0, 8, 16, 24, 32): s.n(9, b * 4, 1, 49, 116); s.n(5, b * 4, 2, 40, 118)
for b in (7, 15, 23, 31, 35): s.roll(b, 2, 16, 38, 44, 114); s.roll(b, 2, 8, 40, 60, 122, .25, 5)
s.save('perang2')
# 3. Siaga: tegang dan megah, c minor
s = Song(112, 28, 'Cm Cm Ab G Cm Cm Fm G Cm Eb Ab Bb Cm Ab Fm G Ab Bb Cm Eb Ab Fm G G Cm Ab Fm G'.split()); orkes(s); s.inst(12, 11, 60, 90, 90)
s.arp(11, 0, 28, 60, .25, [0, 2, 3, 2, 4, 2, 3, 2], 50, (0,)); s.arp(12, 0, 28, 72, .5, [3, 2, 1, 2], 42); s.arp(3, 0, 28, 36, .5, [0, 0, 0, 0, 0, 0, 0, 2], 78, (0, 3, 6)); s.pad(7, 0, 28, 55, 56); s.drum(0, 28, [(45, 0, 122), (45, 1.5, 88), (45, 1.75, 92), (45, 2.5, 108), (45, 3.25, 74), (45, 3.5, 82)], 6); s.drum(8, 28, [(38, 1, 84), (38, 3, 88), (38, 3.5, 48), (38, 3.75, 56), (36, 0, 110), (36, 1.5, 92), (36, 2.5, 100)] + [(42, i * .25, 34 + 20 * (i % 4 == 0)) for i in range(16)])
V1 = 'C4:3 Eb4:1 G4:3 F4:1 Eb4:2 C4:1 Ab3:1 B3:4 C4:3 Eb4:1 G4:2 C5:2 Ab4:1.5 G4:.5 F4:2 G4:4'
s.mel(2, 0, V1, 88); V2 = 'C5:1.5 D5:.5 Eb5:1 G5:1 F5:1 Eb5:1 Bb4:2 C5:1.5 Bb4:.5 Ab4:1 C5:1 D5:3 F5:1 Eb5:1.5 D5:.5 C5:1 G4:1 Ab4:1.5 Bb4:.5 C5:1 Eb5:1 F5:1.5 Eb5:.5 C5:1 F5:1 D5:4'
s.mel(1, 8, V2, 104); s.mel(8, 8, V2, 84, -1); s.mel(0, 16, 'Eb5:3 C5:1 D5:3 F5:1 G5:3 Eb5:1 Bb5:4 C6:2 Bb5:1 Ab5:1 Ab5:2 G5:1 F5:1 G5:4 B4:2 D5:2', 100); s.pad(4, 8, 28, 60, 82); s.mel(1, 24, 'C5:1 C5:.5 C5:.5 G5:2 Eb5:1 Eb5:.5 Eb5:.5 C5:2 F5:1 F5:.5 F5:.5 Ab5:2 G5:3 -:1', 110); s.mel(8, 24, 'C4:1 C4:.5 C4:.5 G4:2 Eb4:1 Eb4:.5 Eb4:.5 C4:2 F4:1 F4:.5 F4:.5 Ab4:2 G4:3 -:1', 96)
for b in (0, 8, 16, 24): s.n(9, b * 4, 1, 49, 112); s.n(5, b * 4, 2, 36, 120)
for b in (7, 15, 23, 27): s.roll(b, 2, 16, 38, 34, 104); s.roll(b, 2, 8, 43, 56, 120, .25, 5)
s.save('perang3')
# 4. Hanggar: menu, gagah tapi tenang, G mayor
s = Song(96, 20, 'G D Em C G D C D Em C G D C D Em C Am D G D'.split()); orkes(s); s.inst(12, 46, 74, 84, 90)
s.arp(12, 0, 20, 55, .5, [0, 1, 2, 3, 4, 3, 2, 1], 58); s.pad(0, 0, 20, 55, 58); s.bass(3, 0, 20, 36, [(0, 1.9, 0, 1), (2, 1.9, 0, .8)], 72); s.mel(2, 0, 'D4:1 G4:2 A4:1 A4:3 F#4:1 G4:1.5 A4:.5 B4:2 E4:3 D4:1 D4:1 G4:2 B4:1 A4:2 F#4:2 E4:1 G4:1 C5:1.5 B4:.5 A4:4', 88)
s.mel(1, 8, 'G4:1.5 A4:.5 B4:2 C5:1 B4:1 G4:2 D5:3 B4:1 A4:4 E5:1.5 D5:.5 C5:1 G4:1 F#4:1 A4:1 D5:2 B4:3 G4:1 E4:4 C5:1.5 B4:.5 A4:2 D5:1.5 C5:.5 A4:2 G4:4 A4:3 -:1', 78); s.pad(4, 8, 18, 60, 60); s.drum(8, 20, [(38, 0, 50), (38, .75, 30), (38, 1, 44), (38, 2, 50), (38, 2.75, 30), (38, 3, 44), (38, 3.5, 32), (38, 3.75, 34)]); s.n(5, 32, 2, 43, 92); s.roll(7, 2, 16, 38, 16, 60); s.n(9, 32, 1, 49, 76)
s.save('menu')
# 5-6. penutup
s = Song(126, 3, 'G C G'.split()); orkes(s); F = 'D4:.33 D4:.33 D4:.34 G4:1 B4:.5 G4:.5 D5:1 E5:.66 D5:.34 C5:1 E5:1 F#5:1 G5:3'; s.mel(1, 0, F, 112); s.mel(2, 0, F, 96, -1); s.pad(0, 0, 3, 67, 84); s.pad(4, 1, 3, 60, 84); s.drum(0, 2, MARS); s.n(5, 8, 3, 43, 122); s.n(9, 8, 1, 49, 118); s.roll(1, 3, 8, 43, 60, 118, .125, 5); s.save('menang', False, tail=2.5)
s = Song(84, 2, 'Cm Cm'.split()); orkes(s); s.mel(2, 0, 'G4:1 F4:1 Eb4:1 D4:1 C4:3', 84); s.pad(0, 0, 2, 55, 64); s.n(5, 0, 2, 36, 90); s.n(5, 4, 3, 36, 104); s.save('kalah', False, tail=2)
