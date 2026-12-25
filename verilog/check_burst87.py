# Proves that the burst counts and the text clear of the 1987 (gime87_burst.v) equal the 1986's. Five broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/gime87_burst.v').read()
def run(text):
    with tempfile.TemporaryDirectory(dir=here) as t:
        open(t + '/m.v', 'w').write(text)
        cmd = 'read_verilog %s/m.v gime_hline.v check_burst87.v; hierarchy -check -top check_burst87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_burst87' % os.path.basename(t)
        o = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return o.returncode, o.stdout + o.stderr
c, out = run(src); bad = c != 0; print(out[-3000:] if c else 'proved')
for a, b in (('~h[2], h[1], ~h[0]', '~h[2], h[1], h[0]'), ('h[3], ~h[2]', 'h[3], h[2]'), ('~&h[3:0]', '~&h[3:1]'), ('(row3 | reset)', '(row3)'), ('~h[0], b_idle', '~h[0]')):
    assert src.count(a) == 1, a; c, out = run(src.replace(a, b)); ok = c != 0 and 'proof did fail' in out
    if not ok: bad = True; print('BROKEN COPY NOT CAUGHT:', b)
sys.exit(bool(bad))
