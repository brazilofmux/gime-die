# Runs both chips' slot gates, RAM-data latches, byte switch and load signal clock by clock, with the gates taken from the Verilog by yosys
# (YOSYS=path to override). In all four graphics widths the pixel register must get every byte once and in order.
# Ring as in ring_taps.v (check_ring.py): strobe = t1..t4 and crystal/16 = clock 13 of 16; p = t1 and not l2 while crystal/16 is 0 = clock 1;
# load pulse = t1 low and t2 still high = counts 6 and 7. The load itself is the dot clock edge in it, in count 7.
# Text: at every load the third register must hold the next character and, with attributes on, the first register that character's
# own attribute. The second-stage registers copy both on a pulse cut from the same load signal.
# Semigraphics: for as long as a character stands in the second register, `left` must be 1 for the first half and 0 for the second
# (32/40 columns). With HRES2 on it must stay 1. The ring's second latch goes low at the start of count 7, so z is taken there.
# ASSUMED: the RAM bus shows the first byte of a fetched word at the strobe and the second at the p that follows.
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime87_load.v gime87_fetch.v gime_load.v gime_fetch.v gime_semiside.v; proc; flatten; opt; simplemap; opt_clean; write_json -noscopeinfo -'
cmd = cmd.replace(' -noscopeinfo', '')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', cmd], cwd=here, capture_output=True, text=True)
if out.returncode: print(out.stdout[-2000:] + out.stderr); sys.exit(1)
mods = json.loads(out.stdout[out.stdout.index('{'):])['modules']

GATES = {'$_AND_': lambda a, b: a & b, '$_OR_': lambda a, b: a | b, '$_NOT_': lambda a: 1 - a, '$_XOR_': lambda a, b: a ^ b,
         '$_MUX_': lambda a, b, s: b if s else a}
def evaluate(name, **inputs):
    m = mods[name]; val = {'0': 0, '1': 1}
    for p, d in m['ports'].items():
        if d['direction'] == 'input':
            for i, bit in enumerate(d['bits']): val[bit] = inputs[p] >> i & 1
    todo = [(c['type'], c['connections']) for c in m['cells'].values()]
    while todo:
        rest = []
        for t, c in todo:
            ins = [c[k][0] for k in 'ABS' if k in c]
            if all(b in val for b in ins): val[c['Y'][0]] = GATES[t](*(val[b] for b in ins))
            else: rest.append((t, c))
        assert len(rest) < len(todo), 'loop in the gates'; todo = rest
    return {p: sum(val[b] << i for i, b in enumerate(d['bits'])) for p, d in m['ports'].items() if d['direction'] == 'output'}

def chip87(n1, h0, h1, h2, hres, strobe, p, pulse, txt=0, attr=0):              # open first register, open third, select, load
    f = evaluate('gime87_fetch', n1=n1, h0=h0, h1=h1, h2=h2, hres=hres, attr=attr, gfx=1 - txt, txt=txt, strobe=strobe, p=p)
    load = evaluate('gime87_load', pulse_n=1 - pulse, n1=n1, h0=h0, h1=h1, hres=hres, gfx=1 - txt, txt=txt)['load']
    return not f['x_n'], not f['w_n'], f['sel'], load
def chip86(n1, h0, h1, h2, hres, strobe, p, pulse, txt=0, attr=0):              # c64 is the inverse output
    c = dict(c32=h0, c64=1 - h1, c128=h2, hres=hres, attr=attr, gfx=1 - txt, txt=txt)
    a, b = evaluate('gime_fetch', **c), evaluate('gime_fetch2', **c)
    s = evaluate('gime_bytesel', n1=n1, hres=hres, gfx=1 - txt, first=255, third=0)
    assert s['d'] == 255 * s['sel']
    load = evaluate('gime_load', pulse_n=1 - pulse, n1=n1, c32=h0, c64=1 - h1, hres=hres, gfx=1 - txt, txt=txt)['load']
    return strobe and a['slot1'] or p and b['slot1b'], strobe and a['slot3'] or p and b['slot3b'], s['sel'], load

def ring(c):                                                                     # whole clocks; the first latch changes in mid clock and is not used
    k = c & 7; t1, l2, t2, t3, t4 = 1 <= k <= 5, 2 <= k <= 6, k >= 3, k >= 4 or k == 0, k >= 5 or k <= 1
    n1 = c >> 3 & 1
    return int(n1 and t1 and t2 and t3 and t4), int(t1 and not l2 and not n1), int(t2 and not t1), int(l2)

def run(chip, hres, clocks=1024, txt=0, attr=0):
    word, x, w, got = 0, None, None, []
    for c in range(clocks):
        n1, h0, h1, h2 = (c >> 3) & 1, (c >> 4) & 1, (c >> 5) & 1, (c >> 6) & 1
        strobe, p, pulse, _ = ring(c)
        openx, openw, sel, load = chip(n1, h0, h1, h2, hres, strobe, p, pulse, txt, attr)
        if strobe and (openx or openw): word += 1
        bus = 2 * word + p
        if load and c & 1: got.append((w, x) if txt else x if sel else w)
        if openx: x = bus
        if openw: w = bus
    return got
def sides(chip, hres, clocks=1024):
    z, seen, rows = 0, None, []
    for c in range(clocks):
        n1, h0, h1, h2 = (c >> 3) & 1, (c >> 4) & 1, (c >> 5) & 1, (c >> 6) & 1
        strobe, p, pulse, l2 = ring(c)
        load = chip(n1, h0, h1, h2, hres, strobe, p, pulse, 1, 0)[3]
        s = evaluate('gime_semiside', pulse_n=1 - pulse, ring=l2, c32=h0, text=1, hres2=hres >> 1, z=z)
        if seen is not None: seen.append(s['left'])
        if load and c & 1: rows.append(seen); seen = []
        if s['z_clk']: z = s['z_next']
    return rows[2:]
bad = 0
for name, chip, h in [(n, c, h) for n, c in (('1986', chip86), ('1987', chip87)) for h in range(4)]:
    got = run(chip, h); tail = got[4:]                                    # the first loads come before the first fetch
    want = 1024 // (64, 32, 16, 8)[h]
    ok = len(got) == want and None not in tail and all(b == a + 1 for a, b in zip(tail, tail[1:])); bad |= not ok
    print('%s, HRES2,1 = %s: %4d bytes, %s' % (name, format(h, '02b'), len(got), 'each once, in order' if ok else 'WRONG ' + str(got[:14])))
for name, chip, h, attr in [(n, c, h, a) for n, c in (('1986', chip86), ('1987', chip87)) for h in (0, 2) for a in (0, 1)]:
    got = run(chip, h, txt=1, attr=attr); tail = got[4:]
    ok = len(got) == 1024 // (32 if h == 0 else 16) and all(None not in g for g in (tail if attr else [g[:1] for g in tail]))
    step = 2 if attr else 1
    ok = ok and all(b[0] == a[0] + step for a, b in zip(tail, tail[1:])) and (not attr or all(g[0] % 2 == 0 and g[1] == g[0] + 1 for g in tail)); bad |= not ok
    print('%s, %s columns, attributes %s: %3d loads, %s' % (name, '32/40' if h == 0 else '64/80', 'on ' if attr else 'off', len(got), 'right' if ok else 'WRONG ' + str(got[:10])))
for name, chip, h in [(n, c, h) for n, c in (('1986', chip86), ('1987', chip87)) for h in (0, 2)]:
    rows = sides(chip, h); want = [1] * 16 + [0] * 16 if h == 0 else [1] * 16
    ok = len(rows) > 20 and all(x == want for x in rows); bad |= not ok
    print('%s, blocks at %s columns: %s' % (name, '32/40' if h == 0 else '64/80', ('left half, then right half' if h == 0 else 'left half only') if ok else 'WRONG ' + str(rows[3])))
sys.exit(bad)
