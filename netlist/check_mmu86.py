# Compares mmu86.v (made by script) with the hand-read ../verilog/gime_mmu.v (register number, mapped address, on / off), gime_ramsel.v (is it RAM), and the read and write wires as in gime_arrayrw.v: yosys, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/mmu86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
MEM = 'H15206 V16504 H18712_2 H16113_2 H11214 H17996'.split(); TIE = 'V14790 W9605 V16111'.split()          # the memory's outputs D0-D5; A16-A18 when the mapper is off: wires tied to the supply
G = {n: f'd[{i}]' for i, n in enumerate(MEM)} | {n: "1'b1" for n in TIE} | dict(V14869='regsel', V10729='regsel', V14639='a[0]', V10919='a[1]', V9902='a[2]', V11339='a[3]', V9182='a[8]', V8811='a[9]', V8840='a[10]', V8867='a[11]', V9056='a[12]', V14220='a[13]', V14408='a[14]', V9742='a[15]',
         H11216='tr', V6754='mc3', H20944='mmuen', V6637='~ty', V5442='ty', V11065='rw', V14363='rw', H12654='e')
if __name__ == '__main__':
    assert not set(I) - set(G) - drv, set(I) - set(G) - drv
    # the mapped bits and the memory's number wires, by the row of their gate
    out = lambda c, r: re.search(rf'assign o_(\S+) = .*// {c} {r}$', src, re.M)[1]
    NUM = [out(9, 12793), out(13, 12458), out(13, 16266), out(13, 11181)]; ADR = [out(9, 15935), out(9, 21102), out(14, 19199), out(9, 16145), out(14, 11177), out(9, 17960)]
    bus = lambda n: '{' + ', '.join('o_' + s for s in n[::-1]) + '}'
    top = f'''module t(input [15:0] a, input [5:0] d, input regsel, tr, mc3, mmuen, ty, rw, e, output ok);
{"".join(f"  wire o_{n};" + (f" wire {n} = o_{n};" if n in I else "") + chr(10) for n in sorted(drv))}  mmu86 u({", ".join([f".{n}({G.get(n, n)})" for n in I] + [f".{n}({n})" for n in O])});
  wire [3:0] r; wire [18:13] m; wire ram, rd, wr; wire nff = ~&a[15:8], fe = &a[15:9] & ~a[8];
  gime_mmu_addr x(regsel, tr, a[15:13], a[3:0], r); gime_mmu y(mmuen, mc3, d, a[15:8], m); gime_ramsel z(nff, fe, m[18:15], ty, mc3, ram); assign rd = regsel & e & rw, wr = regsel & e & ~rw;
  assign ok = {bus(NUM)} == r & {bus(ADR)} == m & o_{out(10, 17190)} == ~ram & o_{out(9, 10000)} == rd & o_{out(9, 10138)} == wr & o_{out(17, 20869)} == ~nff; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.m{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_mmu.v ../verilog/gime_ramsel.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    line = lambda c, r: next(l for l in src.splitlines() if l.endswith(f'// {c} {r}'))
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = line(c, r); h, t = l.split(' = ', 1); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); k = 0
        def f(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b[HVW]\d+(?:_\d+)?\b', f, t))
    BAD = [brk(13, 12458, 1, 2), brk(9, 16145, 2, 1), brk(14, 16543, 0, 1), brk(15, 20979, 0, 1), brk(18, 21006, 3, 2), brk(18, 21180, 2, 1), brk(10, 17051, 1, 0), brk(17, 21671, 0, 1), brk(9, 10138, 1, 0)]
    with ThreadPoolExecutor(10) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: register number, mapped A13-A18, mapper off, "is it RAM", read and write wires, page FF equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
