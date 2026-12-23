# Proves with yosys when the 1987 GIME drives the CPU data pins: RAM or FF80-FFDF, never with a ROM (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_romsel.v gime87_cpurd.v check_cpurd87.v; hierarchy -check -top check_cpurd87; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_cpurd87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
