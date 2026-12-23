# Proves with yosys that the 1987 lines-per-row code in CoCo 1/2 modes follows the SAM table, and that its four-colour terms equal the 1986 ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_mode.v gime87_lines.v check_lines87.v; hierarchy -check -top check_lines87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_lines87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
