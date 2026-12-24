# Proves with yosys that the latches for the CPU take RAM data at clock 5 or 7 of 16, and never else (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_ramtake.v check_ramtake87.v; hierarchy -check -top check_ramtake87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_ramtake87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
