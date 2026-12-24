# Proves with yosys that the 1986's RAS, CAS and write enable gates do the same as the 1987's (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_ramctl.v gime87_ramctl.v gime87_we.v check_ramctl86.v; hierarchy -check -top check_ramctl86; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_ramctl86')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
