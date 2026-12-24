# The 1987 timer: proves the gates against "count down, reload at 0 or on a write of FF94" (YOSYS=path to override), then runs
# the cases Luc Dion measured on a real 1987 (github.com/Frozenbeefpie/gime-measurements, section 1, CC BY 4.0).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def prove(src):
    cmd = f'read_verilog {src} check_timer87.v; hierarchy -check -top check_timer87; proc; flatten; opt; sat -verify -prove ok 1 check_timer87'
    r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
code, out = prove('gime87_timer.v')
if code: print(out[-3000:]); sys.exit(1)
text = open(os.path.join(here, 'gime87_timer.v')).read(); bad = os.path.join(here, 'broken_timer87.tmp.v')
try:
    for a, b in (('c[12] | wr94', 'c[12]'), ('~(tins | wr94)', '~tins'), ('sel ? ~dat : same', 'sel ? dat : same')):
        assert text.count(a) == 1; open(bad, 'w').write(text.replace(a, b)); code, out = prove('broken_timer87.tmp.v')
        if not code or 'proof did fail' not in out: print('broken copy passed:', a); sys.exit(1)
finally:
    os.path.exists(bad) and os.remove(bad)

class T:                                                   # line clock; time in halves of one crystal / 8 period
    def __init__(s, n): s.n = n; s.r = n; s.ev = int(n == 0)
    def edge(s, wr=0):
        old = s.ev; s.ev = int(s.r == 0); s.r = s.n if s.r == 0 or wr else s.r - 1; return s.ev and not old
    def w95(s, v): s.n = s.n & 0xf00 | v
    def w94(s, v, fast=0, hs=0):                           # returns True if the event comes during the write
        s.n = s.n & 255 | (v & 15) << 8; e = 0
        for _ in range(1 if fast else 2): e |= s.edge(1)   # E is high for one crystal / 8 period at 1.79 MHz, two at 0.89
        if hs: e |= s.edge(1)                              # back to sync while it is high: one more edge. It still loads (see NOTES)
        return bool(e)
def first(t): return next(i for i in range(1, 9000) if t.edge())
def run(n, *w):
    t = T(n)
    for x in w: x(t)
    return first(t), first(t)
E = lambda t: t.edge()
N = 6; f5 = [E] * 5
want = {
 'stopped, FF95 then FF94':       (run(0, lambda t: t.w95(N), lambda t: t.w94(0)), (N + 1, N + 1)),
 'stopped, line edge between':    (run(0, lambda t: t.w95(N), E, lambda t: t.w94(0)), (N + 1, N + 1)),
 'stopped, FF95 alone':           (run(0, lambda t: t.w95(N)), (N + 2, N + 1)),
 'stopped, STD FF94':             (run(0, lambda t: t.w94(0), lambda t: t.w95(N)), (N + 2, N + 1)),
 'running, FF94 alone':           (run(20, *f5, lambda t: t.w94(0)), (21, 21)),
 'running, FF94 during sync':     (run(20, *f5, lambda t: t.w94(0, 1, 1)), (21, 21)),
}
for fast, hs, now in ((0, 0, True), (0, 1, True), (1, 1, True), (1, 0, False)):   # write 0 to a running timer
    t = T(20); [t.edge() for _ in f5]; t.w95(0); e = t.w94(0, fast, hs)
    want[f'write 0, fast={fast} sync={hs}'] = ((e, e or t.edge() == 1), (now, True))
wrong = [k for k, (a, b) in want.items() if a != b]
print('proved,', len(want), 'measured cases agree' if not wrong else f'cases, WRONG: {wrong} {[want[k] for k in wrong]}'); sys.exit(bool(wrong))
