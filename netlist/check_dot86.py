# Compares dot86.v (made by script) with the hand-read ../verilog/gime_mode.v and gime_dotclock.v: yosys, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/dot86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups())
G = dict(H12124='ff99[3]', H12686_2='~ff99[0]', V13197='ff99[1]', V23413='ff99[4]', V9950='~bp', V9767='~ag', V8634='ag', V7569='ag', V7888='~gm[2]', V9081='~gm[1]', H10374_3='~gm[0]', V7885='~v0', V7464='~v0', V7860='v0',
         H11456='coco', V7311='coco', V13156='~coco', V23452='f2', V23692='f1', V24621='t', V22535='~n1')
assert set(I) == set(G), set(I) ^ set(G)
top = f'''module t(input coco, bp, ag, v0, f2, f1, t, n1, input [2:0] gm, input [4:0] ff99, output ok);
  wire {", ".join("o_" + o for o in O)}; dot86 u({", ".join([f".{i}({G[i]})" for i in I] + [f".{o}(o_{o})" for o in O])});
  wire c3, text, attr, gfx, cres1, x5, s14, s7, s3, dot; wire [2:1] hres;
  gime_mode m(coco, bp, ff99, ag, gm, v0, c3, text, attr, gfx, hres, cres1, x5); gime_dotrate r(hres, {{cres1, attr}}, gfx, ~gfx, s14, s7, s3); gime_dotclock c(f2, f1, t, n1, s14, s7, s3, dot);
  assign ok = o_V14286 == gfx & o_V21875 == text & o_V21666 == text & o_V22551 == attr & o_V21316 == hres[1] & o_V23376 == cres1 & {{o_W18889, o_H19412, o_V24207}} == {{s14, s7, s3}} & o_V11453 == dot; endmodule'''
def run(j):
    k, text = j; p = f'{here}/.d{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_mode.v ../verilog/gime_dotclock.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = (('~&{V22535, V20319', '~&{V20319'), ('~&{V14286, V23413, V21316, V23376}', '~&{V14286, V23413, V23376}'), ('~&{V7885, V8634, H11456}', '~&{V8634, H11456}'), ('~&{H19235, H19760, H19585, H19410}', '~&{H19235, H19585, H19410}'))
for x, y in BAD: assert x in src, x
with ThreadPoolExecutor(5) as ex: R = list(ex.map(run, enumerate([src] + [src.replace(x, y, 1) for x, y in BAD])))
r = R[0]; print('proved: graphics, attributes, HRES1, CRES1, the three rate selects and the dot clock equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
