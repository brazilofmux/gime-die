# Horizontal overscan on the joined 1986 and 1987 chips, John Kowalski's (Sock Master's) trick: on every line, FF99 goes from 320 to 256 wide after count 93
# (the narrow picture's end) and before count 101 (the wide one's), then back. Neither end gate fires, so the picture stays open into the next line.
# usage: overscan.py outdir     Writes ov87.png (rows stored rotated by 28 bytes a line), ov87_plain.png (not rotated), ov86.png; checks the first dot by dot.
# Confirmed on a real machine by Luc Dion, 2026-12-26. Needs what check_frame86.py needs.
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import check_chip86 as C, check_chip87 as K, check_frame86 as F
PAL = [0, 9, 18, 27, 36, 45, 54, 63, 7, 56, 14, 21, 28, 35, 42, 49]; BASE, W = 0x60000, 362
def card():
    im = Image.new('P', (W, 192), 1); d = ImageDraw.Draw(im); d.fontmode = '1'; f, f2 = ImageFont.load_default(size=22), ImageFont.load_default(size=13)
    for x in range(0, W, 8): d.line((x, 0, x, 191), fill=9)
    for y in range(0, 192, 8): d.line((0, y, W, y), fill=9)
    d.rectangle((0, 0, W - 1, 191), outline=7); d.ellipse((92, 6, 271, 185), outline=4, width=4)
    for k in range(8): d.rectangle((6 + k * 44, 150, 42 + k * 44, 176), fill=k)
    d.text((60, 40), '1987 GIME, %d DOTS' % W, font=f, fill=7); d.text((88, 72), '320 mode, opened into both borders', font=f2, fill=3)
    d.text((3, 96), '<LEFT EDGE', font=f2, fill=6); d.text((W - 84, 96), 'RIGHT EDGE>', font=f2, fill=6)
    return np.array(im)
def memory(a, turn):                                                            # 256 bytes a row (FF9F D7). The byte counter goes on from line to line: 114 words of the 128 in a ring, so 28 bytes back
    r = np.zeros(1 << 19, np.uint8)
    for m in range(192):
        for x in range(0, W, 2): r[BASE + m * 256 + ((250 - 28 * m if turn and m else -12) + x // 2) % 256] = a[m, x] << 4 | a[m, x + 1]     # line 0 opens the normal way
    return r
def run(d, tag, phase, wide, ram, n=191):                                              # phase and wide in processor cycles at the fast speed: one cycle = one count, 114 a line
    s = ['W ffd9 0', 'W ffa0 0'] + ['W ffb%x %x' % (i, c) for i, c in enumerate(PAL)] + ['W ff98 80', 'W ff99 1e', 'W ff9a 0', 'W ff9c 0', 'W ff9d c0', 'W ff9e 0', 'W ff9f 80', 'W ff90 40']
    s += ['N %x' % (phase + 1), 'CAP pic', 'N %x' % (114 * (263 + 41))] + ['W ff99 1a', 'N %x' % (wide - 1), 'W ff99 1e', 'N %x' % (113 - wide)] * n + ['WAIT']
    _, o = C.sim(d, tag, s, ram); r = np.fromfile(o + '/pic.bin', np.uint8); return r[:len(r) // 912 * 912].reshape(-1, 912) & 63
def png(r, name): r = r[30:245]; Image.fromarray(np.repeat(np.stack([(r >> 5 - k & 1) * 2 + (r >> 2 - k & 1) for k in range(3)], -1).astype(np.uint8) * 85, 2, 0)).save(name)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); a = card()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        for n in ('rom', 'cart'): open(tmp + '/' + n, 'wb').write(bytes(32768))
        d86 = pool.submit(F.build, tmp, 'c86', '', None, 'gime86_chip', C.FILES, 'sim86_chip.cc'); d87 = pool.submit(K.make, tmp, 'c87'); d86, d87 = d86.result(), d87.result()
        q = [pool.submit(run, *j) for j in ((d87, 'turned', 64, 4, memory(a, True)), (d87, 'plain', 64, 4, memory(a, False)), (d86, 'old', 70, 8, memory(a, True)))]
        r = [x.result() for x in q]
        # Luc Dion on a real 1986: a narrow pulse 39 cycles after the overscan window makes the frame shorter, by 1 line a line if 4 cycles long, by 2 if 8. Not on a 1987.
        short = [((k, p, w), pool.submit(run, d, 's%d_%d_%d' % (k, p, w), p, w, memory(a, False), 30)) for k, d, p in ((86, d86, 104), (86, d86, 105), (86, d86, 106), (87, d87, 99)) for w in (4, 8)]
        short = {k: len(x.result()) for k, x in short}; print('lines in the frame with 30 pulses (chip, phase, cycles):', short)
    for x, n in zip(r, ('ov87', 'ov87_plain', 'ov86')): png(x, out + '/' + n + '.png'); print('%-12s %d lines in the frame' % (n, len(x)))
    bad = int((r[0][43:233, 153:153 + 2 * W:2] != np.array(PAL)[a][1:191]).sum()); print('1987, lines 1 to 190 of the picture, %d dots each: %s' % (W, '%d wrong' % bad if bad else 'every dot right'))
    sys.exit(bool(bad) or [len(x) for x in r] != [263, 263, 454] or any(v != {(86, 105, 4): 233, (86, 105, 8): 203}.get(k, 263) for k, v in short.items()))
