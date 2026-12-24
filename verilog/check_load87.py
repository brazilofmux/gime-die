# Proves with yosys that the 1987 load gates equal the 1986 ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_load.v gime87_load.v check_load87.v; hierarchy -check -top check_load87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_load87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
