# Compares select86.v (made by script) with the hand-read Verilog for ROM and device select (../verilog/gime_romsel.v, gime_devsel.v, both proved equal to the 1987's): the codes at the drivers of pins S0-S2 for every address,
# mapped address, mode and TEST, by yosys. Inside that proof NOT all-RAM, NOT page FE and so on are given as the names say; that these wires carry just that, check_joined86.py shows. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/select86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
out = lambda c, r: re.search(rf'assign (o_\S+) = [^;]*;  // {c} {r}$', src, re.M)[1]
if __name__ == '__main__':
    G = dict(V6242='rw', H21113='m[18]', H21218='m[17]', H21567_2='m[16]', V8740='m[15]', H20628='m[14]', V9087='~(&a[15:8])', V7680='(&a[15:8])', V7225='~(&a[15:9] & ~a[8])', V6117='(&a[15:9] & ~a[8])', V6637='~ty', V6790='~mc0', V6477='mc0',
             H20344_2='mc1', V6440='~mc1', H20069_3='~mc3', V6754='mc3', V6360='a[7]', V7925='a[6]', V5478='a[5]', V6874='a[3]', H16296='a[4]', V7546='~a[5]', H16261='~a[6]', Wnd2='~d2', H13572_2='d2', V11225='e', V6496='test', V8411='b', V12075='c_a', Wc='c')
    miss = set(I) - drv - set(G); assert not miss, miss
    top = f'''module t(input [15:0] a, input [18:14] m, input rw, ty, mc3, mc1, mc0, d2, e, test, c_a, b, c, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  select86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire ri, re; wire [2:0] code, s; gime_romsel r(a, m, rw, ty, mc3, mc1, mc0, ri, re); gime_devsel d(a, d2, e, ri, re, code); gime_spins p(test, code, c_a, b, c, s);
  assign ok = {{{out(14, 4083)}, {out(14, 6355)}, {out(19, 9627)}}} == ~s & {out(16, 20381)} == ri & {out(17, 19750)} == re; endmodule      // the pads invert once more'''
    def run(j):
        k, text = j; p = f'{here}/.s{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_romsel.v ../verilog/gime_devsel.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); W = r'\b[HVW]\w+\b'; n = re.findall(W, t); k = 0
        def g(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(W, g, t))
    BAD = [brk(16, 21430, 1, 0), brk(17, 21077, 3, 2), brk(16, 20137, 1, 0), brk(16, 20346, 3, 2), brk(16, 20906, 1, 2), brk(16, 20906, 3, 2), brk(17, 20902, 2, 1), brk(18, 21424, 2, 1), brk(16, 20381, 3, 2), brk(17, 20065, 3, 4), brk(17, 20589, 0, 1), brk(18, 20307, 2, 1), brk(18, 20063, 2, 1),
           brk(17, 19750, 0, 1), brk(13, 17175, 0, 1), brk(15, 17379, 0, 1), brk(15, 14619, 3, 4), brk(15, 15387, 1, 0), brk(16, 14511, 3, 4), brk(16, 15036, 3, 2), brk(15, 15910, 2, 3), brk(15, 16119, 2, 1), brk(16, 14130, 0, 1), brk(15, 14652, 1, 0), brk(14, 14794, 3, 2), brk(14, 15249, 2, 1),
           brk(16, 11102, 1, 2), brk(12, 11004, 2, 1), brk(14, 10095, 1, 2)]
    with ThreadPoolExecutor(10) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: internal and cartridge ROM, the codes of S0-S2 for every address and mode, and the composite level on them with TEST low: equal for all inputs' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w, x in zip(R[1:], BAD): ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else f'NOT CAUGHT ({BAD.index(x)}): ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
