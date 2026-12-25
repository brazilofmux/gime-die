# The whole 1986 chip (gime86_chip.v) on a model of the CoCo 3 board, driven by nothing but 6809 bus cycles (sim86_chip.cc).
# 1. MEMORY: thousands of random reads and writes, with the mapper, task, ROM map, all-RAM, constant RAM and speed changed on the way. Every byte read,
#    every device select code and the whole RAM at the end must equal a model written here from the documentation.
#    Empty registers give the byte of the cycle before (NOTES, "EMPTY REGISTERS"; measured by Leep and Luc Dion).
# 2. PICTURES: the video registers, palette and SAM bits are set by processor writes, and the processor keeps the bus busy while the frame is drawn.
#    Every dot must equal the documented picture of check_frame86.py.
# 3. INTERRUPTS AND TIMER: periods and flags as documented and as measured on 1986 chips by Luc Dion (gime-measurements, CC BY 4.0).
# 4. PALETTE MARK: a palette access in the picture shows for one processor cycle (measured by Luc Dion on a 1986).
# 5. START ADDRESS: how late in the frame a write to FF9D still counts (measured by Luc Dion).
# Not tested: that registers open only while E is high. Here all address lines change at once, so an early write leaves the same value.
# Broken copies must fail. `quick` leaves them out. Needs what check_frame86.py needs.
import os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import check_frame86 as F
C = 'gime86_chip.v'; FILES = [C, 'gime87_irqclr.v'] + F.FILES
PLUS, MARK = 2, 8                                                              # check_chip87.py sets 1 and 6: timer period N + PLUS, palette mark in dots at 1.79 MHz
FONT = os.path.join(F.root, 'rom', 'gimecharset.bin')

def sim(d, tag, script, ram):
    o = os.path.join(d, tag); os.mkdir(o); g = random.Random(6809)
    np.asarray(ram, np.uint8).tofile(o + '/ram')
    r = subprocess.run([d + '/sim', o + '/ram', FONT, d + '/../rom', d + '/../cart', o], input='\n'.join(script) + '\n', capture_output=True, text=True, timeout=100)
    return [l.split() for l in r.stdout.splitlines()], o

class Coco3:                                                                    # the documented machine, for memory only
    def __init__(s, ram, rom, cart): s.ram = bytearray(ram); s.rom, s.cart = rom, cart; s.mmu = [0] * 16; s.r90 = s.task = s.ty = 0; s.left = 0; s.pal = [0] * 16
    def where(s, a):
        fe = a >> 8 == 0xfe
        if a >= 0xff00: return None
        if s.r90 & 0x40 and not (fe and s.r90 & 8): return s.mmu[s.task * 8 + (a >> 13)] << 13 | a & 0x1fff
        return 0x70000 | a
    def isram(s, a):
        p = s.where(a); return p is not None and (p < 0x78000 or s.ty or a >> 8 == 0xfe and s.r90 >> 3 & 1)
    def code(s, a, rd):                                                         # the 74LS138's outputs: 0 ROM, 1 CTS, 2 PIA, 4 5 FF40-FF5F, 6 SCS, 7 none, 3 not used
        if a >= 0xffe0: return 0 if rd else 7
        if a >= 0xff80: return 7
        if a >= 0xff00:
            k = a >> 4 & 7
            if k == 5 or k == 4 and s.r90 & 4: return 6
            return 4 + (a >> 3 & 1) if k == 4 else 2 if k in (0, 2) else 3
        if s.isram(a) or not rd: return 7
        m = s.r90 & 3; return (s.where(a) >> 14 & 1) if m < 2 else m - 2
    def read(s, a):
        c = s.code(a, True); hi = s.left & 0xc0
        if c == 0: s.left = s.rom[a & 0x7fff]
        elif c == 1: s.left = s.cart[a & 0x7fff]
        elif s.isram(a): s.left = s.ram[s.where(a)]
        elif 0xffa0 <= a < 0xffb0: s.left = hi | s.mmu[a & 15]
        elif 0xffb0 <= a < 0xffc0: s.left = hi | s.pal[a & 15]
        return s.left, c
    def write(s, a, d):
        s.left = d
        if s.isram(a): s.ram[s.where(a)] = d
        elif a == 0xff90: s.r90 = d
        elif a == 0xff91: s.task = d & 1
        elif 0xffa0 <= a < 0xffb0: s.mmu[a & 15] = d & 63
        elif 0xffb0 <= a < 0xffc0: s.pal[a & 15] = d & 63
        elif a & 0xfffe == 0xffde: s.ty = a & 1

def memory(d, seed, n=6000):
    g = random.Random(seed); ram = bytes(g.randrange(256) for _ in range(1 << 19)); c = Coco3(ram, ROM, CART); s, want = [], []
    def w(a, v): s.append('W %x %x' % (a, v)); c.write(a, v)
    def r(a): s.append('R %x' % a); want.append((a,) + c.read(a))
    for i in range(16): w(0xffa0 + i, g.randrange(64)); w(0xffb0 + i, g.randrange(256))
    recent = [0x1234]
    for _ in range(n):
        k = g.random(); a = g.choice(recent) if g.random() < .3 else g.randrange(0xff00) if g.random() < .85 else g.randrange(0xfe00, 0xff00)
        if k < .4: r(a)
        elif k < .75: w(a, g.randrange(256)); recent = (recent + [a])[-12:]
        elif k < .80: w(0xffa0 + g.randrange(16), g.randrange(56, 64) if g.random() < .4 else g.randrange(256))
        elif k < .83: w(0xff90, g.randrange(256) & 0x4f | g.choice([0x40, 0]))
        elif k < .85: w(0xff91, g.randrange(256))
        elif k < .87: w(0xffd8 + g.randrange(2), g.randrange(256))
        elif k < .89: w(0xffde + g.randrange(2), g.randrange(256))
        elif k < .92: r(g.choice([0xffa0, 0xffb0]) + g.randrange(16))
        elif k < .93: w(0xffb0 + g.randrange(16), g.randrange(256))
        elif k < .97: r(g.choice([x for x in range(0xff00, 0x10000) if x & 0xfffe != 0xff92]))
        else: w(g.choice([0xff98, 0xff99, 0xff9a, 0xff9c, 0xff9d, 0xff9e, 0xff9f, 0xffc0 + g.randrange(20)]), g.randrange(256))
    s.append('DUMP end'); got, o = sim(d, 'mem%d' % seed, s, list(ram)); got = [(int(x[1], 16), int(x[2], 16), int(x[3])) for x in got if x[0] == 'R']
    if len(got) != len(want): return '%d reads, not %d' % (len(got), len(want))
    bad = [(x, y) for x, y in zip(got, want) if x != y]
    if bad: return '%d of %d reads wrong, first got %04x %02x %d, want %04x %02x %d' % ((len(bad), len(want)) + bad[0][0] + bad[0][1])
    end = np.fromfile(o + '/end.bin', np.uint8); return '' if bytes(end) == bytes(c.ram) else '%d RAM bytes wrong at the end' % (end != np.frombuffer(bytes(c.ram), np.uint8)).sum()

def setup(r):                                                                   # the writes a program would make for one of check_frame86.py's jobs
    s = ['W ffd9 0', 'W ffa%x %x' % (0, 0)]; coco = r.get('coco', 0)
    s += ['W ff23 4', 'W ff22 %x' % r.get('ff22', 0), 'W ff23 0', 'W ff22 %x' % (r.get('ff22', 0) ^ 255)] if coco else []       # the last write must not arrive: bit 2 of FF23 is 0
    s += ['W ffb%x %x' % (i, c) for i, c in enumerate(F.PAL)]
    s += ['W %s %x' % (k, r.get(k, 0)) for k in ('ff98', 'ff99', 'ff9a', 'ff9c', 'ff9d', 'ff9e', 'ff9f')]
    s += ['W %x 0' % (0xffc0 + 2 * i + (r.get('v', 0) >> i & 1)) for i in range(3)] + ['W %x 0' % (0xffc6 + 2 * i + (r.get('f', 0) >> i & 1)) for i in range(7)]
    return s + ['W ffa%x %x' % (i, 8 * i + 3) for i in range(8)] + ['W ff90 %x' % (coco << 7 | 0x40)]
def frame(d, job):
    name, r = job; g = random.Random(name); s = setup(r) + ['CAP pic']; fast = True
    for i in range(62000):                                                      # rewrite bytes with their own value, read everywhere, change speed
        k = g.random(); a = g.randrange(0xe000); p = (8 * (a >> 13) + 3) << 13 | a & 0x1fff
        if k < .5: s.append('B %x' % a)
        elif k < .96: s.append('W %x %x' % (a, F.ram[p]))
        elif k < .9605: s.append('W ffd%d 0' % (8 + g.randrange(2)))
        else: s.append('B %x' % g.choice([0xffa3, 0xff92, 0xffff, 0x9000, 0xff20, 0xff98]))
    out, o = sim(d, 'f_' + name, s + ['W ffd9 0', 'WAIT', 'DUMP end'], F.ram)
    if bytes(np.fromfile(o + '/end.bin', np.uint8)) != bytes(F.ram): return 'RAM changed'
    raw = np.fromfile(o + '/pic.bin', np.uint8); return min((F.compare(name, dict(r, blink=b), raw) for b in (0, 1)), key=len)

def pins(d, tag, s):
    out, _ = sim(d, tag, s, F.ram); t = [(int(x[1]), int(x[2])) for x in out if x[0] == 'PINS']; return out, t
def falls(t, bit):                                                              # times at which the pin goes low
    r, was = [], 1
    for when, p in t:
        now = p >> bit & 1
        if was and not now: r.append(when)
        was = now
    return r
def period(t, bit):                                                             # the smallest gap, if all are multiples of it: the reading loop here is not always fast enough, and an edge during the clear is lost
    g = gaps(t, bit); return g if g == 'too few' or any(x % g[0] for x in g) else g[0]
def gaps(t, bit):                                                               # clocks between interrupts. The first gap is left out: an enable bit set while its event is high gives a flag at once
    x = [int(v) for v in np.diff(falls(t, bit))][1:]; return sorted(set(x)) if len(x) > 1 else 'too few'
def interrupts(d):
    bad = []
    def want(what, got, right):
        if got != right: bad.append('%s: %s, not %s' % (what, got, right))
    # An edge that comes in the clear pulse just after a read is lost (inputs are therefore moved a cycle later here); the next test shows it.
    for side, (reg, master) in enumerate([('ff92', '20'), ('ff93', '10')]):
        go = ['W ffd9 0', 'W ff90 %s' % master, 'W ff98 80', 'W ff99 1a', 'W ff94 0', 'R ' + reg, 'LOG 1']; poll = ['N 3', 'B ' + reg]
        for n in (6, 100):                                                      # 279 ns clock: 8 crystal clocks; a 1986 takes N + 2
            _, t = pins(d, 't%d%d' % (side, n), ['W ff91 20'] + go + ['W %s 20' % reg, 'W ff95 %x' % n, 'W ff94 0'] + poll * 300); want('%s timer %d' % (reg, n), period(t, side), (n + PLUS) * 8)
        _, t = pins(d, 'tl%d' % side, go + ['W %s 20' % reg, 'W ff95 6', 'W ff94 0'] + poll * 2600); want(reg + ' timer 6 on the line clock', gaps(t, side), [(6 + PLUS) * 1824])
        _, t = pins(d, 'h%d' % side, go + ['W %s 10' % reg] + poll * 600); want(reg + ' horizontal border', gaps(t, side), [1824])
        _, t = pins(d, 'v%d' % side, go + ['W %s 8' % reg] + poll * 32000); want(reg + ' vertical border', gaps(t, side), [263 * 1824])
        for k in range(3):                                                      # the three pins: falling edge only, one flag a time, cleared by the read
            out, t = pins(d, 'i%d%d' % (side, k), go + ['W %s %x' % (reg, 1 << k), 'IL 0', 'N 2', 'R ' + reg, 'N 2', 'R ' + reg, 'N 2', 'IL 7', 'N 2', 'R ' + reg, 'N 2', 'IL %x' % (7 ^ 1 << k), 'N 2', 'R ' + reg])
            want('%s input %d' % (reg, k), ([int(x[2], 16) & 63 for x in out if x[0] == 'R'][1:], len(falls(t, side)), len(falls(t, 1 - side))), ([1 << k, 0, 0, 1 << k], 2, 0))
    out, t = pins(d, 'off', ['W ff90 0', 'W ff92 1', 'W ff93 1', 'LOG 1', 'IL 6', 'N 2', 'R ff92', 'R ff93']); want('master enables off', ([int(x[2], 16) & 63 for x in out if x[0] == 'R'], len(t)), ([1, 1], 0))
    out, t = pins(d, 'lost', ['W ff90 20', 'W ff92 1', 'R ff92', 'IL 6', 'N 2', 'R ff92']); want('edge in the clear pulse is lost', [int(x[2], 16) & 63 for x in out if x[0] == 'R'], [0, 0])
    # Luc Dion, section 1: FF95 alone, timer stopped at 0: it starts, first expiry after N + 2. FF94 clears nothing else.
    _, t = pins(d, 'alone', ['W ffd9 0', 'W ff90 20', 'W ff91 20', 'W ff95 0', 'W ff94 0', 'W ff92 20', 'N 20', 'R ff92', 'LOG 1', 'N 400', 'W ff95 32'] + ['N 3', 'B ff92'] * 100); want('stopped at 0: nothing, then FF95 alone starts it', gaps(t, 0), [(50 + PLUS) * 8])
    return '; '.join(bad)

def start(d):                                                                   # FF9D written 435 and 480 cycles after field sync (Luc Dion, gime-measurements section 4)
    ram = np.zeros(1 << 19, np.uint8); ram[0x40000:0x60000] = 255; got = []
    for wait in (435, 480, 4500):                                               # the last one: inside the picture
        s = ['W ffd9 0', 'W ffb0 1', 'W ffbf 2', 'W ff98 80', 'W ff99 7e', 'W ff9d 0', 'W ff91 0', 'W ff90 0', 'CAP sync', 'WAIT', 'CAP pic', 'WAIT', 'CAP pic']   # tallest picture, as in Luc's test
        # field sync begins about 96 cycles before the line sync at which a recording begins and ends; the frame recorded is the one after the next
        s += ['N %x' % (263 * 114 - 96 + wait), 'W ff9d 80', 'WAIT']
        _, o = sim(d, 'st%d' % wait, s, ram); f = np.fromfile(o + '/pic.bin', np.uint8); seen = set(f[(f & 64) > 0] & 63); got.append('new' if seen == {2} else 'old' if seen == {1} else 'mixed')
    return '' if got == START else 'FF9D 435, 480, 4500 cycles after field sync: %s, not %s' % (got, START)

START = ['new', 'new', 'old']                                                   # a 1987: ['new', 'old', 'old']
def mark(d):
    bad = []
    for fast in (0, 1):
        for what in ('W ffb5 2a', 'B ffb5'):
            tag = 'mark%d%s' % (fast, what[0]); s = ['W ffd9 0'] + ['W ffb%x 0' % i for i in range(16)] + ['W ffb5 2a', 'W ff98 80', 'W ff99 1e', 'W ff9d 0', 'W ff91 0', 'W ff90 0', 'W ffd%d 0' % (8 + fast), 'CAP sync', 'WAIT', 'CAP pic', 'N %x' % (22500 * (1 + fast)), what, 'WAIT']
            _, o = sim(d, tag, s, [0] * (1 << 19)); f = np.fromfile(o + '/pic.bin', np.uint8); on = np.where((f & 64 > 0) & (f & 63 == 0x2a))[0]
            n = (len(on), int(on[-1] - on[0] + 1) if len(on) else 0); right = MARK * (2 - fast)
            if n != (right, right): bad.append('%s at %s MHz: %s dots, not %d' % (what, ['0.89', '1.79'][fast], n, right))
    return '; '.join(bad)

pick = [j for j in F.jobs if j[0] in ('gfx_16b_2c', 'gfx_40b_4c', 'gfx_80b_16c', 'gfx_160b_16c', 'text_40_attr', 'text_80_attr', 'text_32_plain', 'height5', 'hven', 'xoff', 'old_90', 'old_e0', 'old_f0', 'oldtext_00', 'oldtext_10', 'oldtext_30')]
def tests(few=False):
    t = [('memory, seed %d' % k, memory, k) for k in range(1, 2 if few else 5)] + [('picture ' + j[0], frame, j) for j in pick if not few or j[0] in ('text_80_attr', 'old_90')]
    return t + [('interrupts and timer', interrupts, None), ('palette mark', mark, None), ('start address', start, None)]
def one(d, t): return t[0], t[1](d, t[2]) if t[2] is not None else t[1](d)

if __name__ == '__main__':
    g = random.Random(3); ROM = bytes(g.randrange(256) for _ in range(32768)); CART = bytes(g.randrange(256) for _ in range(32768))
    assert len(pick) == 16
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as pool:
        open(tmp + '/rom', 'wb').write(ROM); open(tmp + '/cart', 'wb').write(CART); bad = 0
        make = lambda k, change=None: F.build(tmp, k, '', change, 'gime86_chip', FILES, 'sim86_chip.cc')
        d = make('chip')
        for n, e in pool.map(lambda t: one(d, t), tests()): bad += bool(e); print('%-24s %s' % (n, e or 'right'), flush=True)
        broken = [] if 'quick' in sys.argv else [
            ('bytes of a pair exchanged on the way to the processor', (C, '.a0(a[0]), .open(open)', '.a0(~a[0]), .open(open)')),
            ('processor gets a RAM slot at the slow rate only', (C, '.cpu_fast(fast)', ".cpu_fast(1'b0)")),
            ('task bit not connected', (C, '.tr(ff91[0])', ".tr(1'b0)")),
            ('interrupt flags not cleared by the read', (C, '.clr92(~c92_n)', ".clr92(1'b0)")),
            ('timer on the other clock', (C, '.tins(ff91[5])', '.tins(~ff91[5])')),
            ('FF22 taken without asking FF23', (C, 'wr22 & ddr', 'wr22')),
            ('palette address never given to the processor', (C, '.pal_cpu(pal_sel)', ".pal_cpu(1'b0)")),
            ('mapper registers not picked by A0-A3', (C, '.regsel(mmu_sel)', ".regsel(1'b0)")),
            ('empty registers read as 0', (C, '.en(&ie | ram | six)', ".en(1'b1)"))]
        def brk(k):
            d = make('b%d' % k, broken[k][1]); r = []
            for t in tests(True):
                try: e = one(d, t)[1]
                except subprocess.TimeoutExpired: e = 'stands still'
                if e: r.append(t[0])
            return r
        for (what, _), f in zip(broken, pool.map(brk, range(len(broken)))): print('BROKEN: %s: %s' % (what, 'fails in ' + ', '.join(f) if f else 'STILL RIGHT')); bad += not f
        sys.exit(bool(bad))
