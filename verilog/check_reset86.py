# Proves with yosys, for any use of the RESET pin, that the 1986's line logic starts at one fixed point of the free running divider, and that RESET
# does not reach the divider while TEST is high. Three broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); F = ['gime_reset.v', 'check_reset86.v']
SRC = {f: open(os.path.join(here, f)).read() for f in F}
BAD = [('~(ck32 | ck_n)', '~ck_n'), ('line_n <= first', 'line_n <= first; always @(negedge rst_n) line_n <= 0'), ('~(~(test_pin | rst_n))', 'rst_n')]
def run(bad):
    with tempfile.TemporaryDirectory() as d:
        for f, t in SRC.items():
            if bad and f == F[0]:
                assert t.count(bad[0]) == 1; t = t.replace(*bad)
                if 'negedge rst_n' in bad[1]: t = t.replace('always @(posedge c2) line_n <= first; always @(negedge rst_n) line_n <= 0;', 'always @(posedge c2 or negedge rst_n) if (!rst_n) line_n <= 0; else line_n <= first;')
            open(os.path.join(d, f), 'w').write(t)
        r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', 'read_verilog -formal %s; prep -flatten -top check_reset86; clk2fflogic; opt; sat -verify -tempinduct -prove-asserts -seq 1 -maxsteps 12 check_reset86' % ' '.join(F)], cwd=d, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr)[-900:]
with ThreadPoolExecutor(4) as ex: res = list(ex.map(run, [None] + BAD))
ok = res[0][0] == 0 and all(c for c, t in res[1:]) and all('model found' in t or 'did fail' in t for c, t in res[1:])
print('proved; three broken copies fail' if ok else 'FAILED\n' + '\n----\n'.join(t for c, t in res)); sys.exit(0 if ok else 1)
