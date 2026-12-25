# Composite video of the whole 1986 chip (gime86_chip.v), decoded from the level on the CVIDEO pin the way a TV does it (tools/tv86.py).
# Compared with real 1986 machines, all by Luc Dion (gime-measurements section 11, CC BY 4.0, doi 10.5281/zenodo.25545154):
#  - PHOTO: colour angles taken here from Luc's photo of a TV (photos/composite_bits_1986_1987.jpg, 1986, FF98 = 80 and A0), third row of the palette and the
#    four coloured 640-pixel patterns. A TV and a camera are in between, so 30 degrees are allowed for the palette and 35 for the patterns (one hue step is 22.5).
#    (25 was tried first: hues 10 and 11 with D5 = 1 miss by 27 and 29.) The step between hues 11 and 12 is tested on its own: it is double, 45 degrees. The two
#    photos show 63 there on average and at most 31 between any other neighbours.
#  - scope: end of picture to sync 6.15 us, sync 5.59 us (0.1 allowed).
# And with the gates' own tables: levels, no colour and no burst with FF98 D4, half a turn with D5, the level code on S0-S2 with the TEST pin low.
# Broken copies must fail. Needs what check_frame86.py needs.
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import check_frame86 as F, check_chip86 as C
sys.path.insert(0, os.path.join(F.root, 'tools')); import tv86 as T
HUES = [-133, -140, -177, 145, 120, 106, 78, 52, 44, 26, 8, -37, -59, -91, -118]                 # hue 1-15, D5 = 0
HUES5 = [40, 26, 15, -2, -32, -48, -79, -107, -127, -130, -151, 128, 112, 81, 57]                # D5 = 1
FINE, FINE5 = [127, 59, -30, -132], [-30, -131, 123, 56]                                         # the four coloured bars from the top; patterns CC 66 33 99 by fit
US = 57.272727
FIRST, FRONT, SYNC, LIMIT = 741, 6.15, 5.59, 30                                                   # check_video87.py sets its own. FIRST = first dot of the picture, from the start of sync
def apart(a, b): return abs((a - b + 180) % 360 - 180)
def angle(c, b): return float(np.degrees(np.angle(-c / b)))                                      # 0 = B-Y; the burst is at 180
def shot(d, tag, ram, regs, extra=()):
    s = ['W ffd9 0', 'TV', 'W ff90 0'] + ['W ff%s %x' % kv for kv in regs.items()] + ['CAP pic', 'WAIT'] + list(extra)
    out, o = C.sim(d, tag, s, ram); return T.lines(np.fromfile(o + '/pic.tv', np.uint8)), out
def test(d):
    bad = []; ram = np.zeros(1 << 19, np.uint8)
    for x in range(160): ram[np.arange(192) * 160 + x] = x // 10 * 17
    fine = ram.copy()
    for i, v in enumerate((0xff, 0xaa, 0x55, 0xcc, 0x66, 0x33, 0x99)): fine[i * 27 * 80:(i + 1) * 27 * 80] = v
    grey, colour = [2, 3, 5, 7], [(1, 5), (2, 6), (3, 7), (5, 7)]; worst = 0; jump = {}
    for bits, want in ((0, HUES), (0x20, HUES5), (0x10, None)):
        for i in range(4):
            L, _ = shot(d, 'p%x%d' % (bits, i), ram, dict({'b%x' % k: i * 16 + k for k in range(16)}, **{'98': 0x81 | bits, '99': 0x1e, '9d': 0}))
            l = L[130]; b, _ = T.burst(l); y, c = T.chroma(l); first = FIRST
            for k in range(16):
                p = first + k * 160 + 80; seen = tuple(sorted(set(l[p - 40:p + 40].astype(int)))); flat = k == 0 or i * 16 + k == 63 or bits == 0x10
                right = (grey[i],) if flat else colour[i]
                if seen != right: bad.append('FF98 %02x colour %d: levels %s, not %s' % (bits, i * 16 + k, seen, right)); continue
                if want and not flat: e = apart(angle(c[p], b), want[k - 1]); worst = max(worst, e); 
                if want and not flat and e > LIMIT: bad.append('FF98 %02x hue %d: %.0f degrees, photo %d' % (bits, k, angle(c[p], b), want[k - 1]))
            if want: jump[bits] = apart(angle(c[first + 11 * 160 + 80], b), angle(c[first + 12 * 160 + 80], b))
            if (abs(b) > .5) != (bits != 0x10): bad.append('burst %.2f with FF98 %02x' % (abs(b), bits))
        if bits == 0x10: continue
        L, _ = shot(d, 'f%x' % bits, fine, {'b0': 0, 'b1': 63, '98': 0x81 | bits, '99': 0x14, '9d': 0}); top = [i for i in range(263) if (L[i][1500:3000] != 2).any() and (L[i][1500:3000] != 0).any()][0]
        for i in range(7):
            l = L[top + 13 + 27 * i]; y, c = T.chroma(l); b, _ = T.burst(l)
            if i < 3:
                if abs(c[2000]) > .1: bad.append('pattern %d has colour' % i)
            else:
                e = apart(angle(c[2000], b), (FINE5 if bits else FINE)[i - 3]); worst = max(worst, e)
                if e > 35: bad.append('FF98 %02x pattern %d: %.0f degrees, photo %d' % (bits, i, angle(c[2000], b), (FINE5 if bits else FINE)[i - 3]))
    seen = (apart(HUES[10], HUES[11]) + apart(HUES5[10], HUES5[11])) / 2
    if abs(jump[0] - seen) > 25 or abs(jump[0x20] - seen) > 25: bad.append('hue 11 to 12: %.0f degrees, photos %.0f' % (jump[0], seen))
    L, out = shot(d, 'time', np.full(1 << 19, 255, np.uint8), {'b1': 63, '98': 0x81, '99': 0x14, '9d': 0}, ['TEST 0'] + ['R 8000'] * 60)
    l = np.r_[L[130], L[131]]; pic = [r for r in T.runs(l == 7)][0]; sy = [r for r in T.runs(l == 0)][1]; bu = T.burst(L[130])[1]
    front, width = (sy[0] - pic[1]) / US, (sy[1] - sy[0]) / US
    if abs(front - FRONT) > .1 or abs(width - SYNC) > .1: bad.append('front %.2f us, sync %.2f us' % (front, width))
    codes = {int(x[3]) for x in out if x[0] == 'R'}                                                # TEST low: the pins show NOT {c, a, b}
    if not codes <= {7 - 7, 7 - 2, 7 - 0, 7 - 1, 7 - 3} or len(codes) < 2: bad.append('TEST pin: codes %s' % codes)
    field = sum((l == 0).mean() > .5 for l in L)
    return bad, 'front %.2f us, sync %.2f us, burst %.1f colour cycles, field sync %d lines, largest angle error %.0f degrees' % (front, width, (bu[1] - bu[0]) / 16 if bu else 0, field, worst)

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as pool:
        for f in ('rom', 'cart'): open(tmp + '/' + f, 'wb').write(bytes(32768))
        make = lambda k, change=None: F.build(tmp, k, '', change, 'gime86_chip', C.FILES, 'sim86_chip.cc')
        G, P = 'gime_composite.v', 'gime86_top.v'
        broken = [('burst on hue 11 with D5 = 0', (G, '~(line[4] ^ bpi)', 'line[4] ^ bpi')), ("hue 12 without the skipped step", (G, "4'd12: chroma =  line[6]", "4'd12: chroma =  line[5]")),
                  ('all latches of the phase line open together', (P, '.open(ck ^ i[0])', '.open(ck)')), ('burst in monochrome', (G, 'burst_win & ~mono', 'burst_win')),
                  ('burst window opened by the wrong gate', (P, '.open_n(open_n), .close_n(close_n), .reset_n', '.open_n(close_n), .close_n(open_n), .reset_n')), ('composite sync without hsync', (P, 'gime_syncout so (.hs(hs)', "gime_syncout so (.hs(1'b0)"))]
        def one(k):
            try: return test(make('c%d' % k, broken[k - 1][1] if k else None))
            except Exception as e: return ['cannot be decoded: %s' % type(e).__name__], ''
        res = list(pool.map(one, range(len(broken) + 1))); bad = len(res[0][0]); print('\n'.join(res[0][0]) or 'right: ' + res[0][1])
        for (what, _), (b, _) in zip(broken, res[1:]): print('BROKEN: %s: %s' % (what, 'fails: ' + b[0] if b else 'STILL RIGHT')); bad += not b
        sys.exit(bool(bad))
