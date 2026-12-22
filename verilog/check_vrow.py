# Proves with yosys what the once-per-row address step adds for every row length, including the two that come out wrong (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vrow.v check_vrow.v; hierarchy -check -top check_vrow; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_vrow')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
