# Proves with yosys that the 1986 devsel gates equal the 1987's (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_devsel.v gime87_devsel.v check_devsel.v; hierarchy -check -top check_devsel; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_devsel')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
