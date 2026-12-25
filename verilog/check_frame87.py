# The joined 1987 chip (gime87_top.v) draws whole frames; every dot is compared with the documented picture (check_frame86.py draws it, YEAR = 1987).
# As MEASURED on real 1987 chips, not as documented: a carry too many in 32-byte rows whose start has address bits 3 and 4 set (Luc Dion); no lost carry in 40-byte rows.
# Taken from the 1986 measurements: 16-byte steps in 20-byte rows, 16 colours in 16- and 20-byte rows.
# Broken copies of the chip must fail. `quick` leaves them out. Needs what check_frame86.py needs. `keep=DIR` keeps the pictures.
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import check_frame86 as F
F.YEAR = 1987; T = 'gime87_top.v'
FILES = [T] + sorted(f for f in os.listdir(F.here) if f.startswith(('gime_', 'gime87_')) and f.endswith('.v') and f not in (T, 'gime87_chip.v')) + ['ring_taps.v', 'gime86_top.v']   # of gime86_top.v only two storage cells are used
jobs = F.jobs + [('row32', dict(pal=1, ff98=3, ff99=0, ff9d=0x20, ff9e=3)), ('row32gfx', dict(pal=1, ff98=0x81, ff99=8, ff9d=0x20, ff9e=3)), ('row40', dict(pal=1, ff98=3, ff99=4, ff9d=0x20, ff9e=0))]
def compare(n, r, raw):                                                         # and the sync, measured by Luc Dion: 6.71 us = 12 counts after the picture, 5.03 us = 9 counts long
    e = F.compare(n, r, raw)
    if not e and r.get('ff99', 0) & 0x1c == 0x14 and not r.get('coco'):         # 80 columns and 640 pixels: the dot clock is 14.3 MHz, one count = 8 dots
        l = raw.reshape(-1, 912)[130]; end = 911 - np.flatnonzero(l & 64)[-1]; sy = int((l >> 7).sum())
        if (end, sy) != (96, 72): e = 'picture end to sync %d dots, sync %d dots, not 96 and 72' % (end, sy)
    return e
def build(tmp, tag, change=None): return F.build(tmp, tag, '', change, 'gime87_top', FILES)
if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        F.tmp = tmp; F.ram.tofile(os.path.join(tmp, 'ram.bin')); d = build(tmp, 'chip'); res = F.run(d, jobs, 6); bad = 0
        for n, r in jobs:
            e = compare(n, r, res[n]); bad += bool(e); print('%-16s %s' % (n, e or 'every dot right'))
        print(len(jobs) - bad, 'of', len(jobs), 'right')
        some = [j for j in jobs if j[0] in ('gfx_16b_2c', 'gfx_32b_16c', 'gfx_160b_16c', 'text_80_attr', 'lpr1', 'lpr3', 'scroll5', 'height5', 'oldtext_00', 'old_90', 'old_f0', 'row32', 'hven')]
        broken = [] if 'quick' in sys.argv else [
            ('line ends one count late', (T, '~&{h[6], h[5], h[4], h[0]}', '~&{h[6], h[5], h[4], h[1]}')),
            ('row end asked in the border too, not vertical sync', (T, '.border(border_d), .vsync(vs)', ".border(1'b0), .vsync(vs)")),
            ('32-byte rows as on the 1986', ('gime87_vrow.v', "wire c5 = ~((~a[3] | ~a[4]) & ~a[5]);", 'wire c5 = a[5];')),
            ('HVEN not holding A3-A7', ('gime87_vrow.v', 'wire run = ~hven;', "wire run = 1'b1;")),
            ('FF9F taken one stage later', (T, '.sel(ps1)', '.sel(ps2)')),
            ('one stage of delay less in the side border', (T, 'assign hborder = hb[1];', 'assign hborder = hb[0];')),
            ('groups X and W exchanged', (T, 'gsel ? bx : bw', 'gsel ? bw : bx'))]
        def one(k):
            d = build(tmp, 'b%d' % k, broken[k][1]); res = F.run(d, some, 1); return [n for n, r in some if compare(n, r, res[n])]
        with ThreadPoolExecutor(4) as pool: results = list(pool.map(one, range(len(broken))))
        for (what, _), fails in zip(broken, results): print('BROKEN: %s: %s' % (what, 'fails in ' + ' '.join(fails) if fails else 'STILL RIGHT')); bad += not fails
        sys.exit(bool(bad))
