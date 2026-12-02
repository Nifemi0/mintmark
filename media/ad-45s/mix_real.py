# Music (real track, time-stretched to the film's tempo) + real-sample SFX -> master at -14 LUFS.
import os, numpy as np, soundfile as sf, pyloudnorm as pyln
from pedalboard import Pedalboard, Compressor, Limiter, HighpassFilter, Reverb, LowShelfFilter, Gain
HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.environ.get('MUSIC', os.path.join(HERE, 'music.wav'))
SR = 48000
m, sr = sf.read(MUSIC); s, _ = sf.read(os.path.join(HERE, 'sfx.wav'))
if m.ndim == 1: m = np.stack([m, m], 1)
n = int(54 * SR); m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]; s = np.pad(s, ((0, max(0, n - len(s))), (0, 0)))[:n]
meter = pyln.Meter(SR)
# music bed at -16 LUFS
m = m * 10 ** ((-16 - meter.integrated_loudness(m)) / 20)
mus = Pedalboard([HighpassFilter(25)])(m.T.astype(np.float32), SR).T
# sfx bus: low-cut, light glue compression, a little room so samples sit in the mix
bus = Pedalboard([HighpassFilter(70), Compressor(threshold_db=-24, ratio=2.2, attack_ms=3, release_ms=120), Reverb(room_size=0.18, damping=0.6, wet_level=0.07, dry_level=0.93, width=0.8)])
sfx = bus(s.T.astype(np.float32), SR).T
sfx *= 10 ** ((-9 - 20 * np.log10(np.abs(sfx).max() + 1e-9)) / 20)      # SFX peak at -9 dBFS
mix = mus + sfx
master = Pedalboard([Compressor(threshold_db=-14, ratio=1.8, attack_ms=20, release_ms=250), Limiter(threshold_db=-3.0, release_ms=80)])
lim = Pedalboard([Limiter(threshold_db=-1.5, release_ms=120)])
g = 0.0
for _ in range(6):                      # converge on -14 LUFS measured AFTER limiting
    out = lim(master(mix.T.astype(np.float32) * 10 ** (g / 20), SR), SR).T if False else lim((master(mix.T.astype(np.float32) * 10 ** (g / 20), SR)), SR).T
    L = meter.integrated_loudness(out); g += -14 - L
    if abs(-14 - L) < 0.15: break
out = np.clip(out, -0.89, 0.89)   # hard safety ceiling (-1 dBFS)
sf.write(os.path.join(HERE, 'final_mix.wav'), out, SR, subtype='PCM_16')
print('LUFS', round(meter.integrated_loudness(out), 1), 'peak dBFS', round(20 * np.log10(np.abs(out).max()), 1))
