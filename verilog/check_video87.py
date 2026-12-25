# Composite video of the whole 1987 chip (gime87_chip.v), decoded like a TV does it: the tests of check_video86.py with the 1987's own numbers, measured by Luc Dion on
# a real 1987 (gime-measurements section 11, CC BY 4.0): colour angles taken here from photos/composite_bits_1986_1987.jpg (its 1987 pictures), 6.71 us from picture to
# sync, sync 5.03 us. One hue (11 with D5 = 1) misses the photo by 32 degrees, more than the 30 allowed for the 1986, so 35 are allowed here. The gates of the hue, burst and levels are read on this die by themselves (gime87_composite.v). Broken copies must fail.
import sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import check_chip87 as K, check_video86 as V
V.HUES = [-129, -139, 173, 157, 125, 110, 90, 63, 36, 20, 6, -33, -51, -79, -105]                # hue 1-15, D5 = 0
V.HUES5 = [29, 19, 11, -8, -31, -49, -78, -102, -127, -130, -148, 136, 116, 86, 61]              # D5 = 1
V.FINE, V.FINE5 = [127, 55, -18, -136], [-20, -137, 123, 56]
V.FIRST, V.FRONT, V.SYNC, V.LIMIT = 741 - 32, 6.71, 5.03, 35                                                  # sync starts one count (32 half clocks) later than on the 1986
if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as pool:
        for f in ('rom', 'cart'): open(tmp + '/' + f, 'wb').write(bytes(32768))
        G, P = 'gime87_composite.v', 'gime87_top.v'
        broken = [('burst the other way round', (G, '~line[4] ^ bpi', 'line[4] ^ bpi')), ('two phase wires exchanged', (G, 't[7], t[6], t[4], t[3], t[2], t[1]}, hi', 't[7], t[6], t[3], t[4], t[2], t[1]}, hi')),
                  ('all latches of the phase line open together', (P, '.open(ck ^ i[0])', '.open(ck)')), ('burst in monochrome', (G, '~(burst_win & mono_n)', '~burst_win')),
                  ('line ends at 114', (P, '~&{h[6], h[5], h[4], h[0]}', '~&{h[6], h[5], h[4], h[1]}'))]
        def one(k):
            try: return V.test(K.make(tmp, 'c%d' % k, broken[k - 1][1] if k else None))
            except Exception as e: return ['cannot be decoded: %s' % type(e).__name__], ''
        res = list(pool.map(one, range(len(broken) + 1))); bad = len(res[0][0]); print('\n'.join(res[0][0]) or 'right: ' + res[0][1])
        for (what, _), (b, _) in zip(broken, res[1:]): print('BROKEN: %s: %s' % (what, 'fails: ' + b[0] if b else 'STILL RIGHT')); bad += not b
        sys.exit(bool(bad))
