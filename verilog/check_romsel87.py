# Proves with yosys that the 1987 ROM select gates match the documented ROM map and never clash with I/O (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_romsel.v gime87_devsel.v check_romsel87.v; hierarchy -check -top check_romsel87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_romsel87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
