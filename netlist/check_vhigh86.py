# Compares vhigh86.v (made by script) with the hand-read ../verilog/gime_vstart.v (what A9-A18 load), gime_vaddr.v (load gates), gime_vsum.v (adder) and gime_refresh.v (scan line on A5-A8 in blanking).
# 1. flip-flops: ten stages in a chain, the first clocked by A8 turned round. 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/vhigh86.v').read()
st = [l.split()[4:] for l in src.splitlines() if re.match(r'//   SFF \d+ \d+:', l)]; assert len(st) == 10                      # inverse, Q, set, clear, clock
assert all(b[4] == a[0] for a, b in zip(st, st[1:])), st
print('ok: A9-A18: ten stages in a chain, each clocked by the inverse output of the one before')
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
REG = dict(zip(('V12443', 'H14169_4', 'V13822_2', 'V12616', 'H17850', 'H16593', 'H18644', 'V12140', 'V13844_2', 'V13813_2'), ('~ff9e[6]', '~ff9e[7]', *(f'~ff9d[{i}]' for i in range(8)))))
SAM = dict(zip(('H18551_2', 'V9965', 'H15338_2', 'V12673', 'H18465_2', 'V11254', 'V9713'), (f'~sam[{i}]' for i in range(7))))
G = {s[1]: f'a[{i+9}]' for i, s in enumerate(st)} | {s[0]: f'~a[{i+9}]' for i, s in enumerate(st)} | REG | SAM | dict(V11514='coco3', V11309='reset', V11530='load', V4780="1'b0", W17062="1'b0", H15059='vis',
     V4400='x[3]', V10021='x[4]', V5504='x[5]', V10904='x[6]', W9980='x[7]', V5423='a[3]', H15162='a[4]', H3175_2='a[5]', H12926='a[6]', H12874='a[7]', V10238='a[8]', H15651='line[0]', H13542_2='line[1]', V11374='line[2]', V12002='line[3]')
assert not set(I) - drv - set(G), set(I) - drv - set(G)
SUM = 'V6794 V8421_2 V6677 V12373 V10949 V11133 V8393 V9592 V8778 H18601 V7314 H20596 H18950_3 V12724 H21516 V13157'.split()
bus = lambda n: '{' + ', '.join('o_' + s for s in n[::-1]) + '}'
top = f'''module t(input [18:3] a, input [7:1] x, input [3:0] line, input [7:0] ff9d, ff9e, input [6:0] sam, input reset, load, vis, coco3, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  vhigh86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire [18:3] s; wire [6:0] c0, s0, c1, s1; gime_vstart_src w(coco3, ff9d, ff9e, sam, s); gime_vaddr_load l0(reset, load, s[15:9], c0, s0); gime_vaddr_load l1(reset, load, {{4'b0, s[18:16]}}, c1, s1);
  wire [8:1] low; wire [18:1] sum; gime_vlow v(vis, line, a, x, low); gime_vsum m({{a[18:5], a[4:3] & {{2{{vis}}}}}}, x, sum);
  assign ok = {bus([s[3] for s in st])} == {{c1[2:0], c0}} & {bus([s[2] for s in st])} == {{s1[2:0], s0}} & o_{st[0][4]} == ~a[8] & {bus(SUM)} == {{sum[18:9], low[8:3]}}; endmodule'''
V = ' '.join(f'../verilog/gime_{n}.v' for n in ('vaddr', 'vstart', 'vsum', 'refresh'))
def run(j):
    k, text = j; p = f'{here}/.h{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} {V}; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = []
for row, cut in (('11 10973', 1), ('17 3909', 2), ('13 17558', 0), ('11 17153', 1), ('16 13505', 1), ('10 21589', 1), ('12 14601', 0)):   # one input of the gate takes another's place; the inverter A7 -> A8 left out
    l = next(l for l in src.splitlines() if l.endswith('// ' + row)); h, t = l.split('=', 1); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); i = cut % len(n)
    BAD.append(src.replace(l, h + '=' + (t.replace('~', '') if len(n) == 1 else re.sub(rf'\b{n[i]}\b', n[i - 1], t)))); assert BAD[-1] != src, row
with ThreadPoolExecutor(8) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
r = R[0]; print('proved: what A9-A18 load in both modes, their load gates, the adder A3-A18 and the scan line on A5-A8 equal' if r.returncode == 0 else r.stdout[-3500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
