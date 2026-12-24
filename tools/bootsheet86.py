# Puts three pictures of verilog/boot86.py on one sheet with credits. usage: bootsheet86.py a.png b.png c.png out.png
import sys
from PIL import Image, ImageDraw, ImageFont
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
a, b, c = [Image.open(f).convert('RGB') for f in sys.argv[1:4]]
w = Image.new('RGB', (1960, 1330), (18, 20, 24)); d = ImageDraw.Draw(w)
d.text((40, 24), 'BASIC boots on the 1986 GIME, read from its die', font=font(56), fill=(240, 244, 236))
w.paste(a.crop((190, 46, 822, 506)).resize((1264, 920), 0), (40, 116))
for im, box, y in ((b, (130, 0, 912, 526), 116), (c, (130, 46, 878, 506), 586)):
    im = im.crop(box).resize((596, 450), Image.LANCZOS); w.paste(im, (1324, y))
y = 1066
for t, n, f in (('The Color Computer 3 ROM starts up, and BASIC answers. A program plays the processor and the board; the video chip is', 28, (225, 230, 222)),
                ('the logic read from photos of the 1986 silicon, and it makes every dot. PEEK(&HFF80) gives 126, as on a real 1986 machine.', 28, (225, 230, 222)),
                ('Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor.  Measurements on real machines: Luc Dion, Daniel Spears, Craig, Leep.', 24, (150, 156, 150)),
                ('Board schematic: Ty Sopko.  BASIC is by Tandy, Microsoft and Microware; the ROM is not part of the project.', 24, (150, 156, 150)),
                ('github.com/brazilofmux/gime-die', 26, (120, 200, 140))):
    d.text((40, y), t, font=font(n), fill=f); y += n + 14
w.save(sys.argv[4], optimize=True)
