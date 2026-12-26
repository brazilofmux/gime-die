# The three screens of demo86.py once more, but drawn by the traced cells themselves: the joined netlist of netlist/check_joined86.py (the blocks composite video, bus and device select draw nothing here and are not counted in the title), started from power-on and programmed over the data bus.
# Not cells: the crystal, the RAM on the board, the font ROM, and the mapper and palette memories. usage: netpic86.py out.png        needs clang (cc) and the die photo in "1986 GIME/"
import os, subprocess, sys, tempfile
import numpy as np
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.abspath(sys.argv[1])
demo = open(root + '/tools/demo86.py').read();
demo = demo.replace("by the chip\\'s own logic, in Verilog:", 'by 1,227 cells traced from the die:').replace('63 video settings tested, every dot right.', '7 million dots checked, all of them right.')
a = demo.index('with tempfile.TemporaryDirectory() as tmp:'); b = demo.index('def screen(n, h):'); D = {'__file__': root + '/tools/demo86.py'}; exec(demo[:a], D); jobs, ram, rom = D['jobs'], D['ram'], D['rom']
src = open(root + '/netlist/check_joined86.py').read(); sys.path.insert(0, root + '/netlist'); J = {'__file__': root + '/netlist/check_joined86.py', '__name__': 'x'}

# the settings of each screen, as register values
R = {n: {0x90: r.get('coco', 0) << 7, 0x91: 0x20, 0x92: 0, 0x93: 0, 0x94: 15, 0x95: 255, 0x98: r.get('ff98', 0), 0x99: r.get('ff99', 0), 0x9A: r.get('ff9a', 0), 0x9C: r.get('ff9c', 0), 0x9D: r.get('ff9d', 0), 0x9E: r.get('ff9e', 0), 0x9F: 0, 0x22: r.get('ff22', 0)} for n, r in jobs}
cut = src.index('BAD = {'); src = src[:cut]
def r(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:70]); src = src.replace(a, b)
r("mode = lambda lane:", """for k_ in REGS:                                                         # every lane 0-2 gets the values of its screen, the others those of screen 0
    for b_ in range(8): VAL[k_, b_] = sum((WANT[min(l, 2) if l < 3 else 0][k_] >> b_ & 1) << l for l in range(64))
val = lambda r, b: f'{VAL[r, b]}ull'
PX = [[sum((WANTP[l if l < 3 else 0][i] >> b & 1) << l for l in range(64)) for b in range(8)] for i in range(16)]
VS = {'sr1': 0, 'sty': 0}
mode = lambda lane:""")
r("def bus():", "def bus(): return PROGRAM()\ndef bus_():")
J['WANT'] = [R[n] for n, _ in jobs]; J['WANTP'] = [[r_.get('p%x' % i, 0) for i in range(16)] for _, r_ in jobs]
exec(src[:src.index('def code(cells):')], J)
def PROGRAM():                                                              # the program: old bus(), with the SAM bits of the screens (V = 0, F as asked)
    t = J['bus_']()
    for i, k in enumerate(J['SAMB']):
        if k is None: continue
        v = [(jobs[l][1].get('v', 0) >> int(k[1]) & 1) if k[0] == 'v' else (jobs[l][1].get('f', 0) >> int(k[3:]) & 1) if k.startswith('sam') else 0 for l in range(3)]; t = t.replace(f'ab[0]={k};', f'ab[0]={sum(x << l for l, x in enumerate(v))}ull;')
    return t
J["PROGRAM"] = PROGRAM; exec(src[src.index('def code(cells):'):src.index('def run(cells')], J)
c = J['code'](J['cells'])
def s(a, b, n=1):
    global c
    assert c.count(a) == n, (c.count(a), a[:80]); c = c.replace(a, b)
s('if(t>=2000000&&t<3998720)', 'if(0)', c.count('if(t>=2000000&&t<3998720)')); s('if(!(t&8191)&&(', 'if(0&&('); s('long T=4800000', 'long T=3860000')
i = c.index('rb[0]=ad'); j = c.index('u64 fa[10]=', i); k = c.index('fp[0]=', j)
while c[i - 1] not in ';}': i -= 1
e = c.index('}', c.index('fp[4]=', k))
at, IN, I = J['at'], J['IN'], None
c = c[:i] + 'for(int b=0;b<8;b++)rb[b]=0; for(int l=0;l<3;l++){int A=0; for(int i=0;i<19;i++)A|=(ad[i]>>l&1)<<i; for(int b=0;b<8;b++)rb[b]|=(u64)(RAM[A]>>b&1)<<l;} ' + c[j:k] + 'for(int b=0;b<5;b++)fp[b]=0; for(int l=0;l<3;l++){int A=0; for(int i=0;i<10;i++)A|=(fa[i]>>l&1)<<i; for(int b=0;b<5;b++)fp[b]|=(u64)(ROM[A]>>b&1)<<l;} ' + c[e:]
i = c.index('pd[6]={'); pins = c[i + 7:c.index('}', i)].split(',')
hs, vs = (c[c.index('u64 now[]={') + 11:c.index('};', c.index('u64 now[]={'))].split(',')[list(J['OUT']).index(x)] for x in ('hsync', 'vsync'))
s('now0=ox^vx[0];', 'if(t%4==3&&t>=2100000){ for(int l=0;l<3;l++){ int x=(' + hs + '>>l&1)<<6|(' + vs + '>>l&1)<<7; ' + ''.join(f'x|=({p}>>l&1)<<{b};' for b, p in enumerate(pins)) + ' putc(x,PIC); } } now0=ox^vx[0];')
s('int main(void){', 'static unsigned char RAM[1<<19],ROM[1024]; int main(void){ FILE*PIC=fopen("ram.bin","rb"); fread(RAM,1,sizeof RAM,PIC); fclose(PIC); PIC=fopen("rom.bin","rb"); fread(ROM,1,sizeof ROM,PIC); fclose(PIC); PIC=fopen("pic.bin","wb");')
with tempfile.TemporaryDirectory() as tmp:
    ram.tofile(tmp + '/ram.bin'); rom.tofile(tmp + '/rom.bin'); open(tmp + '/a.c', 'w').write(c); subprocess.run(['cc', '-O2', '-w', '-o', tmp + '/a', tmp + '/a.c'], check=True)
    subprocess.run([tmp + '/a'], cwd=tmp, stdout=subprocess.DEVNULL, check=True); raw = np.fromfile(tmp + '/pic.bin', np.uint8).reshape(-1, 3)
from PIL import Image, ImageDraw, ImageFont
def frame(l):                                                          # the 263 lines after the first field sync; every line starts at its sync
    x = raw[:, l]; v = np.flatnonzero(np.diff((x >> 7 & 1).astype(int)) == 1)[0] + 1; h = np.flatnonzero(np.diff((x >> 6 & 1).astype(int)) == 1) + 1; h = h[h >= v - 456][0]; return ~x[h:h + 912 * 263].reshape(263, 912) & 63      # the driver inputs are the inverse of the pins
def screen(l, height):                                                 # the visible part, with the dots' true shape (14.32 MHz against 12.27)
    f = frame(l); f = f[18:18 + 240, 150:150 + 740]; p = np.stack([((f >> 5 - i & 1) * 2 + (f >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8)
    return Image.fromarray(p).resize((740 * 4, 240 * 8), 0).resize((round(740 * .857 * height / 480), height), Image.LANCZOS)
big, a, b = screen(0, 1100), screen(1, 540), screen(2, 540); W = big.width + a.width + 100
Z = Image.new('RGB', (W, 1370), (18, 20, 24)); g = ImageDraw.Draw(Z); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n); text = lambda y, t, n, c: g.text((40, y), t, font=font(n), fill=c)
text(28, f"Drawn by {sum(x[1] not in ('video86', 'bus86', 'select86', 'rest86') for x in J['cells']):,} cells traced from the die", 58, (240, 240, 235)); Z.paste(big, (40, 116)); Z.paste(a, (big.width + 60, 116)); Z.paste(b, (big.width + 60, 676))
text(1236, '1986 Tandy Color Computer 3 GIME (TCC1014). Every gate and flip-flop between crystal and RGB pins is one cell on the chip, joined by the wires seen in the photos.', 26, (225, 225, 220))
text(1274, 'Not cells: the RAM on the board, the font ROM, the mapper and palette memories.  Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor.', 26, (170, 174, 178))
text(1312, 'github.com/brazilofmux/gime-die', 26, (120, 190, 140)); Z.save(out); print(Z.size)
