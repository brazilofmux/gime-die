# Proves with yosys the border colour, blanking and switch gates against the documented colours. Broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); F = ['gime_border.v', 'check_border.v']; SRC = {f: open(os.path.join(here, f)).read() for f in F}
BAD = [('~(ag & css)', '~ag'), ('~(css & ~gm1 & gm2 & ~ag)', '~(css & gm2 & ~ag)'), ('~(~(r1 & r2))', '~(~r1)'), ('~(~ag | ~css)', '~~ag')]
def run(bad):
    with tempfile.TemporaryDirectory() as d:
        for f, t in SRC.items():
            if bad and f == F[0]: assert t.count(bad[0]) == 1, bad; t = t.replace(*bad)
            open(os.path.join(d, f), 'w').write(t)
        r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', 'read_verilog %s; hierarchy -check -top check_border; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_border' % ' '.join(F)], cwd=d, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
with ThreadPoolExecutor(5) as ex: res = list(ex.map(run, [None] + BAD))
ok = res[0][0] == 0 and all(c and 'proof did fail' in t for c, t in res[1:])
print('proved; four broken copies fail' if ok else 'FAILED\n' + '\n----\n'.join(t[-900:] for c, t in res)); sys.exit(0 if ok else 1)
