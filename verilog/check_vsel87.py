# Proves that the 1987 row length decoder (gime87_vsel.v) equals the 1986's and the documented table. Five broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/gime87_vsel.v').read()
def run(text):
    with tempfile.TemporaryDirectory(dir=here) as t:
        open(t + '/m.v', 'w').write(text)
        cmd = 'read_verilog %s/m.v gime_vsel.v check_vsel87.v; hierarchy -check -top check_vsel87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_vsel87' % os.path.basename(t)
        o = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return o.returncode, o.stdout + o.stderr
c, out = run(src); bad = c != 0; print(out[-3000:] if c else 'proved')
for a, b in (('gfx, ~hres[2]', 'gfx, hres[2]'), ('txt, ~hres[2], ~attr', 'txt, ~hres[2], attr'), ('gfx, ~hres[1]', 'gfx, ~hres[2]'), ('txt, hres[2], ~attr', 'txt, hres[2]'), ('~(p_n | q);', '~(p_n | q_n);')):
    assert src.count(a) == 1, a; c, out = run(src.replace(a, b)); ok = c != 0 and 'proof did fail' in out
    if not ok: bad = True; print('BROKEN COPY NOT CAUGHT:', b)
sys.exit(bool(bad))
