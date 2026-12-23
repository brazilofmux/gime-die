# Proves with yosys that the 1987 S0-S2 codes match the board's 74LS138 and the documented addresses (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_devsel.v check_devsel87.v; hierarchy -check -top check_devsel87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_devsel87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
