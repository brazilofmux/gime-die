# Proves with yosys which lines start and end the picture for every setting, that FF99 lines-per-field = 10 has neither,
# and that a frame is 263 or 314 lines (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def run(top):
    cmd = (f'read_verilog gime_vcount.v check_vcount.v; hierarchy -check -top {top}; proc; flatten; opt; check -assert; '
           f'sat -verify -prove ok 1 {top}')
    return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
bad = 0
for top in ('check_vcount', 'check_vlatches', 'check_vframe'):
    out = run(top); bad |= out.returncode
    print(top, 'proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr)
sys.exit(1 if bad else 0)
