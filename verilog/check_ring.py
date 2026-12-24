# 1. ring_taps.v must equal the start-up ring simulated from its gates (tools/clkring86.py), and the ring must lock from every power-up state.
# 2. The load pulse against the dot clock, with the gates of gime_load.v, gime87_load.v and gime_dotclock.v: in every documented mode each
#    LOAD must contain exactly one rising edge of the dot clock, with LOAD already up before it. (YOSYS=path to override)
import json, os, subprocess, sys
from itertools import product
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'tools'))
import clkring86 as R
cmd = 'read_verilog ring_taps.v gime_load.v gime87_load.v gime_dotclock.v; proc; flatten; opt; techmap; opt_clean; write_json -'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', cmd], cwd=here, capture_output=True, text=True)
if out.returncode: print(out.stdout[-2000:] + out.stderr); sys.exit(1)
mods = json.loads(out.stdout[out.stdout.index('{'):])['modules']
G = {'$_AND_': lambda a, b: a & b, '$_OR_': lambda a, b: a | b, '$_NOT_': lambda a: 1 - a, '$_XOR_': lambda a, b: a ^ b, '$_MUX_': lambda a, b, s: b if s else a}
def ev(name, **i):
    m = mods[name]; v = {'0': 0, '1': 1, 'x': 0}
    for p, d in m['ports'].items():
        if d['direction'] == 'input':
            for k, b in enumerate(d['bits']): v[b] = i[p] >> k & 1
    todo = [(c['type'], c['connections']) for c in m['cells'].values()]
    while todo:
        rest = []
        for t, c in todo:
            a = [c[k][0] for k in 'ABS' if k in c]
            if all(b in v for b in a): v[c['Y'][0]] = G[t](*(v[b] for b in a))
            else: rest.append((t, c))
        assert len(rest) < len(todo), 'loop in the gates'; todo = rest
    return {p: sum(v[b] << k for k, b in enumerate(d['bits'])) for p, d in m['ports'].items() if d['direction'] == 'output'}
bad = 0
loops = set()
for s in product((0, 1), repeat=11):
    L, _ = R.latch(s[2], s[10], s[4]); loops.add(min(R.cycle((*s[:4], L, *s[5:]))[1]))
bad |= len(loops) != 1
sim = [dict(zip(R.NAMES, x)) for ab in R.locked() for x in ab][:16]
for h, x in enumerate(sim):
    t = ev('ring_taps', h=h)
    bad |= [t[k] for k in ('t1', 'l1', 'l2', 't2', 't3', 't4')] != [x[k] for k in ('s1', 'la', 'lb', 's2', 's3', 's4')]
print('ring: one lock from all 2048 states, table equals the gates' if not bad else 'RING WRONG: %d locks' % len(loops))
modes = [('text %d' % (40 << h), 0, h << 1, a) for h in (0, 1) for a in (0, 1)]                    # hres[2:1], cres
modes += [('graphics %dx%d' % (b * 8 >> c, 2 ** 2 ** c), 1, h >> 1, c) for h, b in ((1, 20), (3, 40), (5, 80), (7, 160)) for c in range(3) if b * 8 >> c <= 640]
for (name, gfx, hres, cres), chip in product(modes, ('gime_load', 'gime87_load')):
    sel = ev('gime_dotrate', hres=hres, cres=cres, gfx=gfx, txt=1 - gfx); load, dot = [], []
    for n in range(128):                                                                            # half clocks: 64 crystal clocks
        c = n >> 1; b = [c >> k & 1 for k in range(6)]; p = ev('ring_taps', h=n & 15)['pulse_n']
        i = dict(c32=b[4], c64=1 - b[5]) if chip == 'gime_load' else dict(h0=b[4], h1=b[5])
        load.append(ev(chip, pulse_n=p, n1=b[3], hres=hres, gfx=gfx, txt=1 - gfx, **i)['load'])
        dot.append(ev('gime_dotclock', f2=b[0], f1=b[1], t=b[2], n1=b[3], **sel)['dot'])
    starts = [n for n in range(128) if load[n] and not load[n - 1]]; counts = []
    for s in starts:
        k = s; r = 0
        while load[k % 128]: r += dot[k % 128] and not dot[k % 128 - 1] and k > s; k += 1
        counts.append(int(r))
    ok = counts and all(c == 1 for c in counts); bad |= not ok
    print('%-11s %-16s %d loads in 64 clocks, dot clock edges in each: %s' % (chip, name, len(starts), 'one' if ok else 'WRONG ' + str(counts)))
sys.exit(bool(bad))
