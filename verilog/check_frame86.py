# The joined 1986 chip (gime86_top.v) draws whole frames; every dot is compared with the DOCUMENTED picture, drawn here from the register values.
# Clocks, counters, address, RAM cycle, fetch, load, letters, colours, palette, border: all from the modules, none told what the others do.
# Three things are not as documented but as MEASURED on real 1986 chips: the lost carry in 40-byte rows (Luc Dion, Craig), the step of 16 in 20-byte
# rows, and 16 colours in 16- and 20-byte rows, where a byte fills the left half of its space (both Luc Dion, gime-measurements, CC BY 4.0).
# Broken copies of the chip must fail. `quick` as argument leaves them out.
# Needs clang++ (or CXX) and yosys (YOSYS=path). Builds in a temporary folder. `keep=DIR` as argument keeps the pictures as PNG there.
import os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
yosys = os.environ.get('YOSYS', 'yosys'); cxx = os.environ.get('CXX', 'clang++')
keep = next((a[5:] for a in sys.argv[1:] if a.startswith('keep=')), None)
FILES = ['gime86_top.v'] + sorted(f for f in os.listdir(here) if f.startswith('gime_') and f.endswith('.v')) + ['gime87_lines.v', 'ring_taps.v']   # check_chip86.py uses build() too

def include():
    for base in (os.environ.get('CXXRTL_INCLUDE'), os.path.join(os.path.dirname(os.path.dirname(yosys)), 'lib'), os.path.join(os.path.dirname(os.path.dirname(yosys)), 'share')):
        for d, _, f in os.walk(base) if base and os.path.isdir(base) else ():
            if 'cxxrtl.h' in f: return os.path.dirname(d)
    sys.exit('cxxrtl.h not found, set CXXRTL_INCLUDE')
def build(tmp, tag, params='', change=None, top='gime86_top', files=None, bench='sim86_top.cc'):
    files = files or FILES
    d = os.path.join(tmp, tag); os.mkdir(d)
    for f in files:
        s = open(os.path.join(here, f)).read()
        if change and f == change[0]:
            assert s.count(change[1]) == 1, change; s = s.replace(change[1], change[2])
        open(os.path.join(d, f), 'w').write(s)
    r = subprocess.run([yosys, '-q', '-p', 'read_verilog %s; hierarchy -check -top %s %s; proc; flatten; opt_clean; write_cxxrtl top.cc' % (' '.join(files), top, params)], cwd=d, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout[-2000:] + r.stderr[-2000:])
    subprocess.run([sys.executable, os.path.join(root, 'tools', 'cxxfix.py'), 'top.cc'], cwd=d, check=True, capture_output=True)
    subprocess.run([cxx, '-std=c++14', '-O2', '-w', '-DTOP=p_' + top.replace('_', '__'), '-I' + include(), '-I' + d, os.path.join(here, bench), '-o', os.path.join(d, 'sim')], check=True)
    return d
def run(d, jobs, side=4):
    parts = [jobs[i::side] for i in range(side)]; ps = []
    for p in parts:
        ps.append(subprocess.Popen([os.path.join(d, 'sim'), os.path.join(tmp, 'ram.bin'), os.path.join(root, 'rom', 'gimecharset.bin'), d], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True))
        ps[-1].stdin.write('\n'.join(' '.join([n] + ['%s=%x' % kv for kv in r.items()]) for n, r in p) + '\n'); ps[-1].stdin.close()
    for p in ps: assert p.wait() == 0
    return {n: np.fromfile(os.path.join(d, n + '.bin'), np.uint8) for n, _ in jobs}

rnd = random.Random(1986); ram = np.array([rnd.randrange(256) for _ in range(1 << 19)], np.uint8)
rom = np.fromfile(os.path.join(root, 'rom', 'gimecharset.bin'), np.uint8)
PAL = [(i * 43 + 7) % 64 for i in range(16)]                                    # as in sim86_top.cc
BYTES = [16, 20, 32, 40, 64, 80, 128, 160]; HEIGHT = {0: 192, 1: 199, 3: 225}; HEIGHT50 = {0: 192, 1: 201, 3: 225}
LPR = [1, 1, 2, 8, 9, 10, 11, 0]; UNDER = [-1, -1, -1, 7, 8, 8, 9, 9]
OLD = {0x80: (1, 16, 3, 2), 0x90: (1, 16, 3, 1), 0xa0: (2, 32, 3, 2), 0xb0: (3, 16, 2, 1), 0xc0: (4, 32, 2, 2), 0xd0: (5, 16, 1, 1), 0xe0: (6, 32, 1, 2), 0xf0: (6, 32, 1, 1)}

def bits(byte, n):                                                              # n bits per pixel, leftmost first
    return [(byte >> s) & ((1 << n) - 1) for s in range(8 - n, -1, -n)]
YEAR = 1986                                                                    # check_frame87.py sets 1987
def picture(r):                                                                 # palette numbers, 640 or 512 dots wide
    g = lambda k: r.get(k, 0)
    lpf = g('ff99') >> 5 & 3; lines = (HEIGHT50 if g('ff98') >> 3 & 1 else HEIGHT)[lpf]; coco = g('coco'); code = g('ff98') & 7
    wide = not coco and g('ff99') >> 2 & 1; dots = 640 if wide else 512; out = np.zeros((lines, dots), np.uint8)
    hres, cres = g('ff99') >> 2 & 7, g('ff99') & 3
    addr = g('ff9d') << 11 | g('ff9e') << 3
    if coco: addr = (g('ff9d') >> 5 << 16) | g('f') << 9 | (g('ff9e') & 63) << 3
    kind = 'old' if coco else 'gfx' if g('ff98') >> 7 else 'text'
    first = g('ff9c')
    if kind == 'old':
        css = g('ff22') >> 3 & 1; old = g('ff22') & 0xf0
        if old & 0x80: _, per, high, bpp = OLD[old]; row_first = 0
        else: per, high = 32, 12
    elif kind == 'gfx': per, high, bpp = BYTES[hres], LPR[code], 1 << cres
    else: per = (80 if hres & 1 else 64) if hres & 4 else (40 if hres & 1 else 32); high = LPR[code]; attr = cres & 1; per <<= attr
    stride = 256 if g('ff9f') & 128 else 16 if kind == 'gfx' and per == 20 else per; row = first
    if kind == 'old' and old & 0x80: row = 0                                   # BASIC's $0F in FF9C; heights as documented for the old modes
    for y in range(lines):
        base = addr + (g('ff9f') & 127) * 2; data = ram[(base + np.arange(per)) & 0x7ffff]
        if kind == 'gfx' or kind == 'old' and old & 0x80:
            p = np.array([bits(int(b), bpp) + [0, 0] * (bpp == 4 and per <= 20) for b in data]).ravel()
            if kind == 'old': p = p + (8 + 2 * css if bpp == 1 else 4 * css)
        elif kind == 'text':
            p = []
            for c, a in (zip(data[::2], data[1::2]) if attr else ((c, 0) for c in data)):
                dot = bits(int(rom[(int(c) & 127) * 8 + row]) << 2 if row < 8 else 0, 1)
                if attr:
                    a = int(a); lit = not a >> 7 or g('blink')
                    if a >> 6 & 1 and row == UNDER[code]: dot = [1] * 8
                    if not lit: dot = [0] * 8
                    p += [8 + (a >> 3 & 7) if d else a & 7 for d in dot]
                else: p += dot
        else:
            p = []; line = (row + 1) & 15                                       # 0-11 in the 12-line row
            for c in map(int, data):
                if c & 128:
                    q = c & 15; l, rr = (q >> 3 & 1, q >> 2 & 1) if line < 6 else (q >> 1 & 1, q & 1); col = c >> 4 & 7
                    p += [col if l else 8] * 4 + [col if rr else 8] * 4; continue
                s = c & 63; ch = s if s >= 32 else (s + 96 if old & 0x10 and not c >> 6 & 1 else s + 64)
                dot = bits(int(rom[ch * 8 + row]) << 2 if row < 8 else 0, 1)
                inv = not c >> 6 & 1                                            # codes 0-63: letters light on dark
                if old & 0x10 and s < 32 and not c >> 6 & 1: inv = 0            # small letters
                if old & 0x20: inv = not inv
                p += [12 + 2 * css + (d if inv else 1 - d) for d in dot]
        p = np.array(p); out[y] = np.repeat(p, dots // len(p)) if len(p) <= dots else p[::len(p) // dots]
        # next line
        end = (row + 1) % 16; step = high and (row + 1 == high if kind != 'old' or old & 0x80 else end == 11)
        if high == 1: step = True
        row = end
        if step:
            if YEAR == 1986 and stride == 40 and addr >> 3 & 31 == 27: addr -= 256   # the 1986's lost carry
            if YEAR == 1987 and stride == 32 and addr >> 3 & 31 == 27: addr += 256   # the 1987's carry too many
            addr += stride; row = (15 if kind == 'old' and not old & 0x80 else 0)
    return out

def compare(name, r, raw):
    f = raw.reshape(-1, 912); inside = f >> 6 & 1; ys, xs = np.where(inside.any(1))[0], np.where(inside.any(0))[0]
    want = np.array(PAL, np.uint8)[picture(r)]; lines = 314 if r.get('ff98', 0) >> 3 & 1 else 263
    if len(f) != lines: return '%d lines' % len(f)
    if len(ys) == 0 or (len(ys), len(xs)) != want.shape or ys[-1] - ys[0] + 1 != len(ys) or xs[-1] - xs[0] + 1 != len(xs): return 'window %d x %d, not %d x %d' % (len(xs), len(ys), want.shape[1], want.shape[0])
    got = f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] & 63
    if (got == want).all(): return ''
    y, x = np.argwhere(got != want)[0]; return '%d of %d dots wrong, first at line %d dot %d' % ((got != want).sum(), got.size, y, x)

jobs = []
def job(name, **r): r.setdefault('pal', 1); jobs.append((name, r))
for h in range(8):                                                              # graphics, every documented width and depth
    for c in range(3):
        if BYTES[h] * 8 >> c <= 640: job('gfx_%db_%dc' % (BYTES[h], 2 ** (1 << c)), ff98=0x81, ff99=h << 2 | c, ff9a=0x2a, ff9d=rnd.randrange(224), ff9e=0)
for h in (0, 1, 4, 5):                                                          # text
    for a in (0, 1): job('text_%d_%s' % ([32, 40, 0, 0, 64, 80][h], 'attr' if a else 'plain'), ff98=3 + rnd.randrange(4), ff99=h << 2 | a, ff9d=rnd.randrange(224), ff9e=rnd.randrange(4) * 64, blink=rnd.randrange(2))
for l in range(8): job('lpr%d' % l, ff98=l, ff99=0x15, blink=1, ff9d=l * 16)
for s in (1, 2, 5): job('scroll%d' % s, ff98=3, ff99=0x14, ff9c=s, ff9d=8)
for i, (l, z) in enumerate([(0, 0), (1, 0), (3, 0), (0, 8), (1, 8), (3, 8)]): job('height%d' % i, ff98=0x81 | z, ff99=l << 5 | 0x1a, ff9d=0x20)
job('hven', ff98=0x81, ff99=0x1a, ff9f=0x90, ff9d=0x10); job('xoff', ff98=3, ff99=0x14, ff9f=0x05); job('start', ff98=0x81, ff99=0x12, ff9d=0xd8, ff9e=0x35)
for k in OLD: job('old_%02x' % k, coco=1, ff22=k | rnd.randrange(2) << 3, v=OLD[k][0], f=rnd.randrange(128), ff9c=15)
for k in (0, 8, 0x10, 0x20, 0x30): job('oldtext_%02x' % k, coco=1, ff22=k, v=0, f=rnd.randrange(128), ff9c=15)

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        ram.tofile(os.path.join(tmp, 'ram.bin')); d = build(tmp, 'chip'); res = run(d, jobs); bad = 0
        for n, r in jobs:
            e = compare(n, r, res[n]); bad += bool(e); print('%-16s %s' % (n, e or 'every dot right'))
            if keep:
                from PIL import Image
                c = res[n].reshape(-1, 912) & 63; im = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8)
                Image.fromarray(im).resize((912, 2 * len(im)), 0).save(os.path.join(keep, n + '.png'))
        print(len(jobs) - bad, 'of', len(jobs), 'right')
        some = [j for j in jobs if j[0] in ('gfx_16b_2c', 'gfx_32b_16c', 'gfx_160b_16c', 'text_80_attr', 'lpr3', 'scroll5', 'height5', 'oldtext_00', 'old_90', 'old_f0')]
        T = 'gime86_top.v'
        broken = [] if 'quick' in sys.argv else [
                ('crystal/64 and /128 not started again at the line end', '', (T, 'wire line_end = rst | hq;', 'wire line_end = rst;')),
                ('rows counted when sync begins', '', (T, 'assign tick = ~hs;', 'assign tick = hs;')),
                ('one stage of delay less in the side border', '-chparam HB 1', None),
                ('one more', '-chparam HB 3', None),
                ('start address let go before the row step', '-chparam LATE 0', None),
                ('no whole clock of delay in the ring (load pulse = count 5)', '', ('ring_taps.v', '~(t2 & ~t1)', '~(t1 & t4)')),
                ('second byte of a pair not taken', '', (T, 'strobe & s1a | p1 & s1b', 'strobe & s1a')),
                ('row and column halves of the address exchanged', '', (T, '.s1(s1), .s2(ck_n)', '.s1(~s1), .s2(ck_n)'))]
        def one(k):
            d = build(tmp, 'b%d' % k, *broken[k][1:]); res = run(d, some, 1); return [n for n, r in some if compare(n, r, res[n])]
        with ThreadPoolExecutor(4) as pool: results = list(pool.map(one, range(len(broken))))
        for (what, _, _), fails in zip(broken, results): print('BROKEN: %s: %s' % (what, 'fails in ' + ' '.join(fails) if fails else 'STILL RIGHT')); bad += not fails
        sys.exit(bool(bad))
