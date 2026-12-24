# Proves with yosys that the 1987 fetch slot gates equal the 1986 ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_fetch.v gime87_fetch.v check_fetch87.v; hierarchy -check -top check_fetch87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_fetch87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
