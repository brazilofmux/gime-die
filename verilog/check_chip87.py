# The whole 1987 chip (gime87_chip.v), driven by nothing but 6809 bus cycles: the tests of check_chip86.py with the 1987's own numbers.
# Measured on real 1987 chips, all by Luc Dion (gime-measurements, CC BY 4.0) and in part by Daniel Spears (gime-data, CC BY-SA 4.0): timer period N + 1, palette
# mark 3/4 of a processor cycle, start address taken in field sync (a write 435 cycles after its start counts, 480 is too late), a carry too many in 32-byte rows.
# Broken copies must fail. `quick` leaves them out. Needs what check_frame86.py needs.
import random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import check_frame86 as F, check_frame87 as G, check_chip86 as C
F.YEAR = 1987; C.PLUS, C.MARK, C.START = 1, 6, ['new', 'old', 'old']
TOP = 'gime87_chip.v'; FILES = [TOP, 'gime86_chip.v'] + G.FILES                   # of gime86_chip.v only the storage cell gime86_hold is used
def make(tmp, tag, change=None): return F.build(tmp, tag, '', change, 'gime87_chip', FILES, 'sim86_chip.cc')
if __name__ == '__main__':
    g = random.Random(3); C.ROM = bytes(g.randrange(256) for _ in range(32768)); C.CART = bytes(g.randrange(256) for _ in range(32768))
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as pool:
        open(tmp + '/rom', 'wb').write(C.ROM); open(tmp + '/cart', 'wb').write(C.CART); bad = 0
        d = make(tmp, 'chip')
        for n, e in pool.map(lambda t: C.one(d, t), C.tests()): bad += bool(e); print('%-24s %s' % (n, e or 'right'), flush=True)
        broken = [] if 'quick' in sys.argv else [
            ('bytes of a pair exchanged on the way to the processor', (TOP, '.late(a[0])', '.late(~a[0])')),
            ('the 1986 palette select (address alone)', ('gime87_palctl.v', 't & (e | q)', 't')),
            ('the timer load waits a clock more', ('gime87_timer.v', 'wire load = c[12] | wr94;', 'wire load = wr94;')),
            ('mapper not switched to its registers', (TOP, '.map(mmu_pg), .tr(', ".map(1'b0), .tr(")),
            ('timer on the other clock', (TOP, '.tins(ff91[5])', '.tins(~ff91[5])')),
            ('speed bit not connected', (TOP, '.r1(sam[10])', ".r1(1'b0)")),
            ('interrupt flags not cleared by the read', (TOP, '.clr93(~c93_n)', ".clr93(1'b0)")),
            ('all-RAM bit not connected', (TOP, 'wire ty = sam[11];', "wire ty = 1'b0;")),
            ('start address switched by the border on every line', ('gime87_top.v', 'gime87_step st (.border(border_d), .vsync(vs)', "gime87_step st (.border(border_d), .vsync(1'b1)")),
            ('row step after the field sync latch, not before', ('gime87_top.v', 'always @(posedge vis or posedge hs or posedge rst) if (rst) step', 'reg sd2; always @(posedge ck) sd2 <= strobe_d; always @(posedge sd2 or posedge hs or posedge rst) if (rst) step'))]
        def brk(k):
            d = make(tmp, 'b%d' % k, broken[k][1]); r = []
            for t in C.tests(True):
                try: e = C.one(d, t)[1]
                except subprocess.TimeoutExpired: e = 'stands still'
                if e: r.append(t[0])
            return r
        for (what, _), f in zip(broken, pool.map(brk, range(len(broken)))): print('BROKEN: %s: %s' % (what, 'fails in ' + ', '.join(f) if f else 'STILL RIGHT')); bad += not f
        sys.exit(bool(bad))
