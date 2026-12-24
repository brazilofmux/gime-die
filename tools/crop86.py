# Annotated metal crop, any box in metal coordinates. usage: crop86.py x0 y0 x1 y1 out.png [width=1700] [stitch] [x,y,label ...]
import sys, os
from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS = None
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(f'{G}/tiles86/stitch_origins.txt') if l.strip() and l[0] != '#'}
x0, y0, x1, y1 = map(int, sys.argv[1:5]); out = sys.argv[5]; rest = sys.argv[6:]; w = next((int(a) for a in rest if a.isdigit()), 1700); st = next((a for a in rest if a in O), None); marks = [a.split(',') for a in rest if a.count(',') == 2]
def room(n):
    im = Image.open(f'{G}/tiles86/{n}.png'); ox, oy = O[n]; return min(x0 - ox, y0 - oy, ox + im.width / 2.52 - x1, oy + im.height / 2.52 - y1)
n = st or max((k for k in O if os.path.exists(f'{G}/tiles86/{k}.png')), key=room); ox, oy = O[n]
im = Image.open(f'{G}/tiles86/{n}.png').convert('L').crop([int(q * 2.52) for q in (x0 - ox, y0 - oy, x1 - ox, y1 - oy)]); k = w / (x1 - x0); im = im.resize((w, int((y1 - y0) * k)), Image.LANCZOS).convert('RGB'); d = ImageDraw.Draw(im)
s = 100 if x1 - x0 > 500 else 50
for x in range((x0 // s + 1) * s, x1, s): d.line(((x - x0) * k, 0, (x - x0) * k, 10), fill=(255, 80, 0), width=2); d.text(((x - x0) * k + 3, 0), str(x), fill=(255, 255, 0))
for y in range((y0 // 50 + 1) * 50, y1, 50): d.line((0, (y - y0) * k, 10, (y - y0) * k), fill=(255, 80, 0), width=2); d.text((12, (y - y0) * k - 5), str(y), fill=(255, 255, 0))
for x, y, t in marks: u, v = (float(x) - x0) * k, (float(y) - y0) * k; d.ellipse((u - 14, v - 14, u + 14, v + 14), outline=(255, 40, 40), width=2); d.text((u + 16, v - 16), t, fill=(0, 255, 255))
im.save(out); print(n, im.size, 'room %.0f' % room(n))
