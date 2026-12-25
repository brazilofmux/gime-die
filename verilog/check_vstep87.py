# Proves that the end of the frame and the field sync lines of the 1987 (gime87_vstep.v) equal the 1986's. Five broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/gime87_vstep.v').read()
def run(text):
    with tempfile.TemporaryDirectory(dir=here) as t:
        open(t + '/m.v', 'w').write(text)
        cmd = 'read_verilog %s/m.v gime_vcount.v check_vstep87.v; hierarchy -check -top check_vstep87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_vstep87' % os.path.basename(t)
        o = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return o.returncode, o.stdout + o.stderr
c, out = run(src); bad = c != 0; print(out[-3000:] if c else 'proved')
for a, b in (('{h60, b[0], b[2], a[4]}', '{h60, b[0], b[1], a[4]}'), ('b[3], a[0], a[1], a[4]', 'b[3], a[0], a[4]'), ('~(~b[1] | a[4])', 'b[1]'), ('(end_q | ~clr_n)', '(end_q)'), ('h60 = ~h50', 'h60 = h50')):
    assert src.count(a) == 1, a; c, out = run(src.replace(a, b)); ok = c != 0 and 'proof did fail' in out
    if not ok: bad = True; print('BROKEN COPY NOT CAUGHT:', b)
sys.exit(bool(bad))
