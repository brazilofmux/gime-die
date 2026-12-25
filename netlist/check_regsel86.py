# Compares regsel86.v (made by script) with the hand-read ../verilog/gime_regsel.v: every write clock with both its phases, the FF22 gate, MMU and palette select, 12 SAM bits.
# yosys, all inputs (address, E, R/W, reset, FF23 bit 2, state of the SAM bits). The SAM bits' crossed gates are run three times round, so they have settled. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/regsel86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
G = {'V6842': 'a[2]', 'V10919': 'a[1]', 'V5183': 'a[4]', 'H12805_2': 'rw', 'V7925': 'a[6]', 'V11225': 'e', 'V11339': 'a[3]', 'V17125': 'a[0]', 'V8785': '~a[3]', 'V7320': '~a[1]', 'V8363': '~a[0]', 'V5381': 'a[0]', 'V8585': '~a[2]',
     'H10964': 'a[0]', 'V16206': 'a[1]', 'V16235': 'a[2]', 'H14869': '~a[1]', 'W15951': 'a[0]', 'V6874': 'a[3]', 'V11407': 'a[2]', 'V7807': '~a[5]', 'V7680': '&a[15:8]', 'V6360': 'a[7]', 'V5478': 'a[5]', 'H12775': '~a[7]', 'V8617': 'a[7]', 'V9021': 'rn', 'H12596': 'ddr'}
SAM = ('V7885 V7860', 'H13470 V9112', 'W9917 V7339', 'H18066 H18419', 'V9965 H14587', 'H15338_2 H15373_2', 'V12673 H14850', 'H18465_2 V8391', 'V11254 H11877', 'V9713 H12261', 'H14220 H14362', 'V7950_2 H19369_2')     # inverse, bit: V0 V1 V2 F0-F6 R1 TY
SAM = [s.split() for s in SAM]; inv = re.search(r'assign o_(\w+) = .*// 15 9917', src)[1]; SAM[2][0] = inv
st = {n: (i, k) for i, s in enumerate(SAM) for k, n in enumerate(s)}
CK = {0: 'W12556 V7348', 1: 'V9889 H9994', 2: 'V11629 V10889', 3: 'V13252 V13352', 4: 'V10749 V11002', 5: 'V8767 V9176', 8: 'V10133 V10255', 9: 'V14507 V14447', 10: 'V12135 V12048', 12: 'H4846 V3749', 13: 'V13483 V13449', 14: 'V6556 V5677', 15: 'V5590 V5620', 22: 'V9146 V8894'}
if '-names' in sys.argv: print({i for i in I if i not in drv and i not in G and i not in st}); sys.exit()
assert not set(I) - drv - set(G), set(I) - drv - set(G); assert all(n in drv for s in SAM for n in s), [n for s in SAM for n in s if n not in drv]
def inst(k):
    w = lambda n: G.get(n) or (f'o{k}_{n}' if n not in st else ('' if st[n][1] else '~') + f'was[{st[n][0]}]' if k == 0 else f'o{k-1}_{n}')
    return '  wire ' + ', '.join(f'o{k}_{o[2:]}' for o in O) + ';\n' + f'  regsel86 u{k}(' + ', '.join(f'.{i}({w(i)})' for i in I) + ', ' + ', '.join(f'.{o}(o{k}_{o[2:]})' for o in O) + ');\n'
q = lambda n: 'o2_' + n
top = 'module t(input [15:0] a, input e, rw, rn, ddr, input [11:0] was, output ok);\n' + inst(0) + inst(1) + inst(2) + f'''  wire [15:0] wr; wire w22, w23, mmu, pal; gime_regsel h(a, e, rw, wr, w22, w23, mmu, pal);
  wire [11:0] now, nown; gime_sam s(a, e, rw, rn, was[10:0], now[10:0], nown[10:0]);
  wire pg = &a[15:8] & a[7] & a[6] & ~a[5] & a[4] & ~rw & e; gime_sambit ty(~(a[3:0] == 14), ~(a[3:0] == 15), ~pg, rn, was[11], now[11], nown[11]);
  assign ok = {" & ".join(f"{q(c.split()[1])} == {'(w22 & ddr)' if k == 22 else f'wr[{k}]'} & {q(c.split()[0])} == ~{'(w22 & ddr)' if k == 22 else f'wr[{k}]'}" for k, c in CK.items())} & {q('W12292')} == w23 & {q('V10729')} == mmu & {q('H11461')} == pal
   & {{{", ".join(q(s[1]) for s in SAM[::-1])}}} == now & {{{", ".join(q(s[0]) for s in SAM[::-1])}}} == nown;
endmodule'''
def run(j):
    k, text = j; p = f'{here}/.r{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_regsel.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 -show a,e,rw,rn,ddr,was t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = []
for row, cut in (('16 11662', 0), ('16 12659', 1), ('10 15025', 1), ('14 12490', 0), ('15 13849', 4), ('13 14518', 2), ('15 19440', 3), ('8 18624', 1)):          # one input of the gate takes another's place
    l = next(l for l in src.splitlines() if l.endswith('// ' + row)); h, t = l.split('='); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); i = cut % len(n); BAD.append(src.replace(l, h + '=' + re.sub(rf'\b{n[i]}\b', n[i - 1], t)))
with ThreadPoolExecutor(6) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
r = R[0]; print('proved: 14 write clocks with both phases, FF23 bit 2 gate, MMU and palette select, 12 SAM bits equal' if r.returncode == 0 else r.stdout[-4500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
