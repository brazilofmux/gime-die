# Proves with yosys the 1987 border switches and CoCo 1/2 border colours, red included, against the documented colours and the 1986 gates (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_border.v gime_border.v check_border87.v; hierarchy -check -top check_border87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_border87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
