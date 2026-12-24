# Picture of the 1986 chip's composite video as a TV shows it. usage: YOSYS=path tvsheet86.py boot.png out.png   (boot.png from TV=1 verilog/boot86.py)
import os, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
boot, dest = sys.argv[1:3]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'verilog'))
import check_frame86 as F, check_chip86 as C, check_video86 as V, tv86
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
def image(L): return (tv86.picture(L.astype(np.uint8).ravel()).reshape(-1, 912, 4, 3).mean(2) * 255).astype(np.uint8)[42:234, 184:826]
with tempfile.TemporaryDirectory() as tmp:
    for f in ('rom', 'cart'): open(tmp + '/' + f, 'wb').write(bytes(32768))
    d = F.build(tmp, 'c', '', None, 'gime86_chip', C.FILES, 'sim86_chip.cc'); ram = np.zeros(1 << 19, np.uint8)
    for x in range(160): ram[np.arange(192) * 160 + x] = x // 10 * 17
    rows = [image(V.shot(d, 'p%d' % i, ram, dict({'b%x' % k: i * 16 + k for k in range(16)}, **{'98': 0x81, '99': 0x1e, '9d': 0}))[0])[:48] for i in range(4)]
    for i, v in enumerate((0xff, 0xaa, 0x55, 0xcc, 0x66, 0x33, 0x99)): ram[i * 27 * 80:(i + 1) * 27 * 80] = v
    fine = image(V.shot(d, 'f', ram, {'b0': 0, 'b1': 63, '98': 0x81, '99': 0x14, '9d': 0})[0])[:189]
w = Image.new('RGB', (1960, 1240), (18, 20, 24)); g = ImageDraw.Draw(w)
g.text((40, 24), 'The 1986 GIME on a composite TV', font=font(56), fill=(240, 244, 236))
w.paste(Image.open(boot).convert('RGB').crop((190, 46, 822, 506)).resize((1160, 844), Image.LANCZOS), (40, 116))
for im, y, t in ((np.concatenate(rows), 116, 'All 64 colours, four frames'), (fine, 566, 'Black and white 640-dot patterns: the TV sees colours')):
    w.paste(Image.fromarray(im).resize((700, 390), 0), (1220, y)); g.text((1220, y + 396), t, font=font(24), fill=(190, 196, 188))
y = 1018
for t, n, f in (('Decoded from the one-pin composite signal of the simulated chip, as a TV does it. The colours follow those Luc Dion photographed', 28, (225, 230, 222)),
                ('on a real 1986 machine, and the sync times equal the ones measured there.', 28, (225, 230, 222)),
                ('Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor.  Measurements: Luc Dion (gime-measurements, CC BY 4.0).', 24, (150, 156, 150)),
                ('BASIC is by Tandy, Microsoft and Microware; the ROM is not part of the project.', 24, (150, 156, 150)), ('github.com/brazilofmux/gime-die', 26, (120, 200, 140))):
    g.text((40, y), t, font=font(n), fill=f); y += n + 14
w.save(dest, optimize=True)
