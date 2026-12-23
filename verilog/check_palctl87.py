# Proves with yosys that a 1987 palette access marks 3 quarters of a CPU cycle, a write old colour first (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_palctl.v check_palctl87.v; hierarchy -check -top check_palctl87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_palctl87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
