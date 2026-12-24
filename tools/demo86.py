# Lets the joined 1986 chip (verilog/gime86_top.v) draw three screens and puts them on one sheet. What is in memory is made here; every dot comes from the chip logic.
# usage: demo86.py out.png        needs YOSYS and clang++ like verilog/check_frame86.py, and the die photo in "1986 GIME/"
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance; Image.MAX_IMAGE_PIXELS = None
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.abspath(sys.argv[1]); sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.join(root, 'verilog')); import check_frame86 as C
ram = np.zeros(1 << 19, np.uint8); rgb = lambda c: tuple(((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3))
rom = C.rom
def put(a, s): ram[a:a + len(s)] = np.frombuffer(bytes(s), np.uint8)

# 1. 320 x 192, 16 colours: the chip's own die, turned on its side
W = 252; im = Image.open(os.path.join(root, '1986 GIME', 'gime86metalsmall.jpg')).rotate(90, expand=True).resize((W, 192), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.35)).enhance(1.35); px = np.asarray(im, float)
all64 = np.array([rgb(c) for c in range(64)], float)
use = [0, 63]                                                                   # greedy choice of 16 of the 64 colours, for two-colour mixes
small = np.asarray(im.resize((63, 48)), float).reshape(-1, 3)
while len(use) < 16:
    best = min((c for c in range(64) if c not in use), key=lambda c: np.minimum(((small[:, None] - all64[use + [c]]) ** 2).sum(-1).min(1), 1e9).sum()); use.append(best)
pal = all64[use]; e = px.copy(); idx = np.zeros((192, 320), np.uint8)
for y in range(192):
    for x in range(W):
        k = ((pal - e[y, x]) ** 2).sum(1).argmin(); idx[y, x] = k; d = (e[y, x] - pal[k]) * .85
        for dx, dy, w in ((1, 0, 7), (-1, 1, 3), (0, 1, 5), (1, 1, 1)):
            if 0 <= x + dx < W and y + dy < 192: e[y + dy, x + dx] += d * w / 16
def word(s, x, y, c):
    for k, ch in enumerate(s):
        for r in range(8):
            for b in range(5):
                if rom[ord(ch) * 8 + r] >> (4 - b) & 1: idx[y + r, x + k * 8 + b] = c
for k, s in enumerate(['TANDY', 'GIME', '1986', '', 'DRAWN', 'BY', 'ITS OWN', 'LOGIC']): word(s, 260, 50 + 11 * k, 1)
put(0x60000, (idx[:, ::2] << 4 | idx[:, 1::2]).ravel())
jobs = [('die', dict(ff98=0x81, ff99=0x1e, ff9a=0, ff9d=0xc0, **{'p%x' % i: c for i, c in enumerate(use)}))]

# 2. 80 columns with attributes
text = [('  THE 1986 GIME, READ FROM ITS DIE PHOTOS', 3, 1), ('', 0, 0),
        ('  This screen is drawn by the chip\'s own logic, in Verilog:', 0, 0), ('', 0, 0),
        ('    crystal clock  ->  line and row counters  ->  screen address', 1, 0),
        ('    RAM cycle      ->  character  ->  font ROM  ->  dots', 1, 0),
        ('    attributes     ->  palette    ->  R G B', 1, 0), ('', 0, 0),
        ('  63 video settings tested, every dot right.', 2, 0), ('', 0, 0),
        ('  !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]', 0, 0), ('  abcdefghijklmnopqrstuvwxyz{|}~', 0, 0), ('', 0, 0)]
t = bytearray()
for s, c, u in text: t += b''.join(bytes([ord(x), (c << 3) | (0x40 if u and x != ' ' else 0)]) for x in '%-80s' % s)
for f in range(3): t += b''.join(bytes([ord(x), a]) for x, a in zip('%-80s' % ('  ' + ''.join('  %d%d  ' % (i, j) for i in range(1) for j in range(8))), [0, 0] + [(j // 6 % 8) << 3 | (j // 6 + f + 1) % 8 for j in range(48)] + [0] * 30))
t += bytes([32, 0]) * 80 * (24 - len(t) // 160); put(0x50000, t)
jobs.append(('text', dict(ff98=3, ff99=0x15, ff9a=1, ff9d=0xa0, blink=1, **{'p%x' % i: c for i, c in enumerate([1, 9, 36, 18, 54, 27, 45, 0, 63, 27, 54, 38, 11, 18, 36, 63])})))

# 3. the green screen: CoCo 1/2 text and semigraphics
scr = np.full((16, 32), 0x60, np.uint8)
def say(r, c, s): scr[r, c:c + len(s)] = [((ord(x) - 64) if ord(x) >= 64 else ord(x)) | 0x40 for x in s]
def block(c, m): return 0x80 | c << 4 | m                                      # colours: green yellow blue red buff cyan magenta orange
say(0, 0, 'THE GIME, 1986'); say(1, 0, 'READ FROM THE DIE, 2026'); say(3, 0, 'MERRY CHRISTMAS, COCO WORLD'); say(4, 0, 'OK')
scr[5, 0] = block(2, 15)
for r in range(8):
    w = 1 + r
    if r < 7:
        for x in range(-w, w): scr[7 + r, 22 + x] = block([3, 1, 5, 7][(x * 3 + r * 5) % 4], 15) if (x * 5 + r * 3) % 7 == 0 else block(0, 5 if x == -w else 10 if x == w - 1 else 15)
scr[6, 21:23] = [block(1, 5), block(1, 10)]; scr[14, 21:23] = block(7, 15)
for r in range(6, 16):                                                         # the night around the tree
    for x in range(32):
        if scr[r, x] == 0x60: scr[r, x] = block(4, 2) if (x * 7 + r * 11) % 13 == 0 else 0x80
put(0x400, scr.ravel())
jobs.append(('green', dict(coco=1, ff22=0, v=0, f=2, ff9c=15, ff9a=0, **{'p%x' % i: c for i, c in enumerate([18, 54, 9, 36, 63, 27, 45, 38, 0, 18, 0, 63, 0, 18, 0, 38])})))

with tempfile.TemporaryDirectory() as tmp:
    C.tmp = tmp; ram.tofile(os.path.join(tmp, 'ram.bin')); d = C.build(tmp, 'chip'); res = C.run(d, jobs)
def screen(n, h):                                                              # the visible part, with the dots' true shape (14.32 MHz against 12.27)
    f = res[n].reshape(-1, 912); ys = np.where((f >> 6 & 1).any(1))[0]; c = f[ys[0] - 14:ys[-1] + 15, 150:858] & 63
    p = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8); s = h / (len(c) * 2)
    i = Image.fromarray(p); return i.resize((i.width * 4, i.height * 8), 0).resize((round(708 * .857 * s), h), Image.LANCZOS)
big, a, b = screen('die', 1100), screen('text', 540), screen('green', 540)
S = Image.new('RGB', (big.width + a.width + 100, 1360), (18, 20, 24)); g = ImageDraw.Draw(S)
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
g.text((40, 28), 'A 1986 chip draws again', font=font(58), fill=(240, 240, 235))
S.paste(big, (40, 116)); S.paste(a, (big.width + 60, 116)); S.paste(b, (big.width + 60, 676))
g.text((40, 1236), 'Tandy Color Computer 3 GIME (TCC1014), its video logic read from die photos and run in a simulator. Every dot on these three screens comes from that logic.', font=font(26), fill=(225, 225, 220))
g.text((40, 1274), 'Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor.  Measurements on real machines: Luc Dion, Daniel Spears, Craig.', font=font(26), fill=(170, 174, 178))
g.text((40, 1312), 'github.com/brazilofmux/gime-die', font=font(26), fill=(120, 190, 140))
S.save(out); print(S.size)
