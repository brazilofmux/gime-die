# Runs both chips' slot gates, RAM-data latches, byte switch and load signal clock by clock, with the gates taken from the Verilog by yosys
# (YOSYS=path to override). In all four graphics widths the pixel register must get every byte once and in order.
# Ring as read: t1..t4 = NOT crystal/8, 1 to 4 clocks late. Strobe = t1..t4 and crystal/16; p = first clock of t1 while crystal/16 is 0;
# load pulse = the clock with t1 low and t2 still high.
# ASSUMED: the RAM bus shows the first byte of a fetched word at the strobe and the second at the p that follows.
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime87_load.v gime87_fetch.v gime_load.v gime_fetch.v; proc; flatten; opt; simplemap; opt_clean; write_json -noscopeinfo -'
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

def chip87(n1, h0, h1, h2, hres, strobe, p, pulse):              # open first register, open third, select, load
    f = evaluate('gime87_fetch', n1=n1, h0=h0, h1=h1, h2=h2, hres=hres, attr=0, gfx=1, txt=0, strobe=strobe, p=p)
    load = evaluate('gime87_load', pulse_n=1 - pulse, n1=n1, h0=h0, h1=h1, hres=hres, gfx=1, txt=0)['load']
    return not f['x_n'], not f['w_n'], f['sel'], load
def chip86(n1, h0, h1, h2, hres, strobe, p, pulse):              # c64 is the inverse output
    c = dict(c32=h0, c64=1 - h1, c128=h2, hres=hres, attr=0, gfx=1, txt=0)
    a, b = evaluate('gime_fetch', **c), evaluate('gime_fetch2', **c)
    s = evaluate('gime_bytesel', n1=n1, hres=hres, gfx=1, first=255, third=0)
    assert s['d'] == 255 * s['sel']
    load = evaluate('gime_load', pulse_n=1 - pulse, n1=n1, c32=h0, c64=1 - h1, hres=hres, gfx=1, txt=0)['load']
    return strobe and a['slot1'] or p and b['slot1b'], strobe and a['slot3'] or p and b['slot3b'], s['sel'], load

def run(chip, hres, clocks=1024):
    word, x, w, got, t = 0, None, None, [], [0, 0, 0, 0]
    for c in range(clocks):
        n1, h0, h1, h2 = (c >> 3) & 1, (c >> 4) & 1, (c >> 5) & 1, (c >> 6) & 1
        strobe, p, pulse = int(n1 and all(t)), int(t[0] and not t[1] and not n1), int(t[1] and not t[0])
        openx, openw, sel, load = chip(n1, h0, h1, h2, hres, strobe, p, pulse)
        if strobe and (openx or openw): word += 1
        bus = 2 * word + p
        if load: got.append(x if sel else w)
        if openx: x = bus
        if openw: w = bus
        t = [1 - (c >> 2 & 1)] + t[:3]
    return got
bad = 0
for name, chip, h in [(n, c, h) for n, c in (('1986', chip86), ('1987', chip87)) for h in range(4)]:
    got = run(chip, h); tail = got[4:]                                    # the first loads come before the first fetch
    want = 1024 // (64, 32, 16, 8)[h]
    ok = len(got) == want and None not in tail and all(b == a + 1 for a, b in zip(tail, tail[1:])); bad |= not ok
    print('%s, HRES2,1 = %s: %4d bytes, %s' % (name, format(h, '02b'), len(got), 'each once, in order' if ok else 'WRONG ' + str(got[:14])))
sys.exit(bad)
