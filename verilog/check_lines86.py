# Proves with yosys that the 1986 lines-per-row gates equal the 1987's and that the 1986 text shift register keeps the dots in order. Four broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); F = ['gime_lines.v', 'gime_textshift.v', 'gime87_lines.v', 'check_lines86.v']
SRC = {f: open(os.path.join(here, f)).read() for f in F}
BAD = [('gime_lines.v', 'nv0 & nv1 & v[2]', 'nv0 & nv1 & nv2'), ('gime_lines.v', 'l1_n & txt_n &', 'l1_n &'),
       ('gime_textshift.v', "load ? 1'b0 : q[5]", 'load ? p[4] : q[5]'), ('gime_textshift.v', 'load ? p[2] : q[2]', 'load ? p[2] : q[3]')]
def run(bad):
    with tempfile.TemporaryDirectory() as d:
        for f, t in SRC.items():
            if bad and bad[0] == f: assert t.count(bad[1]) == 1; t = t.replace(bad[1], bad[2])
            open(os.path.join(d, f), 'w').write(t)
        r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', 'read_verilog %s; hierarchy -check -top check_lines86; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_lines86' % ' '.join(F)], cwd=d, capture_output=True, text=True)
        return r.returncode, 'proof did fail' in r.stdout + r.stderr
with ThreadPoolExecutor(5) as ex: res = list(ex.map(run, [None] + BAD))
ok = res[0][0] == 0 and all(c and p for c, p in res[1:])
print('proved; four broken copies fail' if ok else 'FAILED %s' % res); sys.exit(0 if ok else 1)
