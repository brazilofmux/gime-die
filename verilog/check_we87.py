# Proves with yosys the rules of the 1987 write enables: one bank at a time, by the select, never during a read (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_we.v check_we87.v; hierarchy -check -top check_we87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_we87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
