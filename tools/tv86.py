# A plain NTSC decoder for the composite level that sim86_chip.cc records (name.tv: one number 0-7 per half crystal clock, 57.27 MHz, 16 per colour cycle).
# Weights 4 2 1 for c a b: sync 0, black 2, white 7. A real TV filters more sharply; this one averages over one colour cycle.
import numpy as np
LINE = 3648; W = np.exp(-2j * np.pi * np.arange(16) / 16)
def lines(raw):                                                                 # one row per line, starting where horizontal sync starts
    return raw[:len(raw) // LINE * LINE].reshape(-1, LINE).astype(float)
def runs(x):                                                                    # (start, end) of every run of true
    d = np.flatnonzero(np.diff(np.r_[False, x, False])); return list(zip(d[::2], d[1::2]))
def chroma(line):                                                               # brightness and colour, averaged over 16 samples around each point
    n = len(line); k = np.ones(16) / 16; p = np.exp(-2j * np.pi * np.arange(n) / 16)
    return np.convolve(line, k, 'same'), np.convolve(line * p, k, 'same') * 2
def burst(line):                                                                # the burst between sync and picture, as one complex number, and its place
    end = runs(line == 0)[0][1]; w = line[end:end + 320]; on = np.flatnonzero((w == 1) | (w == 3))
    if len(on) < 32: return 0, None
    a, b = end + on[0], end + on[-1] + 1; n = (b - a) // 16 * 16
    return np.mean((line[a:a + n] - 2) * np.exp(-2j * np.pi * np.arange(a, a + n) / 16)) * 2, (a, b)
def picture(raw, ref=None):                                                     # R G B 0-1. Burst = 180 degrees (minus B-Y), as NTSC has it
    out = []
    for l in lines(raw):
        y, c = chroma(l); b, _ = burst(l) if (l == 0).any() and (l != 0).any() else (0, None)
        y = (y - 2) / 5
        if abs(b) > .3: c = c / (-b / abs(b)) / 5; u, v = c.real, c.imag
        else: u = v = 0 * y
        out.append(np.stack([y + 1.14 * v, y - .395 * u - .581 * v, y + 2.03 * u], -1))
    out = np.clip(np.array(out), 0, 1); out[:, :576] = 0; return out                # a TV blanks sync and burst
