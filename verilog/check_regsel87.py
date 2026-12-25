# Proves that the 1987 register selects (gime87_regsel.v) do what the 1986 ones do and what is documented. Five broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/gime87_regsel.v').read()
def run(text):
    with tempfile.TemporaryDirectory(dir=here) as t:
        open(t + '/m.v', 'w').write(text)
        cmd = 'read_verilog %s/m.v gime_regsel.v gime87_sam.v check_regsel87.v; hierarchy -check -top check_regsel87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_regsel87' % os.path.basename(t)
        o = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return o.returncode, o.stdout + o.stderr
c, out = run(src); bad = c != 0; print(out[-3000:] if c else 'proved')
for a, b in (('e_n | p9_n | rw;', 'p9_n | rw;'), ('e_n | p9_n | rw;', 'e_n | p9_n;'), ('~a[5] &  a[4]);  ', '~a[5]);  '), ('~(x | n[13])', '~(x | n[14])'), ('(r_n | n[2])', 'n[2]')):
    assert src.count(a) == 1; c, out = run(src.replace(a, b)); ok = c != 0 and 'proof did fail' in out
    if not ok: bad = True; print('BROKEN COPY NOT CAUGHT:', b)
sys.exit(bool(bad))
