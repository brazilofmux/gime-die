# Proves with yosys that the 1987 blanking latches move at counts 16 and 109 and at lines 260/311 and 5, and only there (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_blank.v check_blank87.v; hierarchy -check -top check_blank87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_blank87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
