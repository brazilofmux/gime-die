# The 1987 FF9F counter: exactly one load per line in every mode, at count 20 or 28 (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def prove(src):
    cmd = f'read_verilog gime87_timer.v {src} check_xcount87.v; hierarchy -check -top check_xcount87; proc; flatten; opt; sat -verify -prove ok 1 check_xcount87'
    r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
code, out = prove('gime87_xcount.v')
if code: print(out[-3000:]); sys.exit(1)
text = open(os.path.join(here, 'gime87_xcount.v')).read(); bad = os.path.join(here, 'broken_xcount87.tmp.v')
try:
    for a, b in (('~h[2] : h[1]', 'h[2] : h[1]'), ('~h[3] : h[3]', 'h[3] : ~h[3]'), ("1'b1", "1'b0"), ('h[1] & h[0]', 'h[1] & ~h[0]')):
        assert text.count(a) == 1, a; open(bad, 'w').write(text.replace(a, b)); code, out = prove('broken_xcount87.tmp.v')
        if not code or 'proof did fail' not in out: print('broken copy passed:', a); sys.exit(1)
finally:
    os.path.exists(bad) and os.remove(bad)
print('proved')
