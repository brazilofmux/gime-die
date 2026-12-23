# Proves with yosys what the once-per-row address step adds for every row length on the 1987 chip (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_vrow.v check_vrow87.v; hierarchy -check -top check_vrow87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_vrow87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
