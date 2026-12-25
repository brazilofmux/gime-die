# The same screens on the joined 1986 and 1987 chips: the row fault of each. usage: YOSYS=path twochips.py boot87.png out.png   (boot87.png from CHIP=87 verilog/boot86.py)
import os, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
boot, dest = sys.argv[1:3]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'verilog'))
import check_frame86 as F, check_frame87 as G
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
ram = np.full(1 << 19, 32, np.uint8)
for wide, start in ((40, 0x10098), (32, 0x20018)):
    for k in range(40): t = ('LINE %02d ' % (k + 1) + '.' * 40)[:wide - 8] + ' LINE %02d' % (k + 1); ram[start + wide * k:start + wide * (k + 1)] = np.frombuffer(t.encode(), np.uint8)
jobs = [('w40', dict(ff98=3, ff99=4, ff9d=0x20, ff9e=0x13, p0=8, p1=63)), ('w32', dict(ff98=3, ff99=0, ff9d=0x40, ff9e=3, p0=8, p1=63))]
def image(raw):
    c = raw.reshape(-1, 912); inside = c >> 6 & 1; ys, xs = np.where(inside.any(1))[0], np.where(inside.any(0))[0]; c = c[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] & 63
    return Image.fromarray(np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8))
with tempfile.TemporaryDirectory() as tmp:
    F.tmp = tmp; ram.tofile(tmp + '/ram.bin'); a = F.run(F.build(tmp, 'a'), jobs, 2); b = F.run(G.build(tmp, 'b'), jobs, 2)
w = Image.new('RGB', (1960, 1420), (18, 20, 24)); g = ImageDraw.Draw(w)
g.text((40, 24), 'Both GIME chips run again: 1986 and 1987', font=font(56), fill=(240, 244, 236))
w.paste(Image.open(boot).convert('RGB').crop((134, 12, 700, 368)).resize((890, 560), Image.LANCZOS), (40, 120)); g.text((40, 688), 'BASIC on the simulated 1987 chip', font=font(26), fill=(190, 196, 188))
for y, t in ((130, 'The two chips look alike, but each has its own'), (166, 'bug in the sum that finds the next text row.'), (232, '1986: 40-column rows. One carry is missing, and'), (268, 'the screen falls back 256 bytes.'), (334, '1987: Tandy\'s chip maker added one gate, and the'), (370, 'fault is gone. But the same gate also acts on'),
             (406, '32-column rows, and there the screen skips'), (442, '256 bytes ahead. It needs an unusual screen start,'), (478, 'so hardly anyone would ever have seen it.'), (544, 'Both faults were read from the die and then seen'), (580, 'on real machines (Luc Dion, Craig).')): g.text((980, y), t, font=font(30), fill=(225, 230, 222))
for i, (res, year) in enumerate(((a, 1986), (b, 1987))):
    for j, (n, t) in enumerate((('w40', '40 columns'), ('w32', '32 columns'))):
        x = 40 + 475 * (2 * j + i); good = (year == 1987) == (n == 'w40'); w.paste(image(res[n]).resize((455, 440), Image.LANCZOS), (x, 790))
        g.text((x, 746), '%d, %s: %s' % (year, t, 'right' if good else 'fault'), font=font(28), fill=(120, 200, 140) if good else (255, 120, 90))
for y, t, n, f in ((1262, 'Simulated from the gates read in photos of the two chips.', 26, (225, 230, 222)), (1300, 'Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor.  Measurements on real machines: Luc Dion, Daniel Spears, Craig, Leep.', 24, (150, 156, 150)),
                   (1334, 'BASIC is by Tandy, Microsoft and Microware; the ROM is not part of the project.', 24, (150, 156, 150)), (1370, 'github.com/brazilofmux/gime-die', 26, (120, 200, 140))): g.text((40, y), t, font=font(n), fill=f)
w.save(dest, optimize=True)
